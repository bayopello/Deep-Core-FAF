# Deep Core

A mod and map featuring a new game mode where you have to dig to find a relic.

Co-op campaign for 1 to 8 players (2 or more recommended) against the mountain,
made for [RTS Core Engine](https://github.com/ThomasMonkman/rts-core-engine).
It has not been tested on regular FAF yet.

## [⬇ Download Deep Core v3](https://github.com/bayopello/Deep-Core-FAF/raw/main/download/deep_core_v3.zip)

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
- **Watch the clock.** When the countdown ends the Reaping begins: huge machines
  dig in from the edges to kill the commanders. You can still win.

The **?** button on the panel explains this during the game.

![The vote that opens the game](docs/vote.jpg)

![Digging out of the starting cave](docs/digging.jpg)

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
| `mods/nucleo_profundo_mod` | Units, rocks, textures and interface |
| `tools` | Python scripts that made the map and the models |
| `download` | The zip of each version, ready to install |
| `docs` | Screenshots and the README that goes in the download |

Changes in each version are in [CHANGELOG.md](CHANGELOG.md). Found a bug? Open an
[issue](https://github.com/bayopello/Deep-Core-FAF/issues) and attach your
`game.log`.
