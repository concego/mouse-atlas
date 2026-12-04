# Mouse Atlas prototype: read-only review-position probe.
# This script only reports information. It does not move or click the mouse.

import api
import globalPluginHandler
import textInfos
import ui
from scriptHandler import script


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	@script(gesture="kb:NVDA+alt+shift+m")
	def script_reportReviewPosition(self, gesture):
		"""Reports the review cursor text, screen point, and associated NVDA object."""
		try:
			position = api.getReviewPosition()
			character = position.copy()
			if character.isCollapsed:
				character.expand(textInfos.UNIT_CHARACTER)
			text = " ".join(character.text.split()) or "sem texto"
			obj = position.NVDAObjectAtStart
			name = " ".join((obj.name or "").split()) or "sem nome"
			role = getattr(obj.role, "name", str(obj.role))
			try:
				point = position.pointAtStart
			except (NotImplementedError, LookupError):
				ui.message(
					f"Revisão: {text}. Objeto: {name}, {role}. "
					"O NVDA não forneceu coordenadas para esta posição."
				)
				return
			ui.message(
				f"Revisão: {text}. Ponto: {point.x}, {point.y}. "
				f"Objeto associado: {name}, {role}."
			)
		except (NotImplementedError, LookupError, RuntimeError) as error:
			ui.message(
				"Mouse Atlas: não foi possível obter a posição da revisão "
				f"({type(error).__name__})."
			)
