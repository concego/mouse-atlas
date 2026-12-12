import builtins
import importlib.util
import sys
import types
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN_PATH = ROOT / "globalPlugins" / "mouseAtlas.py"


def install_nvda_stubs():
	addon_handler = types.ModuleType("addonHandler")
	addon_handler.initTranslation = lambda: setattr(
		builtins, "_", lambda message: message
	)
	addon_handler.AddonError = type("AddonError", (Exception,), {})

	control_types = types.ModuleType("controlTypes")
	role_names = [
		"BUTTON", "LINK", "CHECKBOX", "RADIOBUTTON", "TOGGLEBUTTON",
		"MENUITEM", "CHECKMENUITEM", "RADIOMENUITEM", "TAB", "SLIDER",
		"DROPDOWNBUTTON", "SPLITBUTTON", "MENUBUTTON", "TREEVIEWITEM",
		"LISTITEM", "ICON", "DESKTOPICON",
	]
	control_types.Role = types.SimpleNamespace(
		**{name: name.lower() for name in role_names}
	)
	control_types.State = types.SimpleNamespace(
		CLICKABLE="clickable",
		INVISIBLE="invisible",
		OFFSCREEN="offscreen",
		SELECTED="selected",
		SELECTABLE="selectable",
	)

	global_plugin_handler = types.ModuleType("globalPluginHandler")
	global_plugin_handler.GlobalPlugin = object

	script_handler = types.ModuleType("scriptHandler")
	script_handler.script = lambda **kwargs: (lambda function: function)

	stubs = {
		"addonHandler": addon_handler,
		"api": types.ModuleType("api"),
		"controlTypes": control_types,
		"core": types.ModuleType("core"),
		"globalPluginHandler": global_plugin_handler,
		"inputCore": types.ModuleType("inputCore"),
		"mouseHandler": types.ModuleType("mouseHandler"),
		"scriptHandler": script_handler,
		"ui": types.ModuleType("ui"),
		"winUser": types.ModuleType("winUser"),
		"wx": types.ModuleType("wx"),
	}
	sys.modules.update(stubs)


def load_plugin_module():
	install_nvda_stubs()
	spec = importlib.util.spec_from_file_location("mouseAtlasUnderTest", PLUGIN_PATH)
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


mouse_atlas = load_plugin_module()


class MovementAccelerationTests(unittest.TestCase):
	def setUp(self):
		self.state = types.SimpleNamespace(
			_lastMovementDirection=None,
			_movementStartedAt=None,
			_lastMovementAt=None,
		)

	def step(self, delta_x, delta_y, now):
		return mouse_atlas.GlobalPlugin._movementStep(
			self.state, delta_x, delta_y, now=now
		)

	def test_repeated_movement_accelerates_in_stages(self):
		steps = [
			self.step(1, 0, now)
			for now in (0.0, 0.2, 0.4, 0.6, 0.9, 1.1, 1.5, 1.6)
		]
		self.assertEqual(steps, [10, 10, 20, 20, 40, 40, 80, 80])

	def test_pause_resets_to_precise_step(self):
		self.step(1, 0, 0.0)
		self.assertEqual(self.step(1, 0, 1.0), 10)

	def test_direction_change_resets_to_precise_step(self):
		self.step(1, 0, 0.0)
		self.assertEqual(self.step(1, 0, 0.4), 20)
		self.assertEqual(self.step(0, 1, 0.5), 10)

	def test_diagonal_direction_accelerates_as_one_direction(self):
		self.assertEqual(self.step(1, -1, 0.0), 10)
		self.assertEqual(self.step(1, -1, 0.4), 20)


if __name__ == "__main__":
	unittest.main()
