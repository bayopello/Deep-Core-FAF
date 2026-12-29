# The Chthon: how they are made

Everything in the mod's `units/CHL*`, `sounds/`, `effects/` and `projectiles/CH*` comes from here. Nothing is copied from other games.

| File | What it makes |
|---|---|
| `../blender/chthon.py` | The parts they share: plates, limbs, spikes, fungus, materials, baking, leg solver, export |
| `../blender/skitter.py` | The Skitter: model, rig and clips |
| `../blender/brood.py` | The other eleven, one function each |
| `../blender/crate.py` | The ore crate |
| `chthon_import.py` | Blender's exports to the unit folders (textures and icons in the game's format) |
| `chthon_units.py` | Blueprints of units and projectiles, from one table with all the numbers |
| `chthon_effects.py` | Emitters, colour ramps and the mycelium decal |
| `chthon_icons.py` | The icons of the abilities |
| `chthon_sounds.py` | The voices, synthesised, and the sound bank |

What each one can do, with its numbers and the words the game shows, is in `mods/nucleo_profundo_mod/lua/chdata.lua`. How it does it is in `mods/nucleo_profundo_mod/units/CHL*/CHL*_script.lua`, and what they share in `mods/nucleo_profundo_mod/lua/chthon.lua`.

## Changing one

- **A number** (health, damage, speed): change it in `chthon_units.py` and run it.
- **An ability** (range, cooldown, what its card says): change it in `chdata.lua`. The script and the panel both read it from there.
- **A model**: in Blender, `ns = runpy.run_path('.../tools/blender/brood.py')`, `B, tris = ns['build']('Ramback')`, `ns['deliver'](B, folder)`. Then `python chthon_import.py <folder> Ramback`. For the crate: `crate.py`, `export` and `Crate`.
- **A sound**: change its function in `chthon_sounds.py` and run `python chthon_sounds.py ../../mods/nucleo_profundo_mod/sounds wav` (the second folder gets `.wav` files to listen to).

Needs Python 3 with `numpy`, `scipy` and `pillow`.
