# Mouse Atlas experimental prototype for NVDA.
# Movement and edge thresholds are provisional and require user testing.

import ctypes
import math
import threading
import time

import addonHandler
import api
import controlTypes
import core
import globalPluginHandler
import inputCore
import mouseHandler
import ui
import winUser
import wx
from scriptHandler import script


try:
	addonHandler.initTranslation()
except addonHandler.AddonError:
	# Developer Scratchpad code is not registered as an installed add-on.
	_ = lambda message: message


MOVEMENT_STEPS = (10, 20, 40, 80)
MOVEMENT_REPEAT_WINDOW = 0.45
MOVEMENT_ACCELERATION_THRESHOLDS = (0.35, 0.8, 1.4)
EDGE_WARNING_DISTANCE = 20
MAX_OBJECTS_TO_SCAN = 2000

INTERACTIVE_ROLES = {
	controlTypes.Role.BUTTON,
	controlTypes.Role.LINK,
	controlTypes.Role.CHECKBOX,
	controlTypes.Role.RADIOBUTTON,
	controlTypes.Role.TOGGLEBUTTON,
	controlTypes.Role.MENUITEM,
	controlTypes.Role.CHECKMENUITEM,
	controlTypes.Role.RADIOMENUITEM,
	controlTypes.Role.TAB,
	controlTypes.Role.SLIDER,
	controlTypes.Role.DROPDOWNBUTTON,
	controlTypes.Role.SPLITBUTTON,
	controlTypes.Role.MENUBUTTON,
	controlTypes.Role.TREEVIEWITEM,
	controlTypes.Role.LISTITEM,
	controlTypes.Role.ICON,
	controlTypes.Role.DESKTOPICON,
}

EDGE_NAMES = {
	"left": _("left"),
	"right": _("right"),
	"top": _("top"),
	"bottom": _("bottom"),
}


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def __init__(self):
		super().__init__()
		self._scopeObject = None
		self._scopeRect = None
		self._scopeName = ""
		self._scopeInside = None
		self._windowNearEdges = set()
		self._screenNearEdges = set()
		self._buttonStateLock = threading.Lock()
		self._leftButtonHeld = False
		self._dragging = False
		self._dragKeyLatched = False
		self._leftButtonStartedAt = None
		self._lastLeftClickReleaseTime = None
		self._lastSimpleClickAt = {}
		self._lastMovementDirection = None
		self._movementStartedAt = None
		self._lastMovementAt = None
		inputCore.decide_handleRawKey.register(self._handleRawKey)

	def terminate(self):
		inputCore.decide_handleRawKey.unregister(self._handleRawKey)
		with self._buttonStateLock:
			shouldReleaseLeft = self._leftButtonHeld or self._dragging
			self._leftButtonHeld = False
			self._dragging = False
		if shouldReleaseLeft:
			mouseHandler.executeMouseEvent(winUser.MOUSEEVENTF_LEFTUP, 0, 0)
		super().terminate()

	def _handleRawKey(self, vkCode, scanCode, extended, pressed, injected):
		if injected:
			return True
		if vkCode == winUser.VK_DIVIDE and not pressed:
			with self._buttonStateLock:
				shouldReleaseLeft = self._leftButtonHeld
				self._leftButtonHeld = False
			if shouldReleaseLeft:
				# The raw key hook runs off the NVDA core thread; release on its queue.
				core.callLater(0, self._releaseLeftButton, True)
		elif vkCode == winUser.VK_NUMPAD0 and not pressed:
			self._dragKeyLatched = False
		return True

	@staticmethod
	def _rectForObject(obj):
		try:
			location = obj.location
			if not location or location.width <= 0 or location.height <= 0:
				return None
			return (location.left, location.top, location.right, location.bottom)
		except Exception:
			return None

	@staticmethod
	def _statesForObject(obj):
		try:
			return obj.states or set()
		except Exception:
			return set()

	@staticmethod
	def _containsPoint(rect, x, y):
		left, top, right, bottom = rect
		return left <= x < right and top <= y < bottom

	@staticmethod
	def _rectIntersects(first, second):
		return (
			first[0] < second[2]
			and first[2] > second[0]
			and first[1] < second[3]
			and first[3] > second[1]
		)

	@staticmethod
	def _edgesNearPoint(rect, x, y):
		left, top, right, bottom = rect
		distances = {
			"left": x - left,
			"right": right - 1 - x,
			"top": y - top,
			"bottom": bottom - 1 - y,
		}
		return {
			edge: distance for edge, distance in distances.items()
			if 0 <= distance <= EDGE_WARNING_DISTANCE
		}

	def _captureScope(self, announce=True):
		obj = api.getForegroundObject()
		if not obj:
			if announce:
				ui.message(_("Could not identify the foreground window."))
			return False
		rect = self._rectForObject(obj)
		if not rect:
			if announce:
				ui.message(_("The foreground window did not provide a usable screen area."))
			return False
		self._scopeObject = obj
		self._scopeRect = rect
		self._scopeName = obj.name or getattr(getattr(obj, "appModule", None), "appName", _("window"))
		x, y = winUser.getCursorPos()
		self._scopeInside = self._containsPoint(rect, x, y)
		self._windowNearEdges = set()
		left, top, right, bottom = rect
		if announce:
			relation = _("inside") if self._scopeInside else _("outside")
			ui.message(_("Reference window: %(name)s. Pointer %(relation)s the window. X %(left)d, Y %(top)d; width %(width)d, height %(height)d pixels.") % {"name": self._scopeName, "relation": relation, "left": left, "top": top, "width": right - left, "height": bottom - top})
		return True

	def _ensureScope(self):
		if self._scopeRect is None:
			self._captureScope(announce=False)

	def _movementStep(self, deltaX, deltaY, now=None):
		if now is None:
			now = time.monotonic()
		direction = (deltaX, deltaY)
		continuing = (
			direction == self._lastMovementDirection
			and self._lastMovementAt is not None
			and now - self._lastMovementAt <= MOVEMENT_REPEAT_WINDOW
		)
		if not continuing:
			self._movementStartedAt = now
		self._lastMovementDirection = direction
		self._lastMovementAt = now
		elapsed = now - self._movementStartedAt
		for index, threshold in enumerate(MOVEMENT_ACCELERATION_THRESHOLDS):
			if elapsed < threshold:
				return MOVEMENT_STEPS[index]
		return MOVEMENT_STEPS[-1]

	def _moveMouse(self, deltaX, deltaY):
		self._ensureScope()
		step = self._movementStep(deltaX, deltaY)
		x, y = winUser.getCursorPos()
		x += deltaX * step
		y += deltaY * step
		displays = [wx.Display(index).GetGeometry() for index in range(wx.Display.GetCount())]
		x, y = mouseHandler.getMouseRestrictedToScreens(x, y, displays)
		winUser.setCursorPos(x, y)
		actualX, actualY = winUser.getCursorPos()
		# Reuse NVDA's normal mouse-object and text-under-pointer processing.
		mouseHandler.executeMouseMoveEvent(actualX, actualY)
		self._reportBoundaryTransitions(actualX, actualY, displays)

	def _reportBoundaryTransitions(self, x, y, displays):
		messages = []
		if self._scopeRect:
			inside = self._containsPoint(self._scopeRect, x, y)
			if self._scopeInside is not None and inside != self._scopeInside:
				if inside:
					messages.append(_("Entered reference window: %s.") % self._scopeName)
				else:
					messages.append(_("Left reference window: %s.") % self._scopeName)
			self._scopeInside = inside
			nearWindowEdges = self._edgesNearPoint(self._scopeRect, x, y) if inside else {}
			newEdges = set(nearWindowEdges) - self._windowNearEdges
			if newEdges:
				edgeInfo = _(" and ").join(
					_("%(edge)s (%(distance)d px)") % {"edge": EDGE_NAMES[edge], "distance": nearWindowEdges[edge]} for edge in sorted(newEdges)
				)
				messages.append(_("Near the %s edge of the reference window.") % edgeInfo)
			self._windowNearEdges = set(nearWindowEdges)
		else:
			self._scopeInside = None
			self._windowNearEdges = set()

		currentDisplay = None
		for index, display in enumerate(displays):
			left, top = display.x, display.y
			right, bottom = left + display.width, top + display.height
			if left <= x < right and top <= y < bottom:
				currentDisplay = (index, left, top, right, bottom)
				break
		nearScreenEdges = {}
		if currentDisplay:
			index, left, top, right, bottom = currentDisplay
			screenRect = (left, top, right, bottom)
			nearScreenEdges = self._edgesNearPoint(screenRect, x, y)
			newScreenEdges = set(nearScreenEdges) - self._screenNearEdges
			if newScreenEdges:
				edgeInfo = _(" and ").join(
					_("%(edge)s (%(distance)d px)") % {"edge": EDGE_NAMES[edge], "distance": nearScreenEdges[edge]}
					for edge in sorted(newScreenEdges)
				)
				messages.append(_("Near the %s edge of the screen.") % edgeInfo)
		self._screenNearEdges = set(nearScreenEdges)
		if messages:
			ui.message(" ".join(messages))

	@staticmethod
	def _isInteractive(obj):
		try:
			if obj.role in INTERACTIVE_ROLES:
				return True
			return controlTypes.State.CLICKABLE in GlobalPlugin._statesForObject(obj)
		except Exception:
			return False

	@staticmethod
	def _direction(dx, dy):
		vertical = _("above") if dy < 0 else _("below") if dy > 0 else ""
		horizontal = _("to the left") if dx < 0 else _("to the right") if dx > 0 else ""
		return _(" and ").join(part for part in (vertical, horizontal) if part) or _("here")

	def _reportNearestInteractive(self):
		self._ensureScope()
		if not self._scopeObject or not self._scopeRect:
			ui.message(_("Set a reference window before searching for controls."))
			return
		x, y = winUser.getCursorPos()
		stack = [self._scopeObject]
		visited = set()
		closest = None
		visitedCount = 0
		while stack and visitedCount < MAX_OBJECTS_TO_SCAN:
			obj = stack.pop()
			identity = id(obj)
			if identity in visited:
				continue
			visited.add(identity)
			visitedCount += 1
			try:
				children = obj.children or []
			except Exception:
				children = []
			stack.extend(children)
			if not self._isInteractive(obj):
				continue
			rect = self._rectForObject(obj)
			if not rect or not self._rectIntersects(rect, self._scopeRect):
				continue
			states = self._statesForObject(obj)
			if controlTypes.State.INVISIBLE in states or controlTypes.State.OFFSCREEN in states:
				continue
			left, top, right, bottom = rect
			if self._containsPoint(rect, x, y):
				area = (right - left) * (bottom - top)
				if closest is None or closest[0] != 0 or area < closest[1]:
					closest = (0, area, obj, 0, 0)
				continue
			nearestX = min(max(x, left), right - 1)
			nearestY = min(max(y, top), bottom - 1)
			dx, dy = nearestX - x, nearestY - y
			distance = math.hypot(dx, dy)
			if closest is None or (closest[0] != 0 and distance < closest[0]):
				closest = (distance, 0, obj, dx, dy)
		if not closest:
			ui.message(
				_("No accessible interactive controls were found in the reference window. The search examines up to 2000 objects.")
			)
			return
		distance, _, obj, dx, dy = closest
		name = " ".join((obj.name or "").split()) or _("unnamed")
		role = getattr(obj.role, "displayString", str(obj.role))
		if distance == 0:
			ui.message(_("Pointer is over %(name)s, %(role)s.") % {"name": name, "role": role})
		else:
			direction = self._direction(dx, dy)
			ui.message(_("Nearest accessible control: %(name)s, %(role)s; about %(distance)d pixels %(direction)s.") % {"name": name, "role": role, "distance": round(distance), "direction": direction})
		if visitedCount >= MAX_OBJECTS_TO_SCAN:
			ui.message(_("The search was limited to 2000 objects."))

	@staticmethod
	def _getDoubleClickInterval():
		try:
			return ctypes.windll.user32.GetDoubleClickTime() / 1000
		except Exception:
			return 0.5

	def _releaseLeftButton(self, countAsClick=False):
		mouseHandler.executeMouseEvent(winUser.MOUSEEVENTF_LEFTUP, 0, 0)
		if countAsClick:
			# This timestamp matches the actual mouse-up event Windows received.
			self._lastLeftClickReleaseTime = time.monotonic()

	def _sendLeftDown(self):
		now = time.monotonic()
		doubleClick = (
			self._lastLeftClickReleaseTime is not None
			and now - self._lastLeftClickReleaseTime <= self._getDoubleClickInterval()
		)
		mouseHandler.executeMouseEvent(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0)
		ui.message(_("Double left click.") if doubleClick else _("Left click."))

	def _pressAndHoldLeftButton(self):
		with self._buttonStateLock:
			if self._leftButtonHeld or self._dragging:
				return False
			self._leftButtonHeld = True
		self._sendLeftDown()
		return True

	def _clickButton(self, downFlag, upFlag, buttonName):
		def performClick():
			now = time.monotonic()
			lastClick = self._lastSimpleClickAt.get(buttonName)
			doubleClick = lastClick is not None and now - lastClick <= self._getDoubleClickInterval()
			self._lastSimpleClickAt[buttonName] = None if doubleClick else now
			mouseHandler.executeMouseEvent(downFlag, 0, 0)
			mouseHandler.executeMouseEvent(upFlag, 0, 0)
			ui.message(_("Double click: %s.") % buttonName if doubleClick else _("Click: %s.") % buttonName)

		performClick()

	def _announceDragSelection(self):
		if not self._dragging:
			return
		try:
			obj = api.getMouseObject()
			states = obj.states or set() if obj else set()
		except Exception:
			obj = None
			states = set()
		if not obj:
			ui.message(_("Could not identify the object under the pointer to confirm selection."))
			return
		name = " ".join((obj.name or "").split()) or _("Unnamed item")
		if controlTypes.State.SELECTED in states:
			ui.message(_("%s is selected for dragging.") % name)
		elif controlTypes.State.SELECTABLE in states:
			ui.message(_("Could not confirm that %s was selected for dragging.") % name)
		else:
			ui.message(_("Could not confirm selection of %s for dragging.") % name)

	@script(gesture="kb:NVDA+numLock+numpadDivide")
	def script_holdLeftMouseButton(self, gesture):
		"""Holds the left mouse button until the numpad divide key is released."""
		self._pressAndHoldLeftButton()

	@script(gesture="kb:NVDA+numLock+numpadMultiply")
	def script_middleMouseClick(self, gesture):
		"""Clicks the middle mouse button."""
		self._clickButton(
			winUser.MOUSEEVENTF_MIDDLEDOWN,
			winUser.MOUSEEVENTF_MIDDLEUP,
			_("middle button"),
		)

	@script(gesture="kb:NVDA+numLock+numpadMinus")
	def script_rightMouseClick(self, gesture):
		"""Clicks the right mouse button."""
		self._clickButton(
			winUser.MOUSEEVENTF_RIGHTDOWN,
			winUser.MOUSEEVENTF_RIGHTUP,
			_("right button"),
		)

	@script(gesture="kb:NVDA+numLockNumpad0")
	def script_toggleDrag(self, gesture):
		"""Presses or releases the left button to perform drag and drop."""
		if self._dragKeyLatched:
			return
		self._dragKeyLatched = True
		with self._buttonStateLock:
			if self._leftButtonHeld:
				ui.message(_("Release the held left-click key before starting a drag."))
				return
			if self._dragging:
				self._dragging = False
				shouldRelease = True
			else:
				self._dragging = True
				shouldRelease = False
		if shouldRelease:
			def finishDrag():
				self._releaseLeftButton(countAsClick=False)
				ui.message(_("Drag-and-drop mode ended; left button released."))
			finishDrag()
		else:
			def startDrag():
				mouseHandler.executeMouseEvent(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0)
				ui.message(_("Drag-and-drop mode started."))
				core.callLater(150, self._announceDragSelection)
			startDrag()

	@script(gesture="kb:NVDA+numLockNumpad4")
	def script_moveMouseLeft(self, gesture):
		self._moveMouse(-1, 0)

	@script(gesture="kb:NVDA+numLockNumpad6")
	def script_moveMouseRight(self, gesture):
		self._moveMouse(1, 0)

	@script(gesture="kb:NVDA+numLockNumpad8")
	def script_moveMouseUp(self, gesture):
		self._moveMouse(0, -1)

	@script(gesture="kb:NVDA+numLockNumpad2")
	def script_moveMouseDown(self, gesture):
		self._moveMouse(0, 1)

	@script(gesture="kb:NVDA+numLockNumpad7")
	def script_moveMouseNorthwest(self, gesture):
		self._moveMouse(-1, -1)

	@script(gesture="kb:NVDA+numLockNumpad9")
	def script_moveMouseNortheast(self, gesture):
		self._moveMouse(1, -1)

	@script(gesture="kb:NVDA+numLockNumpad1")
	def script_moveMouseSouthwest(self, gesture):
		self._moveMouse(-1, 1)

	@script(gesture="kb:NVDA+numLockNumpad3")
	def script_moveMouseSoutheast(self, gesture):
		self._moveMouse(1, 1)

	@script(gesture="kb:NVDA+numLockNumpad5")
	def script_reportMousePosition(self, gesture):
		"""Reports current coordinates of the pointer."""
		x, y = winUser.getCursorPos()
		ui.message(_("Pointer: X %d, Y %d") % (x, y))

	@script(gesture="kb:NVDA+numLock+numpadPlus")
	def script_setWindowScope(self, gesture):
		"""Sets the current foreground window as the reference scope."""
		self._captureScope(announce=True)

	@script(gesture="kb:NVDA+numpadDecimal")
	def script_reportNearestInteractive(self, gesture):
		"""Reports the nearest accessible interactive object in the reference window."""
		self._reportNearestInteractive()
