# Deep Core

A mod and map featuring a new game mode where you have to dig to find a relic.

Co-op campaign for 1 to 8 players against the mountain, made for
[RTS Core Engine](https://github.com/ThomasMonkman/rts-core-engine).
It has not been tested on regular FAF yet.

## [⬇ Download Deep Core v2](https://github.com/bayopello/Deep-Core-FAF/raw/main/download/deep_core_v2.zip)

![Digging out of the starting cave](docs/digging.jpg)

## Install

1. Unzip the file.
2. Copy `maps/nucleo_profundo` into your `maps` folder and
   `mods/nucleo_profundo_mod` into your `mods` folder. If you had an older
   version, delete those two folders first.
3. **Restart the game.** It only looks for new mods when it starts.
4. In the lobby, turn on the mod **Deep Core** and pick the map **Deep Core**.

Everybody in the game needs the same version.

## How to play

Find the Core hidden in the mountain, beat its guardian and bring the Core back
to the elevator in the middle of the map. You lose if every commander dies.

- **Dig.** Order an excavator, an engineer or your commander to reclaim the
  boulders in the walls. Excavators go on by themselves.
- **Explore.** Rooms and the Core move every game. Keep a unit next to the green
  terminal for about 6 seconds to claim the reward.
- **Mind the noise.** Digging fills the noise bar. When it is full, a nest
  attacks. Creatures also break in every 75 to 115 seconds. Destroying nests
  weakens them.
- **Find the Archives.** The T2 Archive unlocks T2 and expands the map. The T3
  Archive unlocks T3 and opens the way to the vault.
- **Take the Core.** Beat the guardian, keep a unit by the Core for 40 seconds
  and escort the Core Carrier to the elevator.

The **?** button on the panel explains this during the game.

![The briefing window and the status panel](docs/briefing.jpg)

## Lobby options

| Option | Choices |
| --- | --- |
| Mode | Standard, or Rush with 30, 25 or 20 minutes (each Archive adds 2) |
| Difficulty | Easy, Normal, Hard, Nightmare |
| Action | Calm, Normal, Intense: how often creatures break in |
| Digging noise | Low, Normal, High |
| Lost colonies | None, Random, Friendly, Hostile |
| Artillery | Off by default (the Fatboy is always allowed) |
| Tactical missiles, Anti-air | Off by default |
| Cutscenes | On, Off |

M28AI works as an ally: it digs and can finish the campaign.

## What is in this repository

| Folder | Contents |
| --- | --- |
| `maps/nucleo_profundo` | The map. The rules are in `nucleo_profundo_script.lua` |
| `mods/nucleo_profundo_mod` | Units, rocks, textures and interface |
| `tools` | Python scripts that made the map and the models |
| `download` | The zip to install, ready to use |
| `docs` | Screenshots and the README that goes in the download |

Changes in each version are in [CHANGELOG.md](CHANGELOG.md). Found a bug? Open an
[issue](https://github.com/bayopello/Deep-Core-FAF/issues) and attach your
`game.log`.
