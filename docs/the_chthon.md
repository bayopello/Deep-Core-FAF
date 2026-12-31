# The Chthon

A playable faction for [RTS Core Engine](https://github.com/ThomasMonkman/rts-core-engine),
on any map, against people or AIs: a hive that is planted, gives birth in litters and grows
with what it kills. On land, in the air and in the water, from T1 to T4.

It is a mod of its own. You don't need Deep Core to play it.

## [⬇ Download The Chthon v4](https://github.com/bayopello/Deep-Core-FAF/releases/tag/chthon-v4)

![A Kraken pulls down a fleet while a Vespiary sends its wasps](faction_sea.jpg)

## Install

1. Unzip the file. If you had an older version, delete `mods/the_chthon` first.
2. Copy `mods/the_chthon` into your `mods` folder. `maps/brood_flats` and `maps/brood_tides`,
   two small maps to try it on land and on the sea, are optional.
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
- **Nothing is wasted.** Borers eat wrecks and give birth with what they swallow, and Rumens
  digest the ones around them.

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

## The princess

She has three slots, and in each one you choose one of three. You can change your mind.

| Slot | To fight | To move | To feed the hive |
| --- | --- | --- | --- |
| Body | Royal carapace: 9000 more health | Wings: she flies up to 110 away | Deep roots: rooted, she plants 2.6 times as fast and mends the buildings |
| Arms | Marrow: bones at 42 range that go through | Steel tendons: leaps on an enemy | Venom: 70 % more damage, and it infects |
| Belly | Nursery: Lurchers and Rambacks that follow her | | Nectar: 10 mass and 1000 energy a second. Great stomach: eats the wrecks around her |

## Creatures on land

Mass is for each one.

| Tech | Creature | Mass | What it does |
| --- | --- | --- | --- |
| T1 | Mote, 3 at a time | 12 | Scout. Leaves eyes behind that go on watching |
| T1 | Skitter, 3 at a time | 35 | Jumps on its prey and bites. The more of them, the harder |
| T1 | Slagtail, 3 at a time | 55 | Artillery that leaves the ground burning |
| T1 | Vaulter, 6 at a time | 24 | Anti-air. One leap, 180 damage, and it dies |
| T1 | Bristle, 2 at a time | 56 | Shoots from 18 away. Its quills stay in, and hurt more the more there are |
| T1 | Borer | 60 | Plants T1, eats wrecks |
| T2 | Lurcher | 255 | Circles its prey shooting, and jumps in to bite |
| T2 | Ramback | 430 | Tank. Its charge throws units aside and breaks buildings |
| T2 | Brazier | 260 | Ranged tank. Each shot makes the next one 12 % faster |
| T2 | Stinger | 190 | Missiles at 65: hornets that go for the next victim when theirs falls |
| T2 | Cinder Tick, 2 at a time | 150 | Living bomb that infects |
| T2 | Droner | 170 | Anti-air. A cloud of gnats that stays in the air |
| T2 | Shepherd | 260 | Heals everything around it |
| T2 | Veilcap | 260 | Hides its herd from sight |
| T2 | Elder Borer | 130 | Plants up to T2 |
| T3 | Mantle | 880 | Ambusher: disappears, jumps out and cuts |
| T3 | Kiln Weaver | 640 | Mortar that seeds fungus |
| T3 | Basilisk | 1650 | Its acid turns to stone |
| T3 | Impaler | 1200 | Heavy, 34 range. Throws bones that go through up to five, and its collar stops part of what comes from the front |
| T3 | Lancet | 760 | Sniper, 62 range. Marks its prey, so that the whole hive hurts it more. Lying down it reaches further and cannot be seen |
| T3 | Stormcoil | 640 | Anti-air. Rods stick to the planes and lightning jumps between them |
| T3 | Parasol | 720 | Walking shield: its cloud pays for the damage, up to 8500 |
| T3 | Princess | 2100 | Support commander. Plants everything, takes root, and has three slots with three improvements to choose from in each |
| T3 | Great Borer | 312 | Plants everything |
| T4 | The Warden | 23000 | Drills, a furnace, and burning rocks at up to 72: 950 damage each |
| T4 | Siegemaw | 24000 | Siege beast. Planted, its mortar reaches 120 and it takes 40 % less damage. Walking, it is an easy prey |
| T4 | Broodmother | 23000 | Gives birth as she fights, throws sacs that hatch at up to 64, heals the hive, eats wrecks |

![Two Wardens meet](faction_battle.jpg)

## Creatures in the air

They do not burn fuel. When they are hurt they go to a Roost.

| Tech | Creature | Mass | What it does |
| --- | --- | --- | --- |
| T1, T3 | Flit, 2 at a time, and Seer | 40, 190 | Scouts. Where they fall, their eye goes on seeing |
| T1 | Spitfly, 3 at a time | 40 | Fighter. It does not turn and come back: it stays behind its prey and spits |
| T1 | Smearwing | 90 | Bomber. A trail of acid that goes on burning |
| T1 | Cinderfly, 4 at a time | 28 | Throws itself at what is on the ground |
| T1, T2 | Podbearer, Great Podbearer | 120, 330 | Transports. If they are shot down, what they carry falls in pods and lives |
| T2 | Razorwing | 330 | Very fast fighter. It also comes down to bite, and heals |
| T2 | Drencher | 200 | Gunship. Stops on top and drenches the ground in acid |
| T2 | Broodrain | 340 | Bomber. Larvae that hold on and bite |
| T2 | Gannet | 250 | Torpedo bomber |
| T2 | Martyr | 270 | Throws itself: 1300 damage and a pool of acid |
| T2 | Puffer | 150 | Bursts among planes, with contagious dust |
| T3 | Urchin | 1200 | A turret that floats: slow, hard, and it shoots 60 away in every direction |
| T3 | Harrow | 1900 | One great bomb. What dies by it comes back on your side |
| T3 | Snatcher | 1500 | Lifts a unit and drops it on another one: 900 damage to both |
| T3 | Womb | 900 | Crashes on purpose, and four creatures come out |
| T4 | Vespiary | 26000 | A nest that floats. It breeds up to 28 wasps by itself, and they attack ground and air by themselves. If it falls, they go mad for 20 seconds |

![What flies](faction_air_v4.jpg)

## Creatures in the water

| Tech | Creature | Mass | What it does |
| --- | --- | --- | --- |
| T1 | Shoalback | 270 | Frigate. It heals those that swim near it |
| T1 | Needlefry, 3 at a time | 130 | Submarine. The more of them together, the faster they shoot |
| T1 | Stingbell, 2 at a time | 110 | Anti-air |
| T2 | Reefbreaker | 2250 | Destroyer. On a shore it takes root: 96 range, 25 % more damage and 30 % less taken. It crawls on land |
| T2 | Medusa | 2000 | Cruiser. Lightning that jumps from plane to plane, and burns tactical missiles |
| T2 | Remora | 900 | Submarine. It holds on to a ship, drinks from it and travels with it |
| T3 | Maelstrom | 9500 | 150 range. Where its breath falls it opens a whirlpool that drags ships |
| T3 | Atoll | 5000 | Its cloud pays for the damage of the fleet, up to 16000. Leeches for the planes |
| T3 | Strangler | 6500 | Takes hold of a ship and chews it, and lays eggs around that sink and burst |
| T3 | Abyssal | 9500 | Nuclear submarine. It carries the Great Spore and the worms of the Wormhole |
| T4 | Kraken | 28000 | It lives at the bottom. Up to seven arms come up, each beside a different ship. They can be cut off, and they grow back |

![What swims](faction_sea_v4.jpg)

## Buildings

| Tech | Building | What it does |
| --- | --- | --- |
| T1 to T3 | Brood Pit | The factory. It grows from one tech to the next |
| T1 to T3 | Brood Spire | Air factory. What it breeds leaves by the top |
| T1 to T3 | Spawning Reef | Naval factory. What it breeds leaves by the mouth of the reef |
| T1 to T3 | Taproot | Mass: 2, 6 and 18 a second. It upgrades too |
| T1, T2, T3 | Ember Gland, Cluster and Heart | Energy: 20, 500 and 2500 a second |
| T1 | Crop, Hearth | Mass and energy storage. They swell as they fill |
| T1 | Listener | Radar |
| T1 | Rib Wall | Wall |
| T1 | Spine | Turret against land. 83, 167 and 309 damage a second as it grows, and 21, 25 and 30 range |
| T1 | Barb | Turret against air, 36, 41 and 46 range |
| T2 | Spore Canopy | Shield. Shots go in, but its cloud pays for the damage, up to 9000 |
| T2 | Swatter | Catches tactical missiles, and eats them |
| T1 | Gas Maw | Hydrocarbon plant |
| T2, T3 | Rumen, Great Rumen | Mass out of energy, and they digest the wrecks around them for free |
| T2 | Tender | Station. Makes what grows and breeds near it go faster, and mends the hurt |
| T2 | Great Listener | Radar that hears whoever shoots. Grows out of the Listener |
| T3 | All-Seer | Omni. It can look at any place for a while |
| T2 | Mistcap | Stealth, and those who come into its mist hardly see |
| T3 | Great Canopy | A bigger Spore Canopy. Grows out of it |
| T1 | Roost | Heals what flies near it |
| T1 | Polyp | Live torpedoes, on the surface. It grows with what it kills |
| T2 | Roe Buoy | Depth charges: eggs that sink, and that no anti-torpedo defence stops |
| T3 | Coral Choir | On the bottom, very tall. Live torpedoes, and it sends back those of the enemy to whoever threw them |
| T1, T2 | Tide Ear, Great Tide Ear | Sonar. It hears whoever fights in the water |
| T2 | Nailer | Turret, 50 range. Spits bones, and holds what it hits to the ground for a moment |
| T3 | Gullet | Turret. Four tongues that drag units from 30 away into its mouth, and bile up to 44 |
| T2 | Choker | Flak. Its dust passes from one plane to the next |
| T3 | Leech Tree | Leeches that hold on to a plane until it falls |
| T2 | Acid Bladder | Artillery. Pools of acid that grow with each shell |
| T2 | Wormhole | Tactical missiles that go under the ground. Slow, and everybody sees the furrow, but antimissile turrets only get them when they come out |
| T3 | Sower | Artillery. Each shell opens into 30 seeds over a very large area |
| T3 | Great Spore | Nuclear missile. Leaves the land infected for two minutes |
| T3 | Slinger | Antinuke. Throws a beast at the missile, and gives you 900 mass |
| T3 | Royal Chamber | Where princesses are born |
| T4 | Broodhurler, 140000 mass | Breeds any creature on foot and throws it anywhere on the map |
| T4 | Usurper, 32000 mass | Takes units and buildings from 110 away. The puppets fight for you while the fungus eats them, and something hatches when they fall. If the Usurper dies, so do they |

![New creatures](faction_troops_v3.jpg)

![New buildings](faction_buildings_v3.jpg)

## A film

With your queen selected, the button **MEMORY** over her abilities plays the first film of the
faction, *The Long War*. It is a pilot of what a campaign could have.

## Not yet

- AIs cannot play the faction. If one gets it, it plays another instead. They do fight against it.
- It has not been tested on the regular FAF client.
- T1 on land has been balanced over many games between bots. The rest, only in fights against
  what the other factions have for the same mass: tell me what you find in an
  [issue](https://github.com/bayopello/Deep-Core-FAF/issues).

![The faction](the_chthon.jpg)
