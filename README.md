# Space Age of Exploration

Brings [Space Age](https://factorio.com/space-age)'s buildings, turrets and bonus researches into [Space Exploration](https://mods.factorio.com/mod/space-exploration). Everything is made from Space Exploration's materials and researched with its science packs.

You need to own the Space Age expansion, with the Space Age mod itself switched off: Space Exploration does not load alongside it. The Elevated Rails and Quality mods can stay on.

## What it adds

**Upgrades for what you already have**

- **Foundry.** Casts Space Exploration's ingots four times as fast as a casting machine, with 50% built-in productivity. It is the only thing besides the casting machine that can cast, and it also casts iridium ingots. Planets only.
- **Big mining drill.** The area mining drill's upgrade, on the same footprint, so the upgrade planner swaps one for the other. Made in the foundry.
- **Turbo transport belt, underground belt and splitter.** The express belts' upgrade. Made in the foundry. Planets only.
- **Stack inserter**, with two **transport belt capacity** researches that let it stack items on belts.

**Buildings that are a choice**

- **Electromagnetic plant.** Makes copper cable, circuits, holmium cable and holmium solenoids with 50% built-in productivity. Planets only.
- **Cryogenic plant.** Runs the space radiator's and space hypercooler's recipes, in space or on a planet, with more module slots. It also makes thermofluid from cryonite slush and heavy oil, without chemical gel. It fits a hypercooler's footprint and can be built over one.
- **Biochamber.** Runs the vitamelange bloom and extract recipes with 50% built-in productivity. It runs on electricity and needs no nutrients. Planets only.
- **Agricultural tower** and **tree seeds.** Plants and harvests trees for wood. Planets only.
- **Heating tower.** Burns anything for heat, at 250% efficiency.
- **Fusion reactor and fusion generator.** The reactor takes fusion power cells and supercooled thermofluid and gives Space Exploration's plasma stream. The generator turns that into power and hot thermofluid, which you cool and send round again.

**Weapons**

- **Tesla turret**, after Space Exploration's own tesla gun.
- **Rocket turret.**
- **Railgun turret.** Fires Space Exploration's railgun ammo for 10,000 damage a shot, at Space Age's range and firing rate. Made in the cryogenic plant.
- **Artillery shell damage**, an infinite research.

**Materials and researches**

- **Carbon fiber**, made from coal and vitalic acid. It goes into the stack inserter, the rocket turret, the railgun turret and a second, cheaper recipe for space elevator cable.
- **Productivity researches** for steel plate, low density structure, processing unit, plastic bar, rocket fuel and cargo rocket section. Each has 30 levels of +10%. The later levels need Space Exploration's deep space science packs.

## What it leaves alone

Space Exploration's own recipes, machines and names are not changed. Where Space Exploration already has its own version of something from Space Age, such as the railgun or the tesla gun, its version stays. Nothing here runs a script during play: the mod only defines prototypes.

## Credits and licence

The code is under the MIT licence. The graphics, sounds and original prototype definitions of the Space Age buildings belong to Wube Software and are not covered by it: see [ASSET_LICENSE_NOTICE.txt](ASSET_LICENSE_NOTICE.txt). The mod is marked as needing the Space Age expansion, so the game only loads it for players who own it.

Space Exploration is by Earendel. This mod is not made or endorsed by Wube Software or by Space Exploration's authors.

## Checking a change

`dev/` holds the tools used to build and check the mod. None of it ships in the release zip.

- `dev/extract_space_age.py` rebuilds `prototypes/space-age/` and `space-age/` from Space Age's own data.
- `dev/check.py` loads the mod next to Space Exploration in a Lua harness and checks that every name, recipe, upgrade, file and sprite size holds together. It needs `pip install lupa` and unpacked copies of the mods listed in `dev/test-mods.json`:

      python3 dev/check.py CACHE MODS

  It is not the game. Start Factorio with the mod before a release.
- `dev/package.sh` builds the zip, and `dev/RELEASING.md` describes a release.
