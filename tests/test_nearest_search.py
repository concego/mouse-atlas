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
	api.navigator_objects = []
	api.setNavigatorObject = lambda obj: api.navigator_objects.append(obj)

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
	win_user.cursor_positions = []
	win_user.setCursorPos = lambda x, y: win_user.cursor_positions.append((x, y))
	win_user.VK_INSERT = 0x2D
	win_user.VK_CAPITAL = 0x14
	win_user.VK_DIVIDE = 0x6F
	win_user.VK_NUMPAD0 = 0x60

	stubs = {
		"addonHandler": addon_handler,
		"api": api,
		"controlTypes": control_types,
		"core": core,
		"globalPluginHandler": global_plugin_handler,
		"inputCore": types.ModuleType("inputCore"),
		"mouseHandler": types.SimpleNamespace(
			executeMouseMoveEvent=lambda x, y: None,
			executeMouseEvent=lambda *args: None,
		),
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


class WideSearchTests(unittest.TestCase):
	def setUp(self):
		STUBS["core"].scheduled.clear()
		STUBS["ui"].messages.clear()
		mouse_atlas.NEARBY_SEARCH_SLICE_SECONDS = 0.01
		self.plugin = object.__new__(mouse_atlas.GlobalPlugin)
		self.plugin._nearbySearch = None
		self.plugin._nearbySearchGeneration = 0
		self.plugin._lastWideSearchStartedAt = None
		self.plugin._lastWideTriggerAt = None
		self.plugin._lastWidePressAt = None
		self.plugin._searchSession = None
		self.plugin._lastWideTriggerAt = None
		self.plugin._lastWidePressAt = None
		self.plugin._searchSession = None
		self.plugin._scopeObject = None

	def run_scheduled(self, limit=200):
		for _ in range(limit):
			if not STUBS["core"].scheduled:
				break
			_, function, args = STUBS["core"].scheduled.pop(0)
			function(*args)

	def build_window(self, controls, focus_child=None):
		root = FakeObject("Window", "window", (0, 0, 2400, 1000))
		focus = focus_child
		if focus is None:
			focus = FakeObject("Focused text", "text", (100, 100, 200, 140))
			root.add_children([focus, *controls])
		else:
			root.add_children(controls)
		STUBS["api"].getFocusObject = lambda: focus
		STUBS["api"].getForegroundObject = lambda: root
		STUBS["api"].getMouseObject = lambda: None
		return root

	def test_wide_search_finds_target_beyond_nearby_radius(self):
		target = FakeObject("Far target", "button", (1700, 490, 1800, 530))
		self.build_window([target])

		self.plugin._reportWideInteractive()
		self.run_scheduled()

		self.assertEqual(
			STUBS["ui"].messages[0], "Searching the whole current window..."
		)
		self.assertIn("Far target, button", STUBS["ui"].messages[-1])

	def test_wide_scope_follows_focus_to_another_window(self):
		other_target = FakeObject("Other window target", "button", (1700, 490, 1800, 530))
		other_root = FakeObject("Other window", "window", (0, 0, 2400, 1000))
		other_root.add_children([other_target])
		focused = FakeObject("Focused text", "text", (100, 100, 300, 140))
		focus_root = FakeObject("Focus window", "window", (0, 0, 2400, 1000))
		focus_root.add_children([focused])
		far_in_focus_window = FakeObject(
			"Focus window target", "button", (1700, 490, 1800, 530)
		)
		focus_root.add_children([focused, far_in_focus_window])
		STUBS["api"].getFocusObject = lambda: focused
		STUBS["api"].getForegroundObject = lambda: other_root
		STUBS["api"].getMouseObject = lambda: None

		self.plugin._reportWideInteractive()
		self.run_scheduled()

		self.assertIn("Focus window target, button", STUBS["ui"].messages[-1])
		self.assertNotIn("Other window target", " ".join(STUBS["ui"].messages))

	def test_abnt_c2_raw_key_with_nvda_modifier_starts_wide_search(self):
		target = FakeObject("Far target", "button", (1700, 490, 1800, 530))
		self.build_window([target])
		original = mouse_atlas.GlobalPlugin._isNVDAModifierDown
		mouse_atlas.GlobalPlugin._isNVDAModifierDown = staticmethod(lambda: True)
		try:
			result = self.plugin._handleRawKey(0xC2, 0x7E, False, True, False)
		finally:
			mouse_atlas.GlobalPlugin._isNVDAModifierDown = original

		self.assertFalse(result)
		self.run_scheduled()
		self.assertIn("Far target, button", STUBS["ui"].messages[-1])

	def test_abnt_c2_without_modifier_passes_through(self):
		original = mouse_atlas.GlobalPlugin._isNVDAModifierDown
		mouse_atlas.GlobalPlugin._isNVDAModifierDown = staticmethod(lambda: False)
		try:
			result = self.plugin._handleRawKey(0xC2, 0x7E, False, True, False)
		finally:
			mouse_atlas.GlobalPlugin._isNVDAModifierDown = original

		self.assertTrue(result)
		self.assertEqual(STUBS["core"].scheduled, [])


class NearestSearchTests(unittest.TestCase):
	def setUp(self):
		STUBS["core"].scheduled.clear()
		STUBS["ui"].messages.clear()
		STUBS["api"].getFocusObject = lambda: None
		STUBS["api"].getForegroundObject = lambda: None
		STUBS["api"].getMouseObject = lambda: None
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
			"Searching within 600 pixels of the pointer.",
		)
		self.assertIn("Search, editabletext", STUBS["ui"].messages[-1])
		self.assertIn("59 pixels to the right", STUBS["ui"].messages[-1])
		self.assertNotIn("Far away", " ".join(STUBS["ui"].messages))

	def test_reports_when_nothing_is_within_radius(self):
		far = FakeObject("Far away", "button", (1700, 500, 1800, 540))
		self.build_tree([far])

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertEqual(
			STUBS["ui"].messages[-1],
			"No interactive control within 600 pixels of the pointer.",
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

	def build_focus_tree(self, extra_controls):
		root = FakeObject("Window", "window", (0, 0, 2000, 1000))
		focus = FakeObject("Focused button", "button", (100, 100, 220, 140))
		root.add_children([focus, *extra_controls])
		STUBS["api"].getMouseObject = lambda: None
		STUBS["api"].getForegroundObject = lambda: root
		STUBS["api"].getFocusObject = lambda: focus
		return root, focus

	def test_search_anchors_on_focus_not_pointer(self):
		target = FakeObject("Focus neighbour", "button", (400, 100, 520, 140))
		self.build_focus_tree([target])

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertEqual(
			STUBS["ui"].messages[0], "Searching within 600 pixels of the focus."
		)
		self.assertIn("Around the focus: Focus neighbour, button", STUBS["ui"].messages[-1])
		self.assertIn("180 pixels to the right", STUBS["ui"].messages[-1])

	def test_list_item_distance_is_center_to_center(self):
		axe = FakeObject("AXE DESCENT", "listitem", (300, 415, 375, 495))
		root, focus = self.build_focus_tree([axe])
		# Move the focus onto the neighbouring icon, like the desktop grid:
		# cells touch (edge distance ~0) but centers are 75 px apart.
		focus.location = types.SimpleNamespace(
			left=375, top=415, right=450, bottom=495, width=75, height=80
		)

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertIn("AXE DESCENT, listitem", STUBS["ui"].messages[-1])
		self.assertIn("75 pixels to the left", STUBS["ui"].messages[-1])

	def test_spoken_map_lists_up_to_five_nearest_in_order(self):
		controls = [
			FakeObject(f"Neighbour {index}", "button", (315 + index * 80, 100, 380 + index * 80, 140))
			for index in range(7)
		]
		self.build_focus_tree(controls)

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		message = STUBS["ui"].messages[-1]
		self.assertTrue(message.startswith("Around the focus: Neighbour 0, button"))
		self.assertIn("Neighbour 4", message)
		self.assertNotIn("Neighbour 5", message)
		self.assertNotIn("Neighbour 6", message)
		self.assertLess(message.index("Neighbour 0"), message.index("Neighbour 1"))
		self.assertLess(message.index("Neighbour 1"), message.index("Neighbour 2"))

	def test_focus_itself_is_not_reported(self):
		self.build_focus_tree([])

		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		self.assertEqual(
			STUBS["ui"].messages[-1],
			"No interactive control within 600 pixels of the focus.",
		)

	def test_numpad5_reports_object_under_pointer(self):
		under = FakeObject("Save", "button", (480, 480, 560, 520))
		STUBS["api"].getMouseObject = lambda: under
		self.plugin.script_reportMousePosition(None)
		self.assertEqual(
			STUBS["ui"].messages[-1], "Pointer: X 500, Y 500; over Save, button."
		)

		STUBS["api"].getMouseObject = lambda: None
		self.plugin.script_reportMousePosition(None)
		self.assertEqual(
			STUBS["ui"].messages[-1],
			"Pointer: X 500, Y 500; not over any identified object.",
		)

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


class SessionTests(WideSearchTests):
	def press_wide(self):
		self.plugin._lastWideTriggerAt = None
		self.plugin._reportWideInteractive()

	def build_session_tree(self):
		near = FakeObject("Near control", "button", (400, 100, 520, 140))
		far_button = FakeObject("Far control", "button", (1600, 200, 1750, 240))
		container = FakeObject("Far panel", "window", (1500, 100, 1900, 500))
		container.add_children([far_button])
		root = self.build_window([near, container])
		return near, far_button

	def test_wide_continues_from_short_search_frontier(self):
		near, far_button = self.build_session_tree()

		self.plugin._reportNearestInteractive()
		self.run_scheduled()
		self.assertIsNotNone(self.plugin._searchSession)
		self.assertFalse(self.plugin._searchSession["expanded"])
		found = [entry[2].name for entry in self.plugin._searchSession["results"]]
		self.assertEqual(found, ["Near control"])

		self.press_wide()
		self.assertIn(
			"Continuing the search in the whole current window...",
			STUBS["ui"].messages,
		)
		self.run_scheduled()

		self.assertTrue(self.plugin._searchSession["expanded"])
		found = [entry[2].name for entry in self.plugin._searchSession["results"]]
		self.assertEqual(found, ["Near control", "Far control"])

	def test_expanded_session_reannounces_without_searching(self):
		self.build_session_tree()
		self.plugin._reportNearestInteractive()
		self.run_scheduled()
		self.press_wide()
		self.run_scheduled()
		self.assertTrue(self.plugin._searchSession["expanded"])
		STUBS["ui"].messages.clear()

		self.press_wide()
		self.assertIsNone(self.plugin._nearbySearch)
		self.assertTrue(
			STUBS["ui"].messages[-1].startswith("In this window, around the focus:")
		)


	def test_session_dies_when_focus_changes(self):
		self.build_session_tree()
		self.plugin._reportNearestInteractive()
		self.run_scheduled()

		other_root = FakeObject("Other window", "window", (0, 0, 800, 600))
		other_focus = FakeObject("Other focus", "text", (10, 10, 110, 50))
		other_root.add_children([other_focus])
		STUBS["api"].getFocusObject = lambda: other_focus
		STUBS["api"].getForegroundObject = lambda: other_root
		STUBS["ui"].messages.clear()

		self.press_wide()
		self.assertIn("Searching the whole current window...", STUBS["ui"].messages)
		self.assertNotIn(
			"Continuing the search in the whole current window...",
			STUBS["ui"].messages,
		)
