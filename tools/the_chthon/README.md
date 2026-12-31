# The Chthon: how they are made

Everything in the mod's `units/CH*`, `sounds/`, `effects/` and `projectiles/CH*` comes from here. Nothing is copied from other games.

| File | What it makes |
|---|---|
| `../blender/chthon.py` | The parts they share: plates, limbs, spikes, fungus, materials, baking, leg solver, export |
| `../blender/skitter.py` | The Skitter: model, rig and clips |
| `../blender/brood.py` | The other eleven, one function each |
| `../blender/faction.py` | The queen, the buildings, the new troops and the eggs: `ns['make']('Regent', folder)` builds, animates, bakes and exports |
| `../blender/arsenal.py` | Everything of version 3: nine troops, twenty buildings, what they throw. `faction.py` runs it at the end, so `ns['make']` knows them too |
| `../blender/sky.py`, `../blender/sea.py` | What flies and what swims, with their factories and defences. `faction.py` runs them too |
| `../film/` | The film: `cast.py` saves each creature with its clips, `film.py` films the shots, `post.py` finishes them, `score.py` makes the sound and `reel.py` puts it all in the format of the game |
| `../blender/crate.py` | The ore crate |
| `chthon_import.py` | Blender's exports to the unit folders (textures and icons in the game's format) |
| `chthon_units.py` | Blueprints of units and projectiles, from one table with all the numbers |
| `chthon_faction.py` | Blueprints of the queen, the buildings and the litters |
| `chthon_arsenal.py` | Blueprints of the buildings of version 3 and of the Princess |
| `chthon_sky.py`, `chthon_sea.py` | Blueprints of the air and of the sea |
| `map_flats.py` | The maps Brood Flats and, with `tides` at the end, Brood Tides |
| `chthon_emblem.py` | The emblem of the faction |
| `chthon_effects.py` | Emitters, colour ramps and the mycelium decal |
| `chthon_icons.py` | The icons of the abilities and of the commander's improvements |
| `chthon_sounds.py` | The voices, synthesised, and the sound bank |

What each one can do, with its numbers and the words the game shows, is in `mods/the_chthon/lua/chdata.lua`. How it does it is in `mods/the_chthon/units/CHL*/CHL*_script.lua`, and what they share in `mods/the_chthon/lua/chthon.lua`.

## Changing one

- **A number** (health, damage, speed): change it in `chthon_units.py` and run it.
- **An ability** (range, cooldown, what its card says): change it in `chdata.lua`. The script and the panel both read it from there.
- **A model**: in Blender, `ns = runpy.run_path('.../tools/blender/brood.py')`, `B, tris = ns['build']('Ramback')`, `ns['deliver'](B, folder)`. Then `python chthon_import.py <folder> Ramback`. For the crate: `crate.py`, `export` and `Crate`.
- **A sound**: change its function in `chthon_sounds.py` and run `python chthon_sounds.py ../../mods/the_chthon/sounds wav` (the second folder gets `.wav` files to listen to).

Run the blueprint scripts in this order, for each one adds to what the one before wrote: `chthon_units.py`, `chthon_faction.py`, `chthon_arsenal.py`, `chthon_sky.py`, `chthon_sea.py`, `chthon_effects.py`, `chthon_icons.py`, `chthon_import.py`. Where the mod is, they read from the variable `CHTHON_MOD`.

Needs Python 3 with `numpy`, `scipy` and `pillow`. The film also needs `bpy`, `opencv-python` and `ffmpeg`.
