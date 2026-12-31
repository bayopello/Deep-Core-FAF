# Deep Core

A mod and map featuring a new game mode where you have to dig to find a relic.

Co-op campaign for 1 to 8 players (2 or more recommended) against the mountain
and what lives in it, made for
[RTS Core Engine](https://github.com/ThomasMonkman/rts-core-engine).
It has not been tested on regular FAF yet.

By **Bayopello**.

## [⬇ Download Deep Core v4](https://github.com/bayopello/Deep-Core-FAF/raw/main/download/deep_core_v4.zip)

**New: [the Chthon as a playable faction](docs/the_chthon.md)**, for any map, in a mod of its own.
[⬇ Download The Chthon v4](https://github.com/bayopello/Deep-Core-FAF/releases/tag/chthon-v4)

![An Archive and a relic, two of the things you have to protect](docs/archive.jpg)

## Install

1. Unzip the file.
2. If you had an older version, delete `maps/nucleo_profundo` and
   `mods/nucleo_profundo_mod` first.
3. Copy `maps/nucleo_profundo` into your `maps` folder and
   `mods/nucleo_profundo_mod` into your `mods` folder.
4. **Restart the game.** It only looks for new mods when it starts.
5. In the lobby, turn on the mod **Deep Core** and pick the map **Deep Core**.

Everybody in the game needs the same version.

## How to play

Find the Core hidden in the mountain, beat the Warden and bring the Core back to
the elevator in the middle of the map. You lose if every commander dies.

- **Dig.** Order an excavator, an engineer or your commander to reclaim the
  boulders in the walls. Excavators go on by themselves.
- **Reclaim the ore crates.** They are full of mass: two next to every commander,
  3 to 6 in each ore store, and now and then one buried in the rock.
- **Explore.** Rooms and the Core change every game. Keep a unit next to the green
  terminal for about 6 seconds to claim the reward.
- **Protect the Archives.** They unlock T2 and T3. If one is destroyed you lose 5
  minutes and the Warden grows stronger.
- **Hold the relics.** You vote for the power each one gives. It works for whoever
  stands next to it, creatures included.
- **Kill the nests.** They breed, fight back and burst into living bombs, but each
  one you destroy weakens every attack.
- **Mind the noise.** Digging fills the noise bar. When it is full, a nest attacks.
- **Take the Core.** Beat the Warden, keep a unit by the Core for 40 seconds and
  escort it home. It floats, but it cannot cross rock.
- **Watch the clock.** When the countdown ends the Reaping begins: huge creatures
  dig in from the edges to kill the commanders. You can still win.

The **?** button on the panel explains this during the game.

![Ore crates](docs/crates.jpg)

![The vote that opens the game](docs/vote.jpg)

![Digging out of the starting cave](docs/digging.jpg)

## The Chthon

The mountain has its own faction: twelve creatures with their own models, voices and
abilities. In Deep Core they are the enemy. To play as them on any other map there is
[a separate mod](docs/the_chthon.md), with a commander, buildings and more creatures. For now
the two mods cannot be on at the same time.

![The twelve creatures](docs/chthon.jpg)

**What does that one do?** Rest the mouse on it, and a card explains what it is for,
its abilities with their numbers, and when it uses them.

**Capture them.** An engineer can capture a creature, and from then on it obeys you.
With one selected, its abilities are on the bar at the bottom left:

![The bar and a card](docs/abilities.jpg)

- **Left click** uses it. Some ask for a place, an enemy or a wreck to click.
- **Right click**, or the AUTO button, switches between automatic and manual. On
  automatic the creature chooses the moment, but it never drops an order of yours.
- They can have keys too: look for "Chthon" in the key bindings (F1).

| Creature | Ability |
| --- | --- |
| Borer | **Devour**: eats a wreck and gives birth to Skitters and Slagtails |
| Lurcher | **Hunt**: circles its prey, shooting, until it is dead |
| Ramback | **Charge**: a straight run that throws units aside and breaks buildings |
| Cinder Tick | **Burst**: 1000 damage around it, and fungus that infects |
| Shepherd | **Bloom**: heals everything around it at once, and cures infection |
| Veilcap | **Thick fog**: its herd stays hidden even while it fights |
| Mantle | **Ambush**: disappears, and jumps out with a cut that does 2.6 times the damage |
| Kiln Weaver | **Seed**: covers a place with fungus |
| Basilisk | **Petrify**: turns an enemy to stone for 4 seconds |
| The Warden | **Roar**: the hive goes wild. It cannot be captured |

## Lobby options

| Option | Choices |
| --- | --- |
| Map size | 10x10 or 20x20 |
| Difficulty | Easy, Normal, Hard, Nightmare. It also grows with the players |
| Countdown | 45, 60, 30 or 20 minutes, or Off |
| When time runs out | The Reaping, or Defeat |
| Votes | On, Off |
| Action | Calm, Normal, Intense: how often creatures break in |
| Digging noise | Low, Normal, High |
| Lost colonies | None, Random, Friendly, Hostile |
| Artillery | Off by default (the Fatboy is always allowed) |
| Tactical missiles, Anti-air | Off by default |
| Cutscenes | On, Off |

M28AI works as an ally: it digs, fights and can finish the campaign on Easy.

## What is in this repository

| Folder | Contents |
| --- | --- |
| `maps/nucleo_profundo` | The map. The rules are in `nucleo_profundo_script.lua` |
| `mods/nucleo_profundo_mod` | Units, rocks, textures, sounds and interface |
| `mods/the_chthon`, `maps/brood_flats`, `maps/brood_tides` | [The playable faction](docs/the_chthon.md), and two small maps to try it |
| `tools` | The scripts that made the map, the models, the effects and the sounds. [How the Chthon are made](tools/chthon/README.md), and [the playable faction](tools/the_chthon/README.md) |
| `download` | The zip of each version, ready to install |
| `docs` | Screenshots and the README that goes in the download |

Changes in each version are in [CHANGELOG.md](CHANGELOG.md). Found a bug? Open an
[issue](https://github.com/bayopello/Deep-Core-FAF/issues) and attach your
`game.log`.
