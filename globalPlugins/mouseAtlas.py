# Mouse Atlas experimental prototype for NVDA.
# Movement and edge thresholds are provisional and require user testing.

import ctypes
import heapq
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
NEARBY_SEARCH_RADIUS = 800
NEARBY_SEARCH_SLICE_SECONDS = 0.01
NEARBY_SEARCH_MAX_SECONDS = 3.0
NEARBY_SEARCH_MAX_OBJECTS = 4000
NEARBY_SEARCH_MAX_DEPTH = 64

_INTERACTIVE_ROLE_NAMES = (
	"BUTTON",
	"LINK",
	"CHECKBOX",
	"RADIOBUTTON",
	"TOGGLEBUTTON",
	"MENUITEM",
	"CHECKMENUITEM",
	"RADIOMENUITEM",
	"TAB",
	"SLIDER",
	"DROPDOWNBUTTON",
	"SPLITBUTTON",
	"MENUBUTTON",
	"TREEVIEWITEM",
	"LISTITEM",
	"ICON",
	"DESKTOPICON",
	"EDITABLETEXT",
	"COMBOBOX",
	"SPINBUTTON",
	"SCROLLBAR",
)
INTERACTIVE_ROLES = {
	role
	for role in (
		getattr(controlTypes.Role, name, None) for name in _INTERACTIVE_ROLE_NAMES
	)
	if role is not None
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
		self._nearbySearch = None
		self._nearbySearchGeneration = 0
		inputCore.decide_handleRawKey.register(self._handleRawKey)

	def terminate(self):
		self._cancelNearbySearch()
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
		self._cancelNearbySearch()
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

	@staticmethod
	def _safeObjectAttribute(obj, name):
		try:
			return getattr(obj, name, None)
		except Exception:
			return None

	@staticmethod
	def _distanceToRect(rect, x, y):
		left, top, right, bottom = rect
		nearestX = min(max(x, left), right - 1)
		nearestY = min(max(y, top), bottom - 1)
		dx, dy = nearestX - x, nearestY - y
		return math.hypot(dx, dy), dx, dy

	def _cancelNearbySearch(self, announce=False):
		if self._nearbySearch is None:
			return False
		self._nearbySearch = None
		self._nearbySearchGeneration += 1
		if announce:
			ui.message(_("Nearby search cancelled."))
		return True

	def _objectIdentity(self, obj):
		handle = self._safeObjectAttribute(obj, "windowHandle")
		if handle:
			return (
				"handle",
				handle,
				str(self._safeObjectAttribute(obj, "role")),
				self._rectForObject(obj),
				self._safeObjectAttribute(obj, "name"),
			)
		return ("id", id(obj))

	def _queueNearbyTask(self, search, kind, obj, depth, expandAlways=False):
		if obj is None or depth > NEARBY_SEARCH_MAX_DEPTH:
			return
		key = (kind, self._objectIdentity(obj))
		if key in search["seen"]:
			return
		# Keep a reference so an id cannot be reused by a different wrapper
		# while this search is alive.
		search["seen"][key] = obj
		priority = 0
		rect = self._rectForObject(obj)
		if rect:
			priority = self._distanceToRect(rect, search["x"], search["y"])[0]
		search["counter"] += 1
		heapq.heappush(
			search["queue"],
			(priority, search["counter"], kind, obj, depth, expandAlways),
		)

	def _queueNearbyObject(self, search, obj, depth, expandAlways=False):
		self._queueNearbyTask(search, "object", obj, depth, expandAlways)

	def _processNearbyCursor(self, search, obj, depth):
		# Walk every sibling of a relevant container. The previous search
		# abandoned a row after 25 distant siblings, which missed desktop
		# icons and controls later in long wx/Qt sibling lists.
		search["visitedCount"] += 1
		rect = self._rectForObject(obj)
		if rect is None or self._distanceToRect(
			rect, search["x"], search["y"]
		)[0] <= NEARBY_SEARCH_RADIUS:
			self._queueNearbyObject(search, obj, depth)
		nextObj = self._safeObjectAttribute(obj, "next")
		if nextObj is not None:
			self._queueNearbyTask(search, "child", nextObj, depth)

	def _processNearbyObject(self, search, obj, depth, expandAlways=False):
		search["visitedCount"] += 1
		states = self._statesForObject(obj)
		if not expandAlways and (
			controlTypes.State.INVISIBLE in states
			or controlTypes.State.OFFSCREEN in states
		):
			return
		rect = self._rectForObject(obj)
		distance = None
		dx = dy = 0
		if rect:
			distance, dx, dy = self._distanceToRect(rect, search["x"], search["y"])
			if distance > NEARBY_SEARCH_RADIUS and not expandAlways:
				return
			if distance <= NEARBY_SEARCH_RADIUS and self._isInteractive(obj):
				area = (rect[2] - rect[0]) * (rect[3] - rect[1])
				closest = search["closest"]
				if (
					closest is None
					or distance < closest[0]
					or (distance == closest[0] == 0 and area < closest[1])
				):
					search["closest"] = (distance, area, obj, dx, dy)
		# Structured descent only: expand children of roots/ancestors and of
		# containers that intersect the search radius (or have no usable
		# rectangle). Do not wander through parent/next/previous links from
		# every node; that graph walk burned the budget on irrelevant areas.
		if depth >= NEARBY_SEARCH_MAX_DEPTH:
			return
		if not expandAlways and rect is not None and distance > NEARBY_SEARCH_RADIUS:
			return
		firstChild = self._safeObjectAttribute(obj, "firstChild")
		if firstChild is not None:
			self._queueNearbyTask(search, "child", firstChild, depth + 1)

	def _rootForObject(self, obj):
		root = obj
		seen = set()
		for _ in range(NEARBY_SEARCH_MAX_DEPTH):
			if root is None:
				break
			identity = self._objectIdentity(root)
			if identity in seen:
				break
			seen.add(identity)
			parent = self._safeObjectAttribute(root, "parent")
			if parent is None:
				break
			root = parent
		return root

	def _finishNearbySearch(self, search, partial=False):
		if self._nearbySearch is not search:
			return
		self._nearbySearch = None
		self._nearbySearchGeneration += 1
		closest = search["closest"]
		if closest is None:
			if partial:
				ui.message(
					_(
						"No interactive control was found within %(radius)d pixels before the search limit; the result may be incomplete."
					)
					% {"radius": NEARBY_SEARCH_RADIUS}
				)
			else:
				ui.message(
					_("No interactive control within %(radius)d pixels of the pointer.")
					% {"radius": NEARBY_SEARCH_RADIUS}
				)
			return
		distance, area, obj, dx, dy = closest
		name = " ".join((self._safeObjectAttribute(obj, "name") or "").split()) or _(
			"unnamed"
		)
		roleValue = self._safeObjectAttribute(obj, "role")
		role = getattr(roleValue, "displayString", str(roleValue))
		if distance == 0:
			message = _("Pointer is over %(name)s, %(role)s.") % {
				"name": name,
				"role": role,
			}
		else:
			message = _(
				"Nearest accessible control: %(name)s, %(role)s; about %(distance)d pixels %(direction)s."
			) % {
				"name": name,
				"role": role,
				"distance": round(distance),
				"direction": self._direction(dx, dy),
			}
		if partial:
			message += " " + _(
				"The search stopped at its limit; a closer control may exist."
			)
		ui.message(message)

	def _runNearbySearchSlice(self, generation):
		search = self._nearbySearch
		if search is None or generation != self._nearbySearchGeneration:
			return
		if (
			search["visitedCount"] >= NEARBY_SEARCH_MAX_OBJECTS
			or time.monotonic() - search["startedAt"] >= NEARBY_SEARCH_MAX_SECONDS
		):
			self._finishNearbySearch(search, partial=bool(search["queue"]))
			return
		deadline = time.monotonic() + NEARBY_SEARCH_SLICE_SECONDS
		while search["queue"]:
			priority, counter, kind, obj, depth, expandAlways = heapq.heappop(
				search["queue"]
			)
			if kind == "object":
				self._processNearbyObject(search, obj, depth, expandAlways)
			else:
				self._processNearbyCursor(search, obj, depth)
			if search["visitedCount"] >= NEARBY_SEARCH_MAX_OBJECTS:
				self._finishNearbySearch(search, partial=bool(search["queue"]))
				return
			if time.monotonic() >= deadline:
				break
		if not search["queue"]:
			self._finishNearbySearch(search)
			return
		if time.monotonic() - search["startedAt"] >= NEARBY_SEARCH_MAX_SECONDS:
			self._finishNearbySearch(search, partial=True)
			return
		core.callLater(10, self._runNearbySearchSlice, generation)

	def _reportNearestInteractive(self):
		if self._cancelNearbySearch(announce=True):
			return
		x, y = winUser.getCursorPos()
		search = {
			"x": x,
			"y": y,
			"queue": [],
			"seen": {},
			"counter": 0,
			"visitedCount": 0,
			"closest": None,
			"startedAt": time.monotonic(),
		}
		seeds = []
		for getterName in ("getMouseObject", "getForegroundObject", "getFocusObject"):
			getter = getattr(api, getterName, None)
			if getter is None:
				continue
			try:
				obj = getter()
			except Exception:
				obj = None
			if obj is None:
				continue
			# Queue the object itself and its topmost ancestor. The ancestor
			# reaches desktop/taskbar/application trees even when the
			# foreground window is a different surface.
			for seed in (obj, self._rootForObject(obj)):
				if seed is not None and all(
					self._objectIdentity(seed) != self._objectIdentity(existing)
					for existing in seeds
				):
					seeds.append(seed)
		if not seeds and self._scopeObject is not None:
			seeds.append(self._scopeObject)
		if not seeds:
			ui.message(
				_("Could not identify an accessible object near the pointer.")
			)
			return
		for seed in seeds:
			self._queueNearbyObject(search, seed, 0, expandAlways=True)
		self._nearbySearch = search
		self._nearbySearchGeneration += 1
		generation = self._nearbySearchGeneration
		ui.message(
			_("Searching within %(radius)d pixels of the pointer.")
			% {"radius": NEARBY_SEARCH_RADIUS}
		)
		core.callLater(0, self._runNearbySearchSlice, generation)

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
		"""Reports the nearest accessible interactive object within 800 pixels."""
		self._reportNearestInteractive()
