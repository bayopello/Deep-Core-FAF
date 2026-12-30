# The Chthon

A playable faction for [RTS Core Engine](https://github.com/ThomasMonkman/rts-core-engine),
on any map, against people or AIs: a hive that is planted, gives birth in litters and grows
with what it kills. Land only for now, from T1 to T4.

It is a mod of its own. You don't need Deep Core to play it.

## [⬇ Download The Chthon v2](https://github.com/bayopello/Deep-Core-FAF/releases/tag/chthon-v2)

![Two Wardens meet](faction_battle.jpg)

## Install

1. Unzip the file.
2. Copy `mods/the_chthon` into your `mods` folder. `maps/brood_flats`, a small flat map for
   two players, is optional.
3. **Restart the game.** It only looks for new mods when it starts.
4. In the lobby, turn on the mod **The Chthon** and pick its orange emblem as your faction.

Everybody in the game needs the same version. It cannot be on together with Deep Core v4,
which brings its own copy of the creatures.

## How it plays

- **Nothing is built: it is planted.** A queen or a Borer leaves the seed and it grows by
  itself, slowly. With their help it grows much faster, and when they are idle they help on
  their own.
- **Mycelium.** The ground around the buildings turns brown. The Chthon heal on it, and a pit
  on it breeds 25 % faster.
- **Litters.** A pit gives several T1 creatures at once. From T2 on they come one by one, but
  the Cinder Ticks, in pairs.
- **Turrets that feed.** Spines and Barbs grow twice with what they kill. When you select one,
  the orange ring is the range it has now.
- **Infection.** What dies infected leaves no wreck: a creature of yours hatches from it.
- **Nothing is wasted.** Borers eat wrecks and give birth with what they swallow.

Rest the mouse on a creature and a card explains it. With some selected, their abilities are
on the bar at the bottom left: **left click** uses them, **right click** switches between
automatic and manual. They can have keys (F1, look for "Chthon").

![A young hive](faction_base.jpg)

## The queen

Your commander is **the Regent**: scythes, thorns and a rain of spores. In her improvements she
can shut herself in a chrysalis (900 mass, 24000 energy, 100 seconds). Inside she cannot move
or fight, and takes half the damage. She comes out as one of three, for good, and all three
plant T2.

| Form | Health | What she does | Her improvements |
| --- | --- | --- | --- |
| **The Hunter** | 16000 | Fast, four scythes, and a leap of up to 30 that does 700 damage around her | Long blades, Bloodlust, Thick plates, Steel tendons |
| **The Mother** | 13000 | Plants the fastest, gives birth to Skitters, and the hive around her does 15 % more damage | Rich soil, Royal jelly, Great brood |
| **The Plague** | 12500 | Two cannons that infect from 34 away, fungus wherever you say, and mycelium where she walks | Long barrels, Virulence, Living bark, Miasma |

All three can also grow **Elder seeds**, to plant T3 and T4 and to do it more than twice as fast.

![The Mother, the Plague and a chrysalis](faction_queens.jpg)

![The Hunter and her improvements](faction_upgrades.jpg)

## Creatures

Mass is for each one.

| Tech | Creature | Mass | What it does |
| --- | --- | --- | --- |
| T1 | Mote, 3 at a time | 12 | Scout. Leaves eyes behind that go on watching |
| T1 | Skitter, 3 at a time | 35 | Jumps on its prey and bites. The more of them, the harder |
| T1 | Slagtail, 3 at a time | 55 | Artillery that leaves the ground burning |
| T1 | Vaulter, 6 at a time | 24 | Anti-air. One leap, 180 damage, and it dies |
| T1 | Borer | 60 | Plants T1, eats wrecks |
| T2 | Lurcher | 255 | Circles its prey shooting, and jumps in to bite |
| T2 | Ramback | 430 | Tank. Its charge throws units aside and breaks buildings |
| T2 | Cinder Tick, 2 at a time | 150 | Living bomb that infects |
| T2 | Droner | 170 | Anti-air. A cloud of gnats that stays in the air |
| T2 | Shepherd | 260 | Heals everything around it |
| T2 | Veilcap | 260 | Hides its herd from sight |
| T2 | Elder Borer | 130 | Plants up to T2 |
| T3 | Mantle | 880 | Ambusher: disappears, jumps out and cuts |
| T3 | Kiln Weaver | 640 | Mortar that seeds fungus |
| T3 | Basilisk | 1650 | Its acid turns to stone |
| T3 | Great Borer | 312 | Plants everything |
| T4 | The Warden | 23000 | Drills, a furnace, and burning rocks at up to 72: 950 damage each |
| T4 | Broodmother | 23000 | Gives birth as she fights, throws sacs that hatch at up to 64, heals the hive, eats wrecks |

## Buildings

| Tech | Building | What it does |
| --- | --- | --- |
| T1 to T3 | Brood Pit | The factory. It grows from one tech to the next |
| T1 to T3 | Taproot | Mass: 2, 6 and 18 a second. It upgrades too |
| T1, T2, T3 | Ember Gland, Cluster and Heart | Energy: 20, 500 and 2500 a second |
| T1 | Crop, Hearth | Mass and energy storage. They swell as they fill |
| T1 | Listener | Radar |
| T1 | Rib Wall | Wall |
| T1 | Spine | Turret against land. 83, 167 and 309 damage a second as it grows, and 21, 25 and 30 range |
| T1 | Barb | Turret against air, 36, 41 and 46 range |
| T2 | Spore Canopy | Shield. Shots go in, but its cloud pays for the damage, up to 9000 |
| T2 | Swatter | Catches tactical missiles, and eats them |

## Not yet

- Air, sea and strategic weapons.
- AIs cannot play the faction. If one gets it, it plays another instead. They do fight against it.
- It has not been tested on the regular FAF client.
- T1 has been balanced over many games between bots. T2 and T3, only in single fights: tell me
  what you find in an [issue](https://github.com/bayopello/Deep-Core-FAF/issues).

![The faction](the_chthon.jpg)
