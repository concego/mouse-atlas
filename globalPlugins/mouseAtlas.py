# Mouse Atlas prototype: directional mouse movement with NVDA mouse reporting.
# Step size is provisional and will be adjusted after user testing.

import globalPluginHandler
import mouseHandler
import ui
import winUser
import wx
from scriptHandler import script


STEP_SIZE = 10


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def _moveMouse(self, deltaX, deltaY):
		startX, startY = winUser.getCursorPos()
		x = startX + deltaX * STEP_SIZE
		y = startY + deltaY * STEP_SIZE
		displays = [wx.Display(index).GetGeometry() for index in range(wx.Display.GetCount())]
		x, y = mouseHandler.getMouseRestrictedToScreens(x, y, displays)
		winUser.setCursorPos(x, y)
		actualX, actualY = winUser.getCursorPos()
		# Reuse NVDA's normal mouse-object and text-under-pointer processing.
		mouseHandler.executeMouseMoveEvent(actualX, actualY)
		return (startX, startY), (actualX, actualY)

	def _moveDiagonally(self, deltaX, deltaY, direction):
		start, end = self._moveMouse(deltaX, deltaY)
		if start == end:
			ui.message(f"{direction}: ponteiro sem movimento; X {end[0]}, Y {end[1]}")
		else:
			ui.message(f"{direction}: X {end[0]}, Y {end[1]}")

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
		self._moveDiagonally(-1, -1, "Noroeste")

	@script(gesture="kb:NVDA+alt+numpad9")
	def script_moveMouseNortheast(self, gesture):
		self._moveDiagonally(1, -1, "Nordeste")

	@script(gesture="kb:NVDA+alt+numpad1")
	def script_moveMouseSouthwest(self, gesture):
		self._moveDiagonally(-1, 1, "Sudoeste")

	@script(gesture="kb:NVDA+alt+numpad3")
	def script_moveMouseSoutheast(self, gesture):
		self._moveDiagonally(1, 1, "Sudeste")

	@script(gesture="kb:NVDA+alt+numpad5")
	def script_reportMousePosition(self, gesture):
		"""Reports the current screen coordinates of the mouse pointer."""
		x, y = winUser.getCursorPos()
		ui.message(f"Ponteiro: X {x}, Y {y}")
