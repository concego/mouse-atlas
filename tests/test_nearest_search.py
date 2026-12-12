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
		"LISTITEM", "ICON", "DESKTOPICON", "EDITABLETEXT", "COMBOBOX",
		"SPINBUTTON", "SCROLLBAR", "MENU", "MENUBAR", "WINDOW", "TEXT",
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

	api = types.ModuleType("api")
	api.getMouseObject = lambda: None
	api.getForegroundObject = lambda: None
	api.getFocusObject = lambda: None

	core = types.ModuleType("core")
	core.scheduled = []
	core.callLater = lambda delay, function, *args: core.scheduled.append(
		(delay, function, args)
	)

	ui = types.ModuleType("ui")
	ui.messages = []
	ui.message = ui.messages.append

	win_user = types.ModuleType("winUser")
	win_user.getCursorPos = lambda: (500, 500)

	stubs = {
		"addonHandler": addon_handler,
		"api": api,
		"controlTypes": control_types,
		"core": core,
		"globalPluginHandler": global_plugin_handler,
		"inputCore": types.ModuleType("inputCore"),
		"mouseHandler": types.ModuleType("mouseHandler"),
		"scriptHandler": script_handler,
		"ui": ui,
		"winUser": win_user,
		"wx": types.ModuleType("wx"),
	}
	sys.modules.update(stubs)
	return stubs


STUBS = install_nvda_stubs()
spec = importlib.util.spec_from_file_location("mouseAtlasNearestUnderTest", PLUGIN_PATH)
mouse_atlas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mouse_atlas)


class FakeObject:
	def __init__(self, name, role, rect, states=None):
		self.name = name
		self.role = role
		self.states = states or set()
		self.parent = None
		self.next = None
		self.previous = None
		self.firstChild = None
		self.children = []
		if rect is None:
			self.location = None
		else:
			left, top, right, bottom = rect
			self.location = types.SimpleNamespace(
				left=left,
				top=top,
				right=right,
				bottom=bottom,
				width=right - left,
				height=bottom - top,
			)

	def add_children(self, children):
		self.children = children
		self.firstChild = children[0] if children else None
		for index, child in enumerate(children):
			child.parent = self
			child.previous = children[index - 1] if index else None
			child.next = children[index + 1] if index + 1 < len(children) else None
		return self


class NearestSearchTests(unittest.TestCase):
	def setUp(self):
		STUBS["core"].scheduled.clear()
		STUBS["ui"].messages.clear()
		mouse_atlas.NEARBY_SEARCH_SLICE_SECONDS = 0.01
		mouse_atlas.NEARBY_SEARCH_MAX_OBJECTS = 4000
		mouse_atlas.NEARBY_SEARCH_MAX_SECONDS = 3.0
		self.plugin = object.__new__(mouse_atlas.GlobalPlugin)
		self.plugin._nearbySearch = None
		self.plugin._nearbySearchGeneration = 0
		self.plugin._scopeObject = None

	def run_scheduled(self, limit=100):
		for _ in range(limit):
			if not STUBS["core"].scheduled:
				break
			_, function, args = STUBS["core"].scheduled.pop(0)
			function(*args)

	def build_tree(self, controls):
		mouse_object = FakeObject("Background", "text", (490, 490, 510, 510))
		root = FakeObject("Window", "window", (0, 0, 1600, 1000))
		root.add_children([mouse_object] + controls)
		STUBS["api"].getMouseObject = lambda: mouse_object
		STUBS["api"].getForegroundObject = lambda: root
		return root, mouse_object

	def test_finds_nearby_editable_and_ignores_far_button(self):
		far = FakeObject("Far away", "button", (1700, 500, 1800, 540))
		edit = FakeObject("Search", "editabletext", (560, 490, 700, 530))
		combo = FakeObject("Choice", "combobox", (650, 490, 760, 530))
		self.build_tree([far, edit, combo])

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertEqual(
			STUBS["ui"].messages[0],
			"Searching within 800 pixels of the pointer.",
		)
		self.assertIn("Search, editabletext", STUBS["ui"].messages[-1])
		self.assertIn("60 pixels to the right", STUBS["ui"].messages[-1])
		self.assertNotIn("Far away", " ".join(STUBS["ui"].messages))

	def test_reports_when_nothing_is_within_radius(self):
		far = FakeObject("Far away", "button", (1700, 500, 1800, 540))
		self.build_tree([far])

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertEqual(
			STUBS["ui"].messages[-1],
			"No interactive control within 800 pixels of the pointer.",
		)

	def test_search_yields_between_slices(self):
		controls = [
			FakeObject(f"Button {index}", "button", (520 + index, 490, 540 + index, 510))
			for index in range(20)
		]
		self.build_tree(controls)
		mouse_atlas.NEARBY_SEARCH_SLICE_SECONDS = 0

		self.plugin._reportNearestInteractive()
		_, function, args = STUBS["core"].scheduled.pop(0)
		function(*args)

		self.assertEqual(len(STUBS["ui"].messages), 1)
		self.assertTrue(STUBS["core"].scheduled)
		self.assertIsNotNone(self.plugin._nearbySearch)

	def test_second_press_cancels_and_stale_callback_is_ignored(self):
		button = FakeObject("OK", "button", (520, 490, 580, 530))
		self.build_tree([button])

		self.plugin._reportNearestInteractive()
		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertEqual(STUBS["ui"].messages[-1], "Nearby search cancelled.")
		self.assertIsNone(self.plugin._nearbySearch)
		self.assertNotIn("OK", " ".join(STUBS["ui"].messages))

	def test_long_row_of_far_siblings_does_not_hide_nearby_target(self):
		far_icons = [
			FakeObject(f"Far icon {index}", "listitem", (1700, index * 20, 1760, index * 20 + 16))
			for index in range(60)
		]
		target = FakeObject("Nearby target", "button", (560, 490, 640, 530))
		self.build_tree(far_icons + [target])

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertIn("Nearby target, button", STUBS["ui"].messages[-1])

	def test_object_limit_reports_partial_result(self):
		controls = [
			FakeObject(f"Button {index}", "button", (520 + index, 490, 540 + index, 510))
			for index in range(20)
		]
		self.build_tree(controls)
		mouse_atlas.NEARBY_SEARCH_MAX_OBJECTS = 1

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertIn("result may be incomplete", STUBS["ui"].messages[-1])


if __name__ == "__main__":
	unittest.main()
