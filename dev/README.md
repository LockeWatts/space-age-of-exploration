# Development tools

This folder holds the tools used to build and check the mod. None of it ships in the release zip.

- `dev/extract_space_age.py` rebuilds `prototypes/space-age/` and `space-age/` from Space Age's own data.
- `dev/check.py` loads the mod next to Space Exploration in a Lua harness and checks that every name, recipe, upgrade, file and sprite size holds together. It needs `pip install lupa` and unpacked copies of the mods listed in `dev/test-mods.json`:

      python3 dev/check.py CACHE MODS

  It is not the game. Start Factorio with the mod before a release.
- `dev/package.sh` builds the zip, and `dev/RELEASING.md` describes a release.
