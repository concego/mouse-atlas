# Mouse Atlas experimental prototype for NVDA.
# Movement and edge thresholds are provisional and require user testing.

import ctypes
import math
import threading
import time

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


STEP_SIZE = 10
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
	"left": "esquerda",
	"right": "direita",
	"top": "superior",
	"bottom": "inferior",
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
		self._lastLeftReleaseTime = None
		self._lastLeftReleaseWasClick = False
		self._lastSimpleClickAt = {}
		self._pendingMouseActions = []
		self._pendingMouseActionsLock = threading.Lock()
		inputCore.decide_handleRawKey.register(self._handleRawKey)

	def terminate(self):
		inputCore.decide_handleRawKey.unregister(self._handleRawKey)
		with self._buttonStateLock:
			shouldReleaseLeft = self._leftButtonHeld or self._dragging
			self._leftButtonHeld = False
			self._dragging = False
		with self._pendingMouseActionsLock:
			self._pendingMouseActions.clear()
		if shouldReleaseLeft:
			mouseHandler.executeMouseEvent(winUser.MOUSEEVENTF_LEFTUP, 0, 0)
		super().terminate()

	def _handleRawKey(self, vkCode, scanCode, extended, pressed, injected):
		if injected:
			return True
		if vkCode == winUser.VK_DIVIDE and not pressed:
			now = time.monotonic()
			with self._buttonStateLock:
				shouldReleaseLeft = self._leftButtonHeld
				startedAt = self._leftButtonStartedAt
				self._leftButtonHeld = False
				self._leftButtonStartedAt = None
			if shouldReleaseLeft:
				interval = self._getDoubleClickInterval()
				self._lastLeftReleaseWasClick = startedAt is not None and now - startedAt <= interval
				self._lastLeftReleaseTime = now
				# The raw keyboard hook runs off the NVDA core thread.
				core.callLater(0, self._queueMouseAction, self._releaseLeftButton)
		elif vkCode == winUser.VK_NUMPAD0 and not pressed:
			self._dragKeyLatched = False
		elif vkCode in (winUser.VK_MENU, winUser.VK_LMENU, winUser.VK_RMENU) and not pressed:
			# Never send mouse input while Alt is held: Windows treats it as Alt-click.
			core.callLater(0, self._flushPendingMouseActions)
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
				ui.message("Não consegui identificar a janela em primeiro plano.")
			return False
		rect = self._rectForObject(obj)
		if not rect:
			if announce:
				ui.message("A janela em primeiro plano não forneceu uma área de tela utilizável.")
			return False
		self._scopeObject = obj
		self._scopeRect = rect
		self._scopeName = obj.name or getattr(getattr(obj, "appModule", None), "appName", "janela")
		x, y = winUser.getCursorPos()
		self._scopeInside = self._containsPoint(rect, x, y)
		self._windowNearEdges = set()
		left, top, right, bottom = rect
		if announce:
			relation = "dentro" if self._scopeInside else "fora"
			ui.message(
				f"Janela de referência: {self._scopeName}. Ponteiro {relation} da janela. "
				f"X {left}, Y {top}; largura {right - left}, altura {bottom - top} pixels."
			)
		return True

	def _ensureScope(self):
		if self._scopeRect is None:
			self._captureScope(announce=False)

	def _moveMouse(self, deltaX, deltaY):
		self._ensureScope()
		x, y = winUser.getCursorPos()
		x += deltaX * STEP_SIZE
		y += deltaY * STEP_SIZE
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
					messages.append(f"Entrou na janela de referência: {self._scopeName}.")
				else:
					messages.append(f"Saiu da janela de referência: {self._scopeName}.")
			self._scopeInside = inside
			nearWindowEdges = self._edgesNearPoint(self._scopeRect, x, y) if inside else {}
			newEdges = set(nearWindowEdges) - self._windowNearEdges
			if newEdges:
				edgeInfo = " e ".join(
					f"{EDGE_NAMES[edge]} ({nearWindowEdges[edge]} px)" for edge in sorted(newEdges)
				)
				messages.append(f"Perto da borda {edgeInfo} da janela de referência.")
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
				edgeInfo = " e ".join(
					f"{EDGE_NAMES[edge]} ({nearScreenEdges[edge]} px)"
					for edge in sorted(newScreenEdges)
				)
				messages.append(f"Perto da borda {edgeInfo} da tela.")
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
		vertical = "acima" if dy < 0 else "abaixo" if dy > 0 else ""
		horizontal = "à esquerda" if dx < 0 else "à direita" if dx > 0 else ""
		return " e ".join(part for part in (vertical, horizontal) if part) or "aqui"

	def _reportNearestInteractive(self):
		self._ensureScope()
		if not self._scopeObject or not self._scopeRect:
			ui.message("Defina uma janela de referência antes de procurar controles.")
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
				"Não encontrei controles interativos acessíveis na janela de referência. "
				"A busca examina até 2000 objetos."
			)
			return
		distance, _, obj, dx, dy = closest
		name = " ".join((obj.name or "").split()) or "sem nome"
		role = getattr(obj.role, "displayString", str(obj.role))
		if distance == 0:
			ui.message(f"O ponteiro está sobre {name}, {role}.")
		else:
			direction = self._direction(dx, dy)
			ui.message(
				f"Controle acessível mais próximo: {name}, {role}; "
				f"aproximadamente {round(distance)} pixels {direction}."
			)
		if visitedCount >= MAX_OBJECTS_TO_SCAN:
			ui.message("A busca foi limitada a 2000 objetos.")

	@staticmethod
	def _getDoubleClickInterval():
		try:
			return ctypes.windll.user32.GetDoubleClickTime() / 1000
		except Exception:
			return 0.5

	def _altIsPressed(self):
		"""Avoid Windows interpreting addon mouse actions as Alt-clicks."""
		altKeys = (winUser.VK_MENU, winUser.VK_LMENU, winUser.VK_RMENU)
		return any(winUser.getAsyncKeyState(key) & 0x8000 for key in altKeys)

	def _queueMouseAction(self, action):
		if self._altIsPressed():
			with self._pendingMouseActionsLock:
				self._pendingMouseActions.append(action)
			return
		action()

	def _flushPendingMouseActions(self):
		if self._altIsPressed():
			core.callLater(20, self._flushPendingMouseActions)
			return
		with self._pendingMouseActionsLock:
			actions = self._pendingMouseActions
			self._pendingMouseActions = []
		for action in actions:
			action()

	def _releaseLeftButton(self):
		mouseHandler.executeMouseEvent(winUser.MOUSEEVENTF_LEFTUP, 0, 0)

	def _sendLeftDown(self, announcement):
		mouseHandler.executeMouseEvent(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0)
		ui.message(announcement)

	def _pressAndHoldLeftButton(self):
		now = time.monotonic()
		with self._buttonStateLock:
			if self._leftButtonHeld or self._dragging:
				return False
			self._leftButtonHeld = True
			self._leftButtonStartedAt = now
		doubleClick = (
			self._lastLeftReleaseWasClick
			and self._lastLeftReleaseTime is not None
			and now - self._lastLeftReleaseTime <= self._getDoubleClickInterval()
		)
		self._lastLeftReleaseWasClick = False
		self._queueMouseAction(
			lambda: self._sendLeftDown(
				"Clique esquerdo duplo." if doubleClick else "Clique esquerdo pressionado."
			)
		)
		return True

	def _clickButton(self, downFlag, upFlag, buttonName):
		now = time.monotonic()
		lastClick = self._lastSimpleClickAt.get(buttonName)
		doubleClick = lastClick is not None and now - lastClick <= self._getDoubleClickInterval()
		self._lastSimpleClickAt[buttonName] = None if doubleClick else now
		announcement = f"Clique {buttonName} duplo." if doubleClick else f"Clique {buttonName}."

		def performClick():
			mouseHandler.executeMouseEvent(downFlag, 0, 0)
			mouseHandler.executeMouseEvent(upFlag, 0, 0)
			ui.message(announcement)

		self._queueMouseAction(performClick)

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
			ui.message("Não consegui identificar o elemento sob o ponteiro para confirmar a seleção.")
			return
		name = " ".join((obj.name or "").split()) or "Elemento sem nome"
		if controlTypes.State.SELECTED in states:
			ui.message(f"{name} está selecionado para arrastar.")
		elif controlTypes.State.SELECTABLE in states:
			ui.message(f"Não consegui confirmar que {name} foi selecionado para arrastar.")
		else:
			ui.message(f"Não consegui confirmar a seleção de {name} para arrastar.")

	@script(gesture="kb:NVDA+alt+numLock+numpadDivide")
	def script_holdLeftMouseButton(self, gesture):
		"""Holds the left mouse button until the numpad divide key is released."""
		self._pressAndHoldLeftButton()

	@script(gesture="kb:NVDA+alt+numLock+numpadMultiply")
	def script_middleMouseClick(self, gesture):
		"""Clicks the middle mouse button."""
		self._clickButton(
			winUser.MOUSEEVENTF_MIDDLEDOWN,
			winUser.MOUSEEVENTF_MIDDLEUP,
			"do meio",
		)

	@script(gesture="kb:NVDA+alt+numLock+numpadMinus")
	def script_rightMouseClick(self, gesture):
		"""Clicks the right mouse button."""
		self._clickButton(
			winUser.MOUSEEVENTF_RIGHTDOWN,
			winUser.MOUSEEVENTF_RIGHTUP,
			"direito",
		)

	@script(gesture="kb:NVDA+alt+numLockNumpad0")
	def script_toggleDrag(self, gesture):
		"""Presses or releases the left button to perform drag and drop."""
		if self._dragKeyLatched:
			return
		self._dragKeyLatched = True
		with self._buttonStateLock:
			if self._leftButtonHeld:
				ui.message("Solte a tecla de clique esquerdo antes de iniciar o arraste.")
				return
			if self._dragging:
				self._dragging = False
				shouldRelease = True
			else:
				self._dragging = True
				shouldRelease = False
		if shouldRelease:
			def finishDrag():
				self._releaseLeftButton()
				ui.message("Modo de arrastar e soltar encerrado; botão esquerdo liberado.")
			self._queueMouseAction(finishDrag)
		else:
			def startDrag():
				mouseHandler.executeMouseEvent(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0)
				ui.message("Modo de arrastar e soltar ativado.")
				core.callLater(150, self._announceDragSelection)
			self._queueMouseAction(startDrag)

	@script(gesture="kb:NVDA+alt+numLockNumpad4")
	def script_moveMouseLeft(self, gesture):
		self._moveMouse(-1, 0)

	@script(gesture="kb:NVDA+alt+numLockNumpad6")
	def script_moveMouseRight(self, gesture):
		self._moveMouse(1, 0)

	@script(gesture="kb:NVDA+alt+numLockNumpad8")
	def script_moveMouseUp(self, gesture):
		self._moveMouse(0, -1)

	@script(gesture="kb:NVDA+alt+numLockNumpad2")
	def script_moveMouseDown(self, gesture):
		self._moveMouse(0, 1)

	@script(gesture="kb:NVDA+alt+numLockNumpad7")
	def script_moveMouseNorthwest(self, gesture):
		self._moveMouse(-1, -1)

	@script(gesture="kb:NVDA+alt+numLockNumpad9")
	def script_moveMouseNortheast(self, gesture):
		self._moveMouse(1, -1)

	@script(gesture="kb:NVDA+alt+numLockNumpad1")
	def script_moveMouseSouthwest(self, gesture):
		self._moveMouse(-1, 1)

	@script(gesture="kb:NVDA+alt+numLockNumpad3")
	def script_moveMouseSoutheast(self, gesture):
		self._moveMouse(1, 1)

	@script(gesture="kb:NVDA+alt+numLockNumpad5")
	def script_reportMousePosition(self, gesture):
		"""Reports current coordinates of the pointer."""
		x, y = winUser.getCursorPos()
		ui.message(f"Ponteiro: X {x}, Y {y}")

	@script(gesture="kb:NVDA+alt+numLock+numpadPlus")
	def script_setWindowScope(self, gesture):
		"""Sets the current foreground window as the reference scope."""
		self._captureScope(announce=True)

	@script(gesture="kb:NVDA+alt+numpadEnter")
	def script_reportNearestInteractive(self, gesture):
		"""Reports the nearest accessible interactive object in the reference window."""
		self._reportNearestInteractive()
