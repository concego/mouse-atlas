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
NEARBY_SEARCH_RADIUS = 600
NEARBY_SEARCH_SLICE_SECONDS = 0.01
# Real breathing room between search slices: back-to-back slices on a
# huge accessibility tree starved NVDA's core queue and froze it during
# the 0.2.12 wide search, so slices now leave most of the time to NVDA.
SEARCH_SLICE_DELAY_MS = 50
NEARBY_SEARCH_MAX_SECONDS = 3.0
NEARBY_SEARCH_MAX_OBJECTS = 4000
NEARBY_SEARCH_MAX_DEPTH = 64
WIDE_SEARCH_MAX_SECONDS = 10.0
WIDE_SEARCH_MAX_OBJECTS = 15000
# Each search reports a spoken map of the closest controls, not just the
# single nearest one. Five is the cap Anderson chose: enough to picture
# the surroundings, short enough to listen to.
SEARCH_RESULTS_LIMIT = 5
# Brazilian ABNT2 keyboards have an extra numpad period key (above the
# numpad Enter) that Windows reports as VK_ABNT_C2. NVDA's vkCodes table
# has no name for it, so it cannot be bound reliably by gesture name
# alone; the raw key hook below handles it directly.
VK_ABNT_C2 = 0xC2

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
		self._lastWideSearchStartedAt = None
		self._lastWideTriggerAt = None
		self._searchSession = None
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

	@staticmethod
	def _isNVDAModifierDown():
		# The raw key hook cannot ask the gesture system which modifier is
		# in use, so check the physical keys NVDA accepts as its modifier:
		# Insert (extended or numpad) and Caps Lock.
		try:
			getAsyncKeyState = ctypes.windll.user32.GetAsyncKeyState
		except Exception:
			return False
		for vkCode in (winUser.VK_INSERT, winUser.VK_CAPITAL):
			try:
				if getAsyncKeyState(vkCode) & 0x8000:
					return True
			except Exception:
				continue
		return False

	def _handleRawKey(self, vkCode, scanCode, extended, pressed, injected):
		if injected:
			return True
		if vkCode == VK_ABNT_C2 and pressed and self._isNVDAModifierDown():
			# Trigger the wide search here and block the key, so the period
			# is not typed into the application. Scheduling on NVDA's queue
			# keeps the raw hook itself short.
			core.callLater(0, self._reportWideInteractive)
			return False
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

	@classmethod
	def _directionForRect(cls, anchorRect, rect):
		# Claim a direction on an axis only when the rectangles are
		# actually separated on that axis; when they overlap on both axes,
		# fall back to comparing centers.
		vertical = ""
		if rect[3] <= anchorRect[1]:
			vertical = _("above")
		elif rect[1] >= anchorRect[3]:
			vertical = _("below")
		horizontal = ""
		if rect[2] <= anchorRect[0]:
			horizontal = _("to the left")
		elif rect[0] >= anchorRect[2]:
			horizontal = _("to the right")
		if not vertical and not horizontal:
			_unused, dx, dy = cls._rectMetrics(anchorRect, rect)
			return cls._direction(dx, dy)
		return _(" and ").join(
			part for part in (vertical, horizontal) if part
		)

	@staticmethod
	def _safeObjectAttribute(obj, name):
		try:
			return getattr(obj, name, None)
		except Exception:
			return None

	@staticmethod
	def _rectMetrics(anchorRect, rect):
		# Distance is edge to edge between the two rectangles (0 when they
		# touch or overlap). Direction compares the rectangle centers, so
		# a wide container cannot claim to be "to the left" just because
		# its rectangle stretches that way.
		dx = max(anchorRect[0] - rect[2], rect[0] - anchorRect[2], 0)
		dy = max(anchorRect[1] - rect[3], rect[1] - anchorRect[3], 0)
		distance = math.hypot(dx, dy)
		directionX = (rect[0] + rect[2]) / 2 - (anchorRect[0] + anchorRect[2]) / 2
		directionY = (rect[1] + rect[3]) / 2 - (anchorRect[1] + anchorRect[3]) / 2
		return distance, directionX, directionY

	@staticmethod
	def _rectContainsPoint(rect, x, y):
		return rect[0] <= x < rect[2] and rect[1] <= y < rect[3]

	def _cancelNearbySearch(self, announce=False):
		if self._nearbySearch is None:
			return False
		mode = self._nearbySearch.get("mode", "nearby")
		self._nearbySearch = None
		self._nearbySearchGeneration += 1
		if announce:
			if mode == "wide":
				ui.message(_("Wide search cancelled."))
			else:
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
			priority = self._rectMetrics(search["anchorRect"], rect)[0]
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
		radius = search.get("radius")
		if rect is None or radius is None or self._rectMetrics(
			search["anchorRect"], rect
		)[0] <= radius:
			self._queueNearbyObject(search, obj, depth)
		else:
			# Beyond the radius this node is not queued, but its subtree
			# belongs to the frontier a later wide search resumes from.
			# The sibling chain itself always advances below.
			search["frontier"].append(("object", obj, depth))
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
		radius = search.get("radius")
		if rect:
			distance, dx, dy = self._rectMetrics(search["anchorRect"], rect)
			if self._safeObjectAttribute(obj, "role") == getattr(
				controlTypes.Role, "LISTITEM", None
			):
				# Grid/list items (desktop icons, list entries) tile against
				# their neighbours, so edge-to-edge distance is ~0 between
				# adjacent cells and says nothing about how far the pointer
				# must travel. For these, distance is center to center.
				distance = math.hypot(dx, dy)
			if radius is not None and distance > radius and not expandAlways:
				# Remember where the radius cut the walk: a later wide
				# search resumes from this frontier instead of starting
				# over.
				search["frontier"].append(("object", obj, depth))
				return
			# The searches map what is around the anchor, so the anchor
			# itself and any container that contains the anchor's center
			# (its parents, overlays) are never candidates. They are still
			# traversed below.
			isAnchor = (
				search.get("anchorIdentity") is not None
				and self._objectIdentity(obj) == search["anchorIdentity"]
			)
			containsAnchor = self._rectContainsPoint(
				rect, search["anchorCenterX"], search["anchorCenterY"]
			)
			if (
				not isAnchor
				and not containsAnchor
				and (radius is None or distance <= radius)
				and self._isInteractive(obj)
			):
				area = (rect[2] - rect[0]) * (rect[3] - rect[1])
				results = search["results"]
				entry = (
					distance,
					area,
					obj,
					self._directionForRect(search["anchorRect"], rect),
				)
				if len(results) < SEARCH_RESULTS_LIMIT or (
					distance,
					area,
				) < (results[-1][0], results[-1][1]):
					results.append(entry)
					results.sort(key=lambda item: (item[0], item[1]))
					del results[SEARCH_RESULTS_LIMIT:]
		# Structured descent only: expand children of roots/ancestors and of
		# containers that intersect the search radius (or have no usable
		# rectangle). Do not wander through parent/next/previous links from
		# every node; that graph walk burned the budget on irrelevant areas.
		if depth >= NEARBY_SEARCH_MAX_DEPTH:
			return
		if (
			not expandAlways
			and rect is not None
			and radius is not None
			and distance > radius
		):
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

	def _resultEntryText(self, distance, obj, direction):
		name = " ".join(
			(self._safeObjectAttribute(obj, "name") or "").split()
		) or _("unnamed")
		roleValue = self._safeObjectAttribute(obj, "role")
		role = getattr(roleValue, "displayString", str(roleValue))
		if distance == 0 and direction == _("here"):
			return _("%(name)s, %(role)s, here") % {"name": name, "role": role}
		if distance == 0:
			return _("%(name)s, %(role)s, right next to it, %(direction)s") % {
				"name": name,
				"role": role,
				"direction": direction,
			}
		return _("%(name)s, %(role)s, about %(distance)d pixels %(direction)s") % {
			"name": name,
			"role": role,
			"distance": round(distance),
			"direction": direction,
		}

	def _finishNearbySearch(self, search, partial=False):
		if self._nearbySearch is not search:
			return
		self._nearbySearch = None
		self._nearbySearchGeneration += 1
		results = search["results"]
		focusAnchor = search.get("anchorKind") == "focus"
		if not results:
			if search.get("mode") == "wide":
				if partial:
					ui.message(
						_(
							"No interactive control was found in the current window before the search limit; the result may be incomplete."
						)
					)
				else:
					ui.message(_("No interactive control in the current window."))
			elif focusAnchor:
				if partial:
					ui.message(
						_(
							"No interactive control was found within %(radius)d pixels of the focus before the search limit; the result may be incomplete."
						)
						% {"radius": NEARBY_SEARCH_RADIUS}
					)
				else:
					ui.message(
						_("No interactive control within %(radius)d pixels of the focus.")
						% {"radius": NEARBY_SEARCH_RADIUS}
					)
			elif partial:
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
		session = search.get("session")
		if session is not None:
			session["expanded"] = not partial
			session["lastLegStartedAt"] = search["startedAt"]
		elif search.get("anchorIdentity") is not None:
			self._searchSession = {
				"anchorIdentity": search["anchorIdentity"],
				"anchorRect": search["anchorRect"],
				"anchorCenterX": search["anchorCenterX"],
				"anchorCenterY": search["anchorCenterY"],
				"anchorKind": search["anchorKind"],
				"seen": search["seen"],
				"queue": search["queue"],
				"counter": search["counter"],
				"results": search["results"],
				"frontier": search["frontier"],
				"expanded": search.get("mode") == "wide" and not partial,
				"lastLegStartedAt": search["startedAt"],
			}
		entries = [
			self._resultEntryText(distance, obj, direction)
			for distance, area, obj, direction in results[:SEARCH_RESULTS_LIMIT]
		]
		listing = "; ".join(entries)
		if search.get("mode") == "wide":
			if focusAnchor:
				message = _("In this window, around the focus: %s") % listing
			else:
				message = _("In this window, around the pointer: %s") % listing
		elif focusAnchor:
			message = _("Around the focus: %s") % listing
		else:
			message = _("Around the pointer: %s") % listing
		if partial:
			message += " " + _(
				"The search stopped at its limit; the list may be incomplete."
			)
		ui.message(message)

	def _runNearbySearchSlice(self, generation):
		search = self._nearbySearch
		if search is None or generation != self._nearbySearchGeneration:
			return
		if (
			search["visitedCount"] >= search["maxObjects"]
			or time.monotonic() - search["startedAt"] >= search["maxSeconds"]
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
			if search["visitedCount"] >= search["maxObjects"]:
				self._finishNearbySearch(search, partial=bool(search["queue"]))
				return
			if time.monotonic() >= deadline:
				break
		if not search["queue"]:
			self._finishNearbySearch(search)
			return
		if time.monotonic() - search["startedAt"] >= search["maxSeconds"]:
			self._finishNearbySearch(search, partial=True)
			return
		core.callLater(SEARCH_SLICE_DELAY_MS, self._runNearbySearchSlice, generation)

	def _searchAnchor(self):
		# Searches are anchored on the keyboard focus: they map what is
		# around the control the user is working with. When the focus has
		# no usable location, fall back to the pointer position and say so
		# in the start announcement.
		x, y = winUser.getCursorPos()
		focusObj = None
		getter = getattr(api, "getFocusObject", None)
		if getter is not None:
			try:
				focusObj = getter()
			except Exception:
				focusObj = None
		focusRect = self._rectForObject(focusObj) if focusObj is not None else None
		if focusRect is not None:
			return {
				"anchorKind": "focus",
				"anchorRect": focusRect,
				"anchorCenterX": (focusRect[0] + focusRect[2]) / 2,
				"anchorCenterY": (focusRect[1] + focusRect[3]) / 2,
				"anchorIdentity": self._objectIdentity(focusObj),
				"focusObj": focusObj,
			}
		return {
			"anchorKind": "pointer",
			"anchorRect": (x, y, x + 1, y + 1),
			"anchorCenterX": x,
			"anchorCenterY": y,
			"anchorIdentity": None,
			"focusObj": focusObj,
		}

	def _reportNearestInteractive(self):
		if self._cancelNearbySearch(announce=True):
			return
		# The short search always opens a new exploration session.
		self._searchSession = None
		anchor = self._searchAnchor()
		search = {
			"mode": "nearby",
			"radius": NEARBY_SEARCH_RADIUS,
			"maxObjects": NEARBY_SEARCH_MAX_OBJECTS,
			"maxSeconds": NEARBY_SEARCH_MAX_SECONDS,
			**anchor,
			"queue": [],
			"seen": {},
			"counter": 0,
			"visitedCount": 0,
			"results": [],
			"frontier": [],
			"session": None,
			"startedAt": time.monotonic(),
		}
		seeds = []
		for getterName in ("getFocusObject", "getForegroundObject", "getMouseObject"):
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
		if anchor["anchorKind"] == "focus":
			ui.message(
				_("Searching within %(radius)d pixels of the focus.")
				% {"radius": NEARBY_SEARCH_RADIUS}
			)
		else:
			ui.message(
				_("Searching within %(radius)d pixels of the pointer.")
				% {"radius": NEARBY_SEARCH_RADIUS}
			)
		core.callLater(0, self._runNearbySearchSlice, generation)

	def _sessionForAnchor(self, anchor):
		session = self._searchSession
		if (
			session is not None
			and anchor.get("anchorIdentity") is not None
			and session.get("anchorIdentity") == anchor["anchorIdentity"]
		):
			return session
		return None

	def _announceStoredMap(self, session):
		results = session["results"]
		if not results:
			ui.message(_("No interactive control in the current window."))
			return
		entries = [
			self._resultEntryText(distance, obj, direction)
			for distance, area, obj, direction in results[:SEARCH_RESULTS_LIMIT]
		]
		listing = "; ".join(entries)
		if session.get("expanded"):
			if session.get("anchorKind") == "focus":
				ui.message(_("In this window, around the focus: %s") % listing)
			else:
				ui.message(_("In this window, around the pointer: %s") % listing)
		elif session.get("anchorKind") == "focus":
			ui.message(_("Around the focus: %s") % listing)
		else:
			ui.message(_("Around the pointer: %s") % listing)

	def _reportWideInteractive(self):
		now = time.monotonic()
		# The ABNT C2 raw key path and the gesture fallback can both fire
		# for one physical press; ignore a duplicate that lands within a
		# few milliseconds instead of reading it as a second press.
		if (
			self._lastWideTriggerAt is not None
			and now - self._lastWideTriggerAt < 0.08
		):
			return
		self._lastWideTriggerAt = now
		current = self._nearbySearch
		if current is not None:
			self._cancelNearbySearch(announce=True)
			return
		anchor = self._searchAnchor()
		session = self._sessionForAnchor(anchor)
		# Scope follows the focus: the wide search covers the single window
		# that contains the current focus (falling back to the foreground
		# window, then to the object under the mouse). Trigger it again
		# from another window and it searches that window instead.
		root = None
		for getterName in ("getFocusObject", "getForegroundObject", "getMouseObject"):
			getter = getattr(api, getterName, None)
			if getter is None:
				continue
			try:
				obj = getter()
			except Exception:
				obj = None
			if obj is not None:
				root = self._rootForObject(obj)
				if root is not None:
					break
		if root is None:
			ui.message(_("Could not identify the current window to search."))
			return
		if session is not None and session["expanded"]:
			# This window was already fully explored for this focus; the
			# stored map is re-announced instead of searching again.
			self._announceStoredMap(session)
			return
		if session is not None:
			# Continue the session the short search opened: reuse its
			# visited set, results and pending queue, and resume from the
			# frontier where the 600-pixel radius cut the walk.
			search = {
				"mode": "wide",
				"radius": None,
				"maxObjects": WIDE_SEARCH_MAX_OBJECTS,
				"maxSeconds": WIDE_SEARCH_MAX_SECONDS,
				"anchorKind": session["anchorKind"],
				"anchorRect": session["anchorRect"],
				"anchorCenterX": session["anchorCenterX"],
				"anchorCenterY": session["anchorCenterY"],
				"anchorIdentity": session["anchorIdentity"],
				"focusObj": anchor.get("focusObj"),
				"queue": session["queue"],
				"seen": session["seen"],
				"counter": session["counter"],
				"visitedCount": 0,
				"results": session["results"],
				"frontier": session["frontier"],
				"session": session,
				"startedAt": now,
			}
			frontier = list(session["frontier"])
			del session["frontier"][:]
			for kind, frontierObj, frontierDepth in frontier:
				self._queueNearbyTask(search, kind, frontierObj, frontierDepth)
			self._queueNearbyObject(search, root, 0, expandAlways=True)
			ui.message(_("Continuing the search in the whole current window..."))
		else:
			search = {
				"mode": "wide",
				"radius": None,
				"maxObjects": WIDE_SEARCH_MAX_OBJECTS,
				"maxSeconds": WIDE_SEARCH_MAX_SECONDS,
				**anchor,
				"queue": [],
				"seen": {},
				"counter": 0,
				"visitedCount": 0,
				"results": [],
				"frontier": [],
				"session": None,
				"startedAt": now,
			}
			self._queueNearbyObject(search, root, 0, expandAlways=True)
			ui.message(_("Searching the whole current window..."))
		self._nearbySearch = search
		self._nearbySearchGeneration += 1
		self._lastWideSearchStartedAt = search["startedAt"]
		generation = self._nearbySearchGeneration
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
		"""Reports the pointer coordinates and what is under the pointer."""
		x, y = winUser.getCursorPos()
		obj = None
		try:
			obj = api.getMouseObject()
		except Exception:
			obj = None
		name = ""
		role = ""
		if obj is not None:
			name = " ".join((self._safeObjectAttribute(obj, "name") or "").split())
			roleValue = self._safeObjectAttribute(obj, "role")
			role = getattr(roleValue, "displayString", str(roleValue)) if roleValue else ""
		if obj is not None and (name or role):
			ui.message(
				_("Pointer: X %(x)d, Y %(y)d; over %(name)s, %(role)s.")
				% {
					"x": x,
					"y": y,
					"name": name or _("unnamed"),
					"role": role or _("unknown role"),
				}
			)
		else:
			ui.message(
				_("Pointer: X %(x)d, Y %(y)d; not over any identified object.")
				% {"x": x, "y": y}
			)

	@script(gesture="kb:NVDA+numLock+numpadPlus")
	def script_setWindowScope(self, gesture):
		"""Sets the current foreground window as the reference scope."""
		self._captureScope(announce=True)

	@script(gesture="kb:NVDA+numpadDecimal")
	def script_reportNearestInteractive(self, gesture):
		"""Reports the nearest accessible interactive object within 600 pixels."""
		self._reportNearestInteractive()

	@script(gesture="kb:NVDA+.")
	def script_reportWidestInteractive(self, gesture):
		"""Reports the nearest accessible interactive object in the current window.

		On ABNT2 keyboards the numpad period key reports as VK_ABNT_C2,
		which NVDA's gesture system names by its character, "."; the raw
		key hook handles the same physical key directly.
		"""
		self._reportWideInteractive()
