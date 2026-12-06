# Mouse Atlas experimental prototype for NVDA.
# Keyboard movement is in physical screen pixels. The step and edge threshold
# are provisional and should be validated with the user.

import math

import api
import controlTypes
import globalPluginHandler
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

	@staticmethod
	def _rectForObject(obj):
		try:
			location = obj.location
			if not location or location.width <= 0 or location.height <= 0:
				return None
			return (location.left, location.top, location.right, location.bottom)
		except Exception:
			return None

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
		self._scopeName = (obj.name or getattr(getattr(obj, "appModule", None), "appName", "janela"))
		self._scopeInside = None
		self._windowNearEdges = set()
		left, top, right, bottom = rect
		if announce:
			ui.message(
				f"Janela de referência: {self._scopeName}. "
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
			left, top, right, bottom = self._scopeRect
			inside = left <= x < right and top <= y < bottom
			if self._scopeInside is not None and inside != self._scopeInside:
				if inside:
					messages.append(f"Entrou na janela de referência: {self._scopeName}.")
				else:
					messages.append(f"Saiu da janela de referência: {self._scopeName}.")
			self._scopeInside = inside
			nearWindowEdges = set()
			if inside:
				distances = {
					"left": x - left,
					"right": right - 1 - x,
					"top": y - top,
					"bottom": bottom - 1 - y,
				}
				nearWindowEdges = {
					edge for edge, distance in distances.items()
					if 0 <= distance <= EDGE_WARNING_DISTANCE
				}
				newEdges = nearWindowEdges - self._windowNearEdges
				if newEdges:
					labels = " e ".join(EDGE_NAMES[edge] for edge in sorted(newEdges))
					messages.append(f"Perto da borda {labels} da janela de referência.")
			self._windowNearEdges = nearWindowEdges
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
		nearScreenEdges = set()
		if currentDisplay:
			index, left, top, right, bottom = currentDisplay
			distances = {
				"left": x - left,
				"right": right - 1 - x,
				"top": y - top,
				"bottom": bottom - 1 - y,
			}
			nearScreenEdges = {
				(index, edge) for edge, distance in distances.items()
				if 0 <= distance <= EDGE_WARNING_DISTANCE
			}
			newScreenEdges = nearScreenEdges - self._screenNearEdges
			if newScreenEdges:
				labels = " e ".join(EDGE_NAMES[edge] for _, edge in sorted(newScreenEdges))
				messages.append(f"Perto da borda {labels} da tela.")
		self._screenNearEdges = nearScreenEdges
		if messages:
			ui.message(" ".join(messages))

	@staticmethod
	def _containsPoint(rect, x, y):
		left, top, right, bottom = rect
		return left <= x < right and top <= y < bottom

	@staticmethod
	def _isInteractive(obj):
		try:
			if obj.role in INTERACTIVE_ROLES:
				return True
			return controlTypes.State.CLICKABLE in obj.states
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
			if not rect:
				continue
			left, top, right, bottom = rect
			if controlTypes.State.INVISIBLE in getattr(obj, "states", set()):
				continue
			if controlTypes.State.OFFSCREEN in getattr(obj, "states", set()):
				continue
			if self._containsPoint(rect, x, y):
				area = (right - left) * (bottom - top)
				if closest is None or closest[0] != 0 or area < closest[1]:
					closest = (0, area, obj, rect, 0, 0)
				continue
			nearestX = min(max(x, left), right - 1)
			nearestY = min(max(y, top), bottom - 1)
			dx, dy = nearestX - x, nearestY - y
			distance = math.hypot(dx, dy)
			if closest is None or closest[0] != 0 and distance < closest[0]:
				closest = (distance, 0, obj, rect, dx, dy)
		if not closest:
			ui.message(
				"Não encontrei controles interativos acessíveis na janela de referência. "
				"Árvore examinada: até 2000 objetos."
			)
			return
		distance, _, obj, _, dx, dy = closest
		name = " ".join((obj.name or "").split()) or "sem nome"
		role = getattr(obj.role, "displayString", str(obj.role))
		if distance == 0:
			ui.message(f"O ponteiro está sobre {name}, {role}.")
		else:
			direction = self._direction(dx, dy)
			ui.message(
				f"Controle acessível mais próximo: {name}, {role}; "
				f"aproximadamente {round(distance)} pixels {direction}. "
			)
		if visitedCount >= MAX_OBJECTS_TO_SCAN:
			ui.message("A busca foi limitada a 2000 objetos.")

	@script(gesture="kb:NVDA+alt+numpad4")
	def script_moveMouseLeft(self, gesture):
		self._moveMouse(-1, 0)

	@script(gesture="kb:NVDA+alt+numpad6")
	def script_moveMouseRight(self, gesture):
		self._moveMouse(1, 0)

	@script(gesture="kb:NVDA+alt+numpad8")
	def script_moveMouseUp(self, gesture):
		self._moveMouse(0, -1)

	@script(gesture="kb:NVDA+alt+numpad2")
	def script_moveMouseDown(self, gesture):
		self._moveMouse(0, 1)

	@script(gesture="kb:NVDA+alt+numpad7")
	def script_moveMouseNorthwest(self, gesture):
		self._moveMouse(-1, -1)

	@script(gesture="kb:NVDA+alt+numpad9")
	def script_moveMouseNortheast(self, gesture):
		self._moveMouse(1, -1)

	@script(gesture="kb:NVDA+alt+numpad1")
	def script_moveMouseSouthwest(self, gesture):
		self._moveMouse(-1, 1)

	@script(gesture="kb:NVDA+alt+numpad3")
	def script_moveMouseSoutheast(self, gesture):
		self._moveMouse(1, 1)

	@script(gesture="kb:NVDA+alt+numpad5")
	def script_reportMousePosition(self, gesture):
		"""Reports current coordinates of the pointer."""
		x, y = winUser.getCursorPos()
		ui.message(f"Ponteiro: X {x}, Y {y}")

	@script(gesture="kb:NVDA+alt+numpadPlus")
	def script_setWindowScope(self, gesture):
		"""Sets the current foreground window as the reference scope."""
		self._captureScope(announce=True)

	@script(gesture="kb:NVDA+alt+numpadEnter")
	def script_reportNearestInteractive(self, gesture):
		"""Reports the nearest accessible interactive object in the reference window."""
		self._reportNearestInteractive()
