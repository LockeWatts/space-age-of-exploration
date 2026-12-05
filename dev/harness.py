"""Loads Factorio's settings and data stages in plain Lua, without the game.

The game cannot run in CI or in most development sandboxes, so this module runs
the same Lua files the game would: core, base, and each enabled mod, in
dependency order, stage by stage. The result is data.raw as a Python dict.

It is not the game. It does not check prototypes against the engine's schema,
load sprites or run control scripts. It catches Lua errors, missing prototypes
and wrong names, which is most of what breaks a data-only mod.

Needs the lupa package (pip install lupa).

Game files (core, base, space-age, ...) are read from a cache directory and
fetched on first use from Wube's public factorio-data repository.
"""
import json
import os
import re
import subprocess

import lupa.lua52 as lua  # Factorio embeds Lua 5.2

WUBE_MODS = ("core", "base", "elevated-rails", "quality", "recycler", "space-age")
RAW_URL = "https://raw.githubusercontent.com/wube/factorio-data/{tag}/{mod}/{path}"
API_URL = "https://lua-api.factorio.com/{version}/{name}"
FLAGS = ("quality", "rail_bridges", "space_travel", "spoiling", "freezing",
         "segmented_units", "expansion_shaders")
STAGES = ("settings", "settings-updates", "settings-final-fixes",
          "data", "data-updates", "data-final-fixes")

BOOTSTRAP = r'''
local py_read, py_log = ...
local loaded, stack = {}, {}

unpack = unpack or table.unpack
function log(message) py_log(type(message) == "string" and message or serpent.line(message)) end
function table_size(t) local n = 0 for _ in pairs(t) do n = n + 1 end return n end
function localised_print() end

local function sorted_keys(t)
  local keys = {}
  for k in pairs(t) do keys[#keys + 1] = k end
  table.sort(keys, function(a, b)
    if type(a) == type(b) and (type(a) == "number" or type(a) == "string") then return a < b end
    return type(a) < type(b)
  end)
  return keys
end
local function dump(value, indent, depth, seen)
  if type(value) == "string" then return string.format("%q", value) end
  if type(value) ~= "table" then return tostring(value) end
  if seen[value] then return "<cycle>" end
  seen[value] = true
  local parts, pad = {}, indent and string.rep(indent, depth + 1) or ""
  for _, k in ipairs(sorted_keys(value)) do
    local key = type(k) == "string" and k:match("^[%a_][%w_]*$") and k or "[" .. dump(k, nil, 0, seen) .. "]"
    parts[#parts + 1] = pad .. key .. " = " .. dump(value[k], indent, depth + 1, seen)
  end
  seen[value] = nil
  if indent then
    return "{\n" .. table.concat(parts, ",\n") .. "\n" .. string.rep(indent, depth) .. "}"
  end
  return "{" .. table.concat(parts, ", ") .. "}"
end
serpent = {
  block = function(v) return dump(v, "  ", 0, {}) end,
  line = function(v) return dump(v, nil, 0, {}) end,
  dump = function(v) return "do local _=" .. dump(v, nil, 0, {}) .. ";return _;end" end,
}

local function version_parts(v)
  local parts = {}
  for n in tostring(v):gmatch("%d+") do parts[#parts + 1] = tonumber(n) end
  return parts
end
helpers = setmetatable({
  compare_versions = function(a, b)
    local x, y = version_parts(a), version_parts(b)
    for i = 1, math.max(#x, #y) do
      local d = (x[i] or 0) - (y[i] or 0)
      if d ~= 0 then return d < 0 and -1 or 1 end
    end
    return 0
  end,
}, { __index = function(_, k) error("helpers." .. tostring(k) .. " is not available in the harness") end })

local function split(name)
  local mod, rest = name:match("^__(.-)__[./](.+)$")
  local path = (rest or name):gsub("%.lua$", ""):gsub("%.", "/")
  return mod, path
end

function require(name)
  local mod, path = split(name)
  local here = stack[#stack]
  local candidates = {}
  if mod then
    candidates[1] = { mod, path }
  else
    candidates[#candidates + 1] = { here.mod, path }
    if here.dir ~= "" then candidates[#candidates + 1] = { here.mod, here.dir .. "/" .. path } end
    candidates[#candidates + 1] = { "core", "lualib/" .. path }
  end
  for _, c in ipairs(candidates) do
    local key = c[1] .. "/" .. c[2]
    if loaded[key] ~= nil then return loaded[key] end
    local source = py_read(c[1], c[2] .. ".lua")
    if source then
      local chunk, err = load(source, "@__" .. c[1] .. "__/" .. c[2] .. ".lua")
      if not chunk then error(err, 0) end
      stack[#stack + 1] = { mod = c[1], dir = c[2]:match("^(.*)/[^/]*$") or "" }
      local result = chunk(name)
      stack[#stack] = nil
      if result == nil then result = true end
      loaded[key] = result
      return result
    end
  end
  error("module " .. name .. " not found (required from " .. here.mod .. "/" .. here.dir .. ")", 2)
end

function __run_stage(mod, file)
  local source = py_read(mod, file .. ".lua")
  if not source then return false end
  loaded = {}
  stack = { { mod = mod, dir = "" } }
  local chunk, err = load(source, "@__" .. mod .. "__/" .. file .. ".lua")
  if not chunk then error(err, 0) end
  local ok, trace = xpcall(chunk, debug.traceback)
  if not ok then error(trace, 0) end
  return true
end

-- JSON out. Arrays stay arrays; a table with any other key becomes an object,
-- with number keys written as "#1", "#2" so they can be told apart later.
-- Infinite numbers are written as strings that start with a NUL character.
local function json(value, out)
  local t = type(value)
  if t == "string" then
    out[#out + 1] = '"' .. value:gsub('[%c"\\]', function(c)
      return string.format("\\u%04x", c:byte())
    end) .. '"'
  elseif t == "number" then
    if value ~= value then out[#out + 1] = '"\\u0000nan"'
    elseif value == math.huge then out[#out + 1] = '"\\u0000inf"'
    elseif value == -math.huge then out[#out + 1] = '"\\u0000-inf"'
    elseif value == math.floor(value) and math.abs(value) < 2^53 then out[#out + 1] = string.format("%d", value)
    else out[#out + 1] = string.format("%.17g", value) end
  elseif t == "boolean" then out[#out + 1] = tostring(value)
  elseif t == "table" then
    local n, count = #value, 0
    for _ in pairs(value) do count = count + 1 end
    if count == n and n > 0 then
      out[#out + 1] = "["
      for i = 1, n do
        if i > 1 then out[#out + 1] = "," end
        json(value[i], out)
      end
      out[#out + 1] = "]"
    else
      out[#out + 1] = "{"
      local first = true
      for _, k in ipairs(sorted_keys(value)) do
        local v = value[k]
        if type(v) ~= "function" then
          if not first then out[#out + 1] = "," end
          first = false
          json(type(k) == "number" and ("#" .. string.format("%d", k)) or tostring(k), out)
          out[#out + 1] = ":"
          json(v, out)
        end
      end
      out[#out + 1] = "}"
    end
  else out[#out + 1] = "null" end
end
function __json(value)
  local out = {}
  json(value, out)
  return table.concat(out)
end
'''


def _fetch(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    result = subprocess.run(
        ["curl", "-s", "-L", "-m", "60", "-o", dest + ".part", "-w", "%{http_code}", url],
        capture_output=True, text=True)
    if result.stdout.strip() == "200":
        os.replace(dest + ".part", dest)
        return True
    if os.path.exists(dest + ".part"):
        os.remove(dest + ".part")
    return False


# Defines whose real number is known and differs from their position in the documentation.
DEFINE_VALUES = {("constant", "default_icon_size"): 64}


class Harness:
    """One load of the game's settings and data stages.

    cache: directory for fetched game files and API docs.
    mods: {name: unpacked directory} for every non-Wube mod to enable.
    wube: which of Wube's own mods to enable, besides core and base.
    stubs: {name: version} for mods that only need to appear in the `mods` table,
           such as graphics-only dependencies.
    settings: {setting name: value} overrides for startup settings.
    """

    def __init__(self, cache, mods, wube=(), stubs=None, settings=None, tag="2.1.26", fetch=True):
        self.cache = os.path.abspath(cache)
        self.tag = tag
        self.fetch = fetch
        self.roots = {name: os.path.join(self.cache, "factorio-data", tag, name)
                      for name in ("core", "base") + tuple(wube)}
        self.roots.update({name: os.path.abspath(path) for name, path in mods.items()})
        self.stubs = dict(stubs or {})
        self.setting_overrides = dict(settings or {})
        self.missing_path = os.path.join(self.cache, "factorio-data", tag, ".missing")
        self.missing = set()
        self.placeholders = set()
        if os.path.exists(self.missing_path):
            self.missing = set(open(self.missing_path).read().split("\n"))
        self.info = {name: self._info(name) for name in self.roots if name != "core"}
        self.order = self._order()
        self.log = []
        self.raw = None
        self.startup = None

    # -- files ---------------------------------------------------------------
    def read(self, mod, path):
        root = self.roots.get(mod)
        if root is None:
            return None
        full = os.path.join(root, path)
        if os.path.isfile(full):
            return open(full, encoding="utf-8", errors="replace").read().lstrip("﻿")
        key = mod + "/" + path
        if mod in WUBE_MODS and self.fetch and key not in self.missing:
            if _fetch(RAW_URL.format(tag=self.tag, mod=mod, path=path), full):
                return open(full, encoding="utf-8", errors="replace").read().lstrip("﻿")
            self.missing.add(key)
            os.makedirs(os.path.dirname(self.missing_path), exist_ok=True)
            with open(self.missing_path, "w") as f:
                f.write("\n".join(sorted(self.missing)))
        if re.match(r"graphics/.*\.lua$", path):
            # Sprite sheets ship with a small Lua file of sizes that util.sprite_load
            # reads. Wube's data repository leaves the graphics folder out, so stand in
            # for the ones that are not on disk and remember which they were.
            self.placeholders.add(key)
            return "return {width = 64, height = 64, shift = {0, 0}, line_length = 1, frames = 1, scale = 0.5}"
        if mod in WUBE_MODS and path.startswith("menu-simulations/"):
            return "return {}"  # also left out of Wube's data repository
        if mod in WUBE_MODS and re.match(r"sound/ambient/.*\.lua$", path):
            # Music tracks that are defined next to their sound files.
            return 'return {type = "ambient-sound", name = "harness-stand-in-%s"}' % os.path.basename(path)[:-4]
        return None

    def api(self, name, version="latest"):
        dest = os.path.join(self.cache, "api", version, name)
        if not os.path.exists(dest) and not _fetch(API_URL.format(version=version, name=name), dest):
            raise RuntimeError("could not fetch " + name)
        return json.load(open(dest))

    def _info(self, name):
        text = self.read(name, "info.json")
        if text is None:
            raise RuntimeError("no info.json for mod " + name)
        return json.loads(text)

    # -- load order ----------------------------------------------------------
    def _order(self):
        """Dependencies first; among mods that are ready, alphabetical."""
        deps = {}
        for name, info in self.info.items():
            wanted = set()
            for dep in info.get("dependencies", ["base"]):
                m = re.match(r"^\s*(!|\?|\(\?\)|~|\+)?\s*([^<>=]+?)\s*(?:[<>=]+\s*[\d.]+)?\s*$", dep)
                prefix, other = m.group(1), m.group(2)
                if prefix in ("!", "~") or other not in self.info:
                    continue
                wanted.add(other)
            deps[name] = wanted
        order, left = [], set(deps)
        while left:
            ready = sorted((n for n in left if deps[n] <= set(order)), key=lambda n: (n != "base", n.lower()))
            if not ready:
                raise RuntimeError("dependency cycle among " + ", ".join(sorted(left)))
            order.append(ready[0])
            left.remove(ready[0])
        return order

    # -- lua -----------------------------------------------------------------
    def _runtime(self):
        L = lua.LuaRuntime(unpack_returned_tuples=True, register_eval=False,
                           register_builtins=False, attribute_filter=lambda o, n, s: None)
        L.execute(BOOTSTRAP, self.read, lambda message: self.log.append(str(message)))
        g = L.globals()
        g.mods = L.table_from({**self.stubs, **{n: i["version"] for n, i in self.info.items()}})
        flags = {flag: any(i.get(flag + "_required") for i in self.info.values()) for flag in FLAGS}
        g.feature_flags = L.table_from(flags)
        defines = {}
        self.defines = {}
        for group in self.api("runtime-api.json")["defines"]:
            defines[group["name"]] = self._define(L, group, self.defines.setdefault(group["name"], {}))
        g.defines = L.table_from(defines)
        return L

    def _define(self, L, group, record):
        """One group of defines. The API file lists the names but not the game's
        numbers, so each name gets its position in the documentation. That is the
        real number for defines.direction and only a stand-in for the rest: never
        write one of these numbers into a file the game will read (self.defines
        maps them back to names)."""
        table = {}
        for value in group.get("values", []):
            table[value["name"]] = DEFINE_VALUES.get((group["name"], value["name"]), value["order"])
            record[value["name"]] = table[value["name"]]
        for sub in group.get("subkeys", []):
            table[sub["name"]] = self._define(L, sub, record.setdefault(sub["name"], {}))
        return L.table_from(table)

    def run(self):
        # The settings stage and the data stage each get their own Lua state.
        L = self._runtime()
        run_stage = L.globals()["__run_stage"]
        L.execute('require = require; __run_stage("core", "lualib/dataloader")')
        for stage in STAGES[:3]:
            for mod in self.order:
                run_stage(mod, stage)
        startup = {}
        raw = json.loads(L.eval("__json(data.raw)"))
        for kind in ("bool-setting", "int-setting", "double-setting", "string-setting", "color-setting"):
            for name, proto in raw.get(kind, {}).items():
                if proto.get("setting_type") == "startup":
                    value = proto.get("forced_value") if proto.get("hidden") and "forced_value" in proto \
                        else proto.get("default_value")
                    startup[name] = self.setting_overrides.get(name, value)
        self.startup = startup

        L = self._runtime()
        run_stage = L.globals()["__run_stage"]
        L.execute('__run_stage("core", "lualib/dataloader")')
        L.globals().settings = L.eval(
            "function(text) local startup = {} "
            "for name, value in pairs(text) do startup[name] = { value = value } end "
            "return { startup = startup } end")(self._to_lua(L, startup))
        run_stage("core", "data")
        for stage in STAGES[3:]:
            for mod in self.order:
                run_stage(mod, stage)
        self.lua = L
        self.raw = json.loads(L.eval("__json(data.raw)"))
        return self.raw

    def _to_lua(self, L, value):
        if isinstance(value, dict):
            return L.table_from({k: self._to_lua(L, v) for k, v in value.items()})
        if isinstance(value, list):
            return L.table_from([self._to_lua(L, v) for v in value])
        return value


def number_keys(value):
    """Undo the "#1" key encoding for callers that want Lua-shaped tables."""
    if isinstance(value, dict):
        return {(int(k[1:]) if k.startswith("#") and k[1:].lstrip("-").isdigit() else k): number_keys(v)
                for k, v in value.items()}
    if isinstance(value, list):
        return [number_keys(v) for v in value]
    return value
