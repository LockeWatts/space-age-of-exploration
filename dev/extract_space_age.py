#!/usr/bin/env python3
"""Rebuilds prototypes/space-age/ and space-age/ from Space Age's own data.

Space Exploration forbids the Space Age mod, so this mod cannot read Space Age's
prototypes or files at load time. This script loads the base game with and
without Space Age in the harness, takes the prototypes listed in ROOTS together
with everything they point at (remnants, explosions, particles, beams, ...),
and writes them out as plain Lua tables. File paths are rewritten to this mod's
space-age/ folder and the art and sound files they name are copied there.

The output is Wube's data, unchanged apart from the paths and the keys in STRIP.
Every Space Exploration specific change lives in the hand-written files under
prototypes/, not here.

Usage: python3 dev/extract_space_age.py CACHE ART_INDEX [--force]
  CACHE      harness cache directory (see harness.py). Space Age's sprite size
             files (graphics/**.lua) must already be in it.
  ART_INDEX  JSON file: {"graphics/...png": ["label", "/absolute/source/file"], ...}
  --force    also write the groups that have files missing, without those files.
             Only for testing the Lua in the harness; never commit the result.
"""
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness  # noqa: E402

MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD_NAME = json.load(open(os.path.join(MOD, "info.json")))["name"]
OUT_LUA = os.path.join(MOD, "prototypes", "space-age")
OUT_ASSETS = os.path.join(MOD, "space-age")

# file name -> prototypes that start it. Order matters only for which file a
# shared prototype lands in.
ROOTS = {
    "foundry": [("assembling-machine", "foundry"), ("item", "foundry")],
    "electromagnetic-plant": [("assembling-machine", "electromagnetic-plant"), ("item", "electromagnetic-plant")],
    "cryogenic-plant": [("assembling-machine", "cryogenic-plant"), ("item", "cryogenic-plant")],
    "biochamber": [("assembling-machine", "biochamber"), ("item", "biochamber")],
    "big-mining-drill": [("mining-drill", "big-mining-drill"), ("item", "big-mining-drill")],
    "turbo-belts": [
        ("transport-belt", "turbo-transport-belt"), ("item", "turbo-transport-belt"),
        ("underground-belt", "turbo-underground-belt"), ("item", "turbo-underground-belt"),
        ("splitter", "turbo-splitter"), ("item", "turbo-splitter"),
    ],
    "tesla-turret": [("electric-turret", "tesla-turret"), ("item", "tesla-turret")],
    "railgun-turret": [("ammo-turret", "railgun-turret"), ("item", "railgun-turret")],
    "rocket-turret": [("ammo-turret", "rocket-turret"), ("item", "rocket-turret")],
    "fusion": [
        ("fusion-reactor", "fusion-reactor"), ("item", "fusion-reactor"),
        ("fusion-generator", "fusion-generator"), ("item", "fusion-generator"),
        ("item", "fusion-power-cell"), ("fuel-category", "fusion"),
    ],
    "agricultural-tower": [
        # The planted tree itself is built in prototypes/agricultural-tower.lua.
        ("agricultural-tower", "agricultural-tower"), ("item", "agricultural-tower"), ("item", "tree-seed"),
    ],
    "heating-tower": [("reactor", "heating-tower"), ("item", "heating-tower")],
    "stack-inserter": [("inserter", "stack-inserter"), ("item", "stack-inserter")],
    "carbon-fiber": [("item", "carbon-fiber")],
}

# Prototype types that are pulled in automatically when something refers to them by name.
FOLLOW = (
    "corpse", "explosion", "optimized-particle", "particle-source", "trivial-smoke", "sticker",
    "beam", "projectile", "stream", "fire", "smoke-with-trigger", "delayed-active-trigger",
    "chain-active-trigger",
)

# Keys dropped wherever they appear, and why.
STRIP = {
    "surface_conditions": "needs Space Age's planets",
    "heating_energy": "needs the freezing feature, which this mod leaves off",
    "default_import_location": "names a Space Age planet",
    "factoriopedia_simulation": "the simulations build Space Age scenes",
}
# Every key with this word in it is dropped too: frozen sprites are only drawn
# when the freezing feature is on.
STRIP_CONTAINING = "frozen"

# Technology icons copied when the art index has them. They are not named by any
# prototype this script copies, so they are listed by hand.
TECHNOLOGY_ICONS = [
    "foundry", "big-mining-drill", "turbo-transport-belt", "electromagnetic-plant", "tesla-weapons",
    "cryogenic-plant", "fusion-reactor", "railgun", "carbon-fiber", "rocket-turret", "agriculture",
    "tree-seeding", "heating-tower", "biochamber", "stack-inserter", "transport-belt-capacity",
    "steel-plate-productivity", "low-density-structure-productivity", "processing-unit-productivity",
    "plastics-productivity", "rocket-fuel-productivity", "artillery-damage",
]

SPACE_AGE = "__space-age__/"
OURS = "__%s__/space-age/" % MOD_NAME


def walk_strings(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from walk_strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from walk_strings(v)
    elif isinstance(value, str):
        yield value


# Fields whose value is the base game's own, read from the running game instead of
# copied. The harness has no size files for the base game's sprite sheets, so a copy
# made here would carry stand-in sizes.
LIVE = {
    "belt_reader": 'table.deepcopy(data.raw["transport-belt"]["transport-belt"].belt_animation_set.belt_reader)',
}


def clean(value):
    if isinstance(value, dict):
        return {k: ("\x01" + LIVE[k] if k in LIVE else clean(v))
                for k, v in value.items() if k not in STRIP and STRIP_CONTAINING not in k}
    if isinstance(value, list):
        return [clean(v) for v in value]
    if isinstance(value, str) and value.startswith(SPACE_AGE):
        # Space Age has a few paths with a doubled slash, which a zip does not forgive.
        return OURS + re.sub(r"/+", "/", value[len(SPACE_AGE):])
    return value


IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
KEYWORDS = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "goto", "if",
            "in", "local", "nil", "not", "or", "repeat", "return", "then", "true", "until", "while"}


def lua_string(text):
    out = ['"']
    for ch in text:
        if ch in '"\\':
            out.append("\\" + ch)
        elif ch == "\n":
            out.append("\\n")
        elif ord(ch) < 32:
            out.append("\\%d" % ord(ch))
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def lua_number(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    text = repr(value)
    return text[:-2] if text.endswith(".0") else text


# Fields that hold one of the game's defines, and the group it comes from.
DEFINE_KEYS = {"direction": "direction", "inventory_index": "inventory"}
DEFINE_NAMES = {}       # group -> {harness number: name}, filled in by main()


def lua(value, depth=0):
    """Python value -> Lua source, one short table per line where it fits."""
    if isinstance(value, str):
        if value.startswith("\x00"):
            return {"inf": "math.huge", "-inf": "-math.huge", "nan": "0/0"}[value[1:]]
        if value.startswith("\x01"):
            return value[1:]        # a Lua expression, see LIVE
        return lua_string(value)
    if isinstance(value, (bool, int, float)):
        return lua_number(value)
    if value is None:
        return "nil"
    if isinstance(value, list):
        parts = [lua(v, depth + 1) for v in value]
    else:
        parts = []
        # Number keys first and in order, so mixed tables keep their array part.
        numbered = sorted((int(k[1:]), k) for k in value if k.startswith("#") and k[1:].lstrip("-").isdigit())
        expected = 1
        for number, key in numbered:
            if number == expected:
                parts.append(lua(value[key], depth + 1))
                expected += 1
            else:
                parts.append("[%d] = %s" % (number, lua(value[key], depth + 1)))
        for key in sorted(k for k in value if not (k.startswith("#") and k[1:].lstrip("-").isdigit())):
            name = key if IDENT.match(key) and key not in KEYWORDS else "[%s]" % lua_string(key)
            if key in DEFINE_KEYS and isinstance(value[key], (int, float)) and not isinstance(value[key], bool):
                # The harness only has stand-in numbers for defines, so these are written by name.
                group = DEFINE_KEYS[key]
                parts.append("%s = defines.%s.%s" % (name, group, DEFINE_NAMES[group][value[key]]))
                continue
            parts.append("%s = %s" % (name, lua(value[key], depth + 1)))
    if not parts:
        return "{}"
    one_line = "{" + ", ".join(parts) + "}"
    if len(one_line) + 2 * depth <= 110 and "\n" not in one_line:
        return one_line
    pad = "  " * (depth + 1)
    return "{\n" + "".join(pad + p + ",\n" for p in parts) + "  " * depth + "}"


def main():
    cache, index_path = sys.argv[1], sys.argv[2]
    force = "--force" in sys.argv[3:]
    art = json.load(open(index_path))

    base = Harness(cache, {}).run()
    full_harness = Harness(cache, {}, wube=("elevated-rails", "recycler", "quality", "space-age"))
    full = full_harness.run()
    for group in set(DEFINE_KEYS.values()):
        DEFINE_NAMES[group] = {number: name for name, number in full_harness.defines[group].items()}
        assert len(DEFINE_NAMES[group]) == len(full_harness.defines[group]), group

    # Everything Space Age adds, by name, for the types we follow and for the report.
    added = {}
    for kind, protos in full.items():
        for name in protos:
            if name not in base.get(kind, {}):
                added.setdefault(name, []).append(kind)

    taken, files, loose = set(), {}, {}
    for file_name, roots in ROOTS.items():
        queue, protos = list(roots), []
        while queue:
            kind, name = queue.pop(0)
            if (kind, name) in taken:
                continue
            taken.add((kind, name))
            proto = full[kind][name]
            protos.append(proto)
            for text in walk_strings(proto):
                for other in added.get(text, ()):
                    if other in FOLLOW:
                        queue.append((other, text))
                    elif (other, text) not in [(k, n) for rs in ROOTS.values() for k, n in rs]:
                        loose.setdefault(file_name, set()).add("%s %s" % (other, text))
        files[file_name] = protos

    shutil.rmtree(OUT_LUA, ignore_errors=True)
    shutil.rmtree(OUT_ASSETS, ignore_errors=True)
    os.makedirs(OUT_LUA)
    available, report = {}, []
    for file_name, protos in files.items():
        cleaned = [clean(p) for p in protos]
        wanted, problems = set(), []
        for proto in cleaned:
            for text in walk_strings(proto):
                if text.startswith(OURS):
                    wanted.add(text[len(OURS):])
                elif re.match(r"__(elevated-rails|quality|recycler|space-age)__/", text):
                    problems.append("%s %s uses %s" % (proto["type"], proto["name"], text))
        missing = sorted(rel for rel in wanted if rel not in art)
        # A sprite sheet without its size file was loaded with stand-in sizes. That
        # goes for the base game's sheets too: those have to be listed in LIVE.
        text = json.dumps(cleaned)
        for placeholder in sorted(full_harness.placeholders):
            mod, path = placeholder.split("/", 1)
            prefix = OURS if mod == "space-age" else "__%s__/" % mod
            if (prefix + path[:-4] + ".png") in text:
                problems.append("no size file for %s/%s.png" % (mod, path[:-4]))
        available[file_name] = force or (not missing and not problems)
        size = 0
        if available[file_name]:
            body = ",\n".join("  " + lua(p, 1) for p in cleaned)
            with open(os.path.join(OUT_LUA, file_name + ".lua"), "w") as f:
                f.write("-- Generated by dev/extract_space_age.py from Space Age %s. Do not edit by hand.\n"
                        % full_harness.info["space-age"]["version"])
                names = ["%s %s" % (p["type"], p["name"]) for p in protos]
                f.write("-- %s%s\n" % (", ".join(names[:12]),
                                       "" if len(names) <= 12 else " and %d more" % (len(names) - 12)))
                f.write("return {\n" + body + ",\n}\n")
            size = os.path.getsize(os.path.join(OUT_LUA, file_name + ".lua"))
            for rel in wanted:
                if rel not in art:
                    continue
                dest = os.path.join(OUT_ASSETS, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copyfile(art[rel][1], dest)
        report.append((file_name, len(protos), size, len(wanted), missing, problems))

    icons = {}
    for name in TECHNOLOGY_ICONS:
        rel = "graphics/technology/%s.png" % name
        icons[name] = rel in art
        if icons[name]:
            dest = os.path.join(OUT_ASSETS, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copyfile(art[rel][1], dest)

    def lua_flags(flags):
        return "".join('    ["%s"] = %s,\n' % (name, "true" if ok else "false") for name, ok in flags.items())

    with open(os.path.join(OUT_LUA, "available.lua"), "w") as f:
        f.write("-- Generated by dev/extract_space_age.py. Do not edit by hand.\n")
        f.write("-- groups: which groups of Space Age prototypes were written. A group is left out\n")
        f.write("-- when any of its art or sound files could not be found, and the mod then skips\n")
        f.write("-- everything built on it.\n")
        f.write("-- technology_icons: which of Space Age's technology icons were found. The mod\n")
        f.write("-- builds a stand-in from other icons for the ones that were not.\n")
        f.write("return {\n  groups = {\n" + lua_flags(available) + "  },\n")
        f.write("  technology_icons = {\n" + lua_flags(icons) + "  },\n}\n")

    for file_name, count, size, files_wanted, missing, problems in report:
        state = "written" if available[file_name] else "LEFT OUT"
        print("%-22s %-8s %3d prototypes %7.1f kB %4d files" % (file_name, state, count, size / 1024, files_wanted))
        for rel in missing[:6]:
            print("    missing " + rel)
        if len(missing) > 6:
            print("    ... and %d more missing files" % (len(missing) - 6))
        for line in problems[:6]:
            print("    problem " + line)
        if len(problems) > 6:
            print("    ... and %d more problems" % (len(problems) - 6))
    print("technology icons missing: " + (", ".join(n for n, ok in icons.items() if not ok) or "none"))
    print("names that point at Space Age prototypes this script does not copy")
    print("(the hand-written files must replace each one):")
    for file_name, names in loose.items():
        print("  %s: %s" % (file_name, ", ".join(sorted(names))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
