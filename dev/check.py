#!/usr/bin/env python3
"""Loads the mod next to Space Exploration in the harness and checks the result.

It is the nearest thing to starting the game that runs without the game. It
loads Space Exploration and its dependencies with and without this mod, then
checks everything the mod added or changed:

  names     every item, fluid, recipe, category, technology, entity and ammo
            category the mod's prototypes point at exists
  upgrades  an upgrade target has the same size, collision mask and
            fast-replace group as what it replaces, which the game insists on
  recipes   every recipe is unlocked by a technology and can be made somewhere
  pipes     every pipe and heat connection faces north, east, south or west and
            sits on the edge of the entity that it faces
  engine    the prototypes the game itself needs with space travel on exist
  files     every file the mod's prototypes name is in the mod
  sprites   every image is at least as large as the sprite sheet read from it
  leftovers no prototype still names something only Space Age has

Usage: python3 dev/check.py CACHE MODS [name=version ...]
  CACHE         harness cache directory (see harness.py)
  MODS          directory with one unpacked folder per mod: Space Exploration
                and everything it needs, named by mod name
  name=version  mods to stand in for with an empty mod, for the graphics-only
                mods that hold no Lua (space-exploration-graphics=0.7.7 ...).
                With none given, the "stubs" in dev/test-mods.json are used.
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness  # noqa: E402

MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD_NAME = json.load(open(os.path.join(MOD, "info.json")))["name"]
OURS = "__%s__/" % MOD_NAME

ITEM_TYPES = ("item", "ammo", "capsule", "gun", "item-with-entity-data", "item-with-label",
              "item-with-inventory", "blueprint-book", "item-with-tags", "selection-tool",
              "blueprint", "copy-paste-tool", "deconstruction-item", "spidertron-remote",
              "upgrade-item", "module", "rail-planner", "space-platform-starter-pack", "tool",
              "armor", "repair-tool")
CRAFTERS = ("assembling-machine", "furnace", "rocket-silo", "character")


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def walk(value, visit, key=None):
    visit(value, key)
    if isinstance(value, dict):
        for k, v in value.items():
            walk(v, visit, k)
    elif isinstance(value, list):
        for v in value:
            walk(v, visit, key)


def as_list(value):
    """Lua arrays arrive as lists, or as dicts keyed "#1", "#2" when they are mixed."""
    if value is None:
        return []
    if isinstance(value, dict):
        return [v for k, v in sorted(value.items()) if k.startswith("#")] or [value]
    return value if isinstance(value, list) else [value]


def box(value):
    return json.dumps(value, sort_keys=True)


class Check:
    def __init__(self, raw, before):
        self.raw, self.before, self.problems = raw, before, []
        self.items = {name for kind in ITEM_TYPES for name in raw.get(kind, {})}
        self.entities = {}
        for kind, protos in raw.items():
            for name, proto in protos.items():
                if isinstance(proto, dict) and "collision_box" in proto or kind in ("corpse", "explosion"):
                    self.entities.setdefault(name, kind)
        # What the mod added or changed.
        self.ours = []
        for kind, protos in raw.items():
            for name, proto in protos.items():
                if before.get(kind, {}).get(name) != proto:
                    self.ours.append((kind, name, proto, name not in before.get(kind, {})))

    def problem(self, text):
        self.problems.append(text)

    def need(self, kind, name, where):
        kinds = kind if isinstance(kind, tuple) else (kind,)
        if not any(name in self.raw.get(k, {}) for k in kinds):
            self.problem("%s: no %s named %r" % (where, kinds[0], name))

    def product(self, entry, where):
        if not isinstance(entry, dict):
            return self.problem("%s: old-style ingredient %r" % (where, entry))
        if entry.get("type") == "fluid":
            self.need("fluid", entry.get("name"), where)
        elif entry.get("name") not in self.items:
            self.problem("%s: no item named %r" % (where, entry.get("name")))

    def names(self):
        raw = self.raw
        for kind, name, proto, new in self.ours:
            where = "%s %s" % (kind, name)
            if kind == "recipe":
                for entry in as_list(proto.get("ingredients")) + as_list(proto.get("results")):
                    self.product(entry, where)
                for category in as_list(proto.get("categories")):
                    self.need("recipe-category", category, where)
                for key in ("subgroup",):
                    if proto.get(key):
                        self.need("item-subgroup", proto[key], where)
            elif kind == "technology":
                for name2 in as_list(proto.get("prerequisites")):
                    self.need("technology", name2, where)
                for pack in as_list((proto.get("unit") or {}).get("ingredients")):
                    self.need(("item", "tool"), as_list(pack)[0], where)
                for effect in as_list(proto.get("effects")):
                    if effect.get("recipe"):
                        self.need("recipe", effect["recipe"], where)
                    if effect.get("ammo_category"):
                        self.need("ammo-category", effect["ammo_category"], where)
            elif kind in ITEM_TYPES:
                if proto.get("subgroup"):
                    self.need("item-subgroup", proto["subgroup"], where)
                for key in ("place_result", "plant_result"):
                    if proto.get(key) and proto[key] not in self.entities:
                        self.problem("%s: %s %r is not an entity" % (where, key, proto[key]))
                for category in as_list(proto.get("fuel_categories")):
                    self.need("fuel-category", category, where)
            if not new and kind not in ITEM_TYPES:
                continue
            # Entity fields, wherever they sit.
            minable = proto.get("minable") or {}
            if minable.get("result") and minable["result"] not in self.items:
                self.problem("%s: mined into %r, which is not an item" % (where, minable["result"]))
            for entry in as_list(minable.get("results")):
                self.product(entry, where)
            for category in as_list(proto.get("crafting_categories")):
                self.need("recipe-category", category, where)
            for category in as_list(proto.get("resource_categories")):
                self.need("resource-category", category, where)
            for key in ("corpse", "dying_explosion", "next_upgrade", "related_underground_belt"):
                for target in as_list(proto.get(key)):
                    if isinstance(target, str) and target not in self.entities:
                        self.problem("%s: %s %r is not an entity" % (where, key, target))
            for key in ("input_fluid_box", "output_fluid_box", "fluid_box"):
                fluid = (proto.get(key) or {}).get("filter")
                if fluid:
                    self.need("fluid", fluid, where + " " + key)
            for source in (proto.get("energy_source"), proto.get("burner")):
                for category in as_list((source or {}).get("fuel_categories")):
                    self.need("fuel-category", category, where)
            attack = proto.get("attack_parameters") or {}
            if attack.get("ammo_category"):
                self.need("ammo-category", attack["ammo_category"], where)
            if kind == "plant":
                for tile in as_list((proto.get("autoplace") or {}).get("tile_restriction")):
                    self.need("tile", tile, where)

            def layers(value, key):
                if key in ("collision_mask", "underground_collision_mask") and isinstance(value, dict):
                    for layer in (value.get("layers") or {}):
                        self.need("collision-layer", layer, where)
            walk(proto, layers)

    def upgrades(self):
        for kind, name, proto, new in self.ours:
            target_name = proto.get("next_upgrade") if isinstance(proto, dict) else None
            # Only the upgrades this mod set up: other mods' are not ours to judge.
            if not target_name or self.before.get(kind, {}).get(name, {}).get("next_upgrade") == target_name:
                continue
            target = self.raw.get(kind, {}).get(target_name)
            where = "%s %s -> %s" % (kind, name, target_name)
            if not target:
                self.problem(where + ": the upgrade is a different kind of entity")
                continue
            for key in ("collision_box", "collision_mask", "fast_replaceable_group"):
                if box(proto.get(key)) != box(target.get(key)):
                    self.problem("%s: %s differs (%s and %s)" % (where, key, box(proto.get(key)), box(target.get(key))))
            if not any(i.get("place_result") == target_name for k in ITEM_TYPES for i in self.raw.get(k, {}).values()):
                self.problem(where + ": no item places the upgrade")

    def recipes(self):
        raw = self.raw
        unlocked = {e.get("recipe") for t in raw["technology"].values() for e in as_list(t.get("effects"))}
        made_in = {c for k in CRAFTERS for p in raw.get(k, {}).values() for c in as_list(p.get("crafting_categories"))}
        used = {c for r in raw["recipe"].values() for c in (as_list(r.get("categories")) or ["crafting"])}
        for kind, name, proto, new in self.ours:
            if kind == "recipe" and new:
                if proto.get("enabled") is False and name not in unlocked:
                    self.problem("recipe %s: no technology unlocks it" % name)
                if not any(c in made_in for c in (as_list(proto.get("categories")) or ["crafting"])):
                    self.problem("recipe %s: no machine has any of its categories" % name)
            if new and kind in CRAFTERS:
                for category in as_list(proto.get("crafting_categories")):
                    # "no-category" is Space Exploration's own placeholder for a machine with nothing to make.
                    if category not in used and category != "no-category":
                        self.problem("%s %s: category %s has no recipes" % (kind, name, category))
            if new and proto.get("minable") and kind not in ("corpse", "plant", "tree"):
                result = proto["minable"].get("result")
                if result and not any(r.get("name") == result for rc in raw["recipe"].values()
                                      for r in as_list(rc.get("results"))):
                    self.problem("%s %s: no recipe makes %s" % (kind, name, result))
            if new and kind == "technology" and not proto.get("effects"):
                self.problem("technology %s: has no effects" % name)

    def files(self):
        seen = {}

        def visit(value, key):
            if isinstance(value, str) and value.startswith(OURS):
                seen.setdefault(value[len(OURS):], None)
            if isinstance(value, dict):
                names = [value.get("filename")] + as_list(value.get("filenames"))
                for index, filename in enumerate(names):
                    if isinstance(filename, str) and filename.startswith(OURS) and filename.endswith(".png"):
                        seen[filename[len(OURS):]] = (value, index - 1)
        for kind, name, proto, new in self.ours:
            walk(proto, visit)

        for rel, found in sorted(seen.items()):
            path = os.path.join(MOD, rel)
            if not os.path.isfile(path):
                self.problem("file missing: " + rel)
                continue
            if not found or not rel.endswith(".png"):
                continue
            sprite, file_index = found
            size = png_size(path)
            if not size:
                self.problem("not a PNG: " + rel)
                continue
            width = sprite.get("width") or sprite.get("size")
            height = sprite.get("height") or sprite.get("size")
            if isinstance(width, list):
                width, height = width[0], width[1]
            if not width or not height:
                continue
            # A sheet is a grid: line_length frames a row (one direction's frames
            # when it is not given), and as many rows as that takes.
            frames = sprite.get("frame_count", 1) * sprite.get("direction_count", 1)
            columns = sprite.get("line_length") or sprite.get("frame_count", 1)
            columns = min(columns, frames)      # a single frame cut out of a sheet reads one cell
            rows = -(-frames // columns)
            if sprite.get("filenames"):
                # Split over several files, each holding lines_per_file rows but the last.
                per_file = sprite.get("lines_per_file", 1)
                rows = max(0, min(per_file, rows - per_file * file_index))
            # Stripes and variations are laid out in other ways; those are only
            # checked for a single frame.
            if sprite.get("stripes") or sprite.get("variation_count") or sprite.get("repeat_count"):
                columns = rows = 1
            need = (sprite.get("x", 0) + width * columns, sprite.get("y", 0) + height * rows)
            if need[0] > size[0] or need[1] > size[1]:
                self.problem("sprite %s: needs %dx%d, the image is %dx%d" % (rel, need[0], need[1], size[0], size[1]))
        return len(seen)

    def engine(self):
        """Prototypes the game itself looks up by name when a feature flag is on."""
        info = json.load(open(os.path.join(MOD, "info.json")))
        if info.get("space_travel_required") and "empty-space" not in self.raw.get("tile", {}):
            self.problem("no tile named 'empty-space', which the game needs with space travel on")

    def connections(self):
        """A pipe or heat connection faces north, east, south or west, and sits on
        the edge of the entity's tiles that it faces."""
        out = {0: (0, -1), 4: (1, 0), 8: (0, 1), 12: (-1, 0)}
        for kind, name, proto, new in self.ours:
            corners = proto.get("collision_box")
            if not isinstance(corners, list) or len(corners) < 2:
                continue
            (left, top), (right, bottom) = [[c.get("x", c.get("#1")), c.get("y", c.get("#2"))] if isinstance(c, dict)
                                            else c[:2] for c in corners[:2]]
            # The tiles an entity covers: its collision box grown to whole tiles about its centre.
            half = [max(1, round(right - left + 0.3)) / 2, max(1, round(bottom - top + 0.3)) / 2]

            def visit(value, key):
                if not (isinstance(value, dict) and "position" in value and "direction" in value):
                    return
                where = "%s %s: connection at %s" % (kind, name, value["position"])
                if value["direction"] not in out:
                    return self.problem("%s faces %r, not north, east, south or west" % (where, value["direction"]))
                if value.get("connection_type") in ("underground", "linked") or key == "location":
                    return      # "location" is a reactor's neighbour link, which sits outside the entity
                x, y = value["position"][:2]
                dx, dy = out[value["direction"]]
                on_edge = abs(x * dx + y * dy + 0.5 - (half[0] if dx else half[1])) < 0.01
                inside = abs(x) < half[0] and abs(y) < half[1]
                if not (on_edge and inside):
                    self.problem("%s is not on the edge it faces (the entity covers %gx%g tiles)"
                                 % (where, half[0] * 2, half[1] * 2))
            walk(proto, visit)

    def leftovers(self, space_age_only):
        """Strings in our new prototypes that name something only Space Age defines."""
        for kind, name, proto, new in self.ours:
            if not new:
                continue
            found = set()

            def visit(value, key):
                if isinstance(value, str) and value in space_age_only and key not in ("name", "type"):
                    if not any(value in self.raw.get(k, {}) for k in space_age_only[value]):
                        found.add("%s (%s)" % (value, ", ".join(sorted(space_age_only[value]))))
            walk(proto, visit)
            for text in sorted(found):
                self.problem("%s %s: still names Space Age's %s" % (kind, name, text))


# Words that are both a Space Age prototype name and an ordinary value somewhere
# in a prototype ("quality" is an effect name, for instance).
NOT_NAMES = {"quality", "agriculture"}


def main():
    cache, mods_dir = sys.argv[1], sys.argv[2]
    stubs = dict(arg.split("=", 1) for arg in sys.argv[3:])
    if not stubs:
        stubs = json.load(open(os.path.join(MOD, "dev", "test-mods.json")))["stubs"]
    mods = {name: os.path.join(mods_dir, name) for name in sorted(os.listdir(mods_dir))}
    mods.pop(MOD_NAME, None)

    before = Harness(cache, dict(mods), stubs=stubs).run()
    mods[MOD_NAME] = MOD
    harness = Harness(cache, mods, stubs=stubs)
    raw = harness.run()

    base = Harness(cache, {}).run()
    space_age = Harness(cache, {}, wube=("elevated-rails", "recycler", "quality", "space-age")).run()
    space_age_only = {}
    for kind, protos in space_age.items():
        for name in protos:
            if name not in base.get(kind, {}) and name not in NOT_NAMES:
                space_age_only.setdefault(name, set()).add(kind)

    check = Check(raw, before)
    check.names()
    check.upgrades()
    check.recipes()
    check.connections()
    check.engine()
    files = check.files()
    check.leftovers(space_age_only)

    added = sum(1 for _, _, _, new in check.ours if new)
    print("load order: " + ", ".join(harness.order))
    print("%d prototypes added, %d changed, %d files checked" % (added, len(check.ours) - added, files))
    for text in check.problems:
        print("PROBLEM " + text)
    print("%d problems" % len(check.problems))
    return 1 if check.problems else 0


if __name__ == "__main__":
    sys.exit(main())
