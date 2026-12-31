-- What each creature of the Chthon is for, what it does by itself and what it can
-- be told to do. The unit scripts take their numbers from here and the panel
-- (lua/ui/chthonpanel.lua) explains them with these words, so they always agree:
-- a {name} in a text is replaced by that field.
--
-- Abilities:
--   target    nil: used on the spot; or 'ground', 'enemy', 'wreck': the player clicks one
--   cooldown  seconds until it can be used again
--   one       with several selected, only one of them does it each time
--   auto      when it does it by itself, in words (automatic is how they all start,
--             but the ones with manual = true)

PLANTING = 2                 -- seconds a seed takes to be in the ground
FLEETING = 90                  -- seconds that what was not bred to last has, away from the mycelium
-- On mycelium: how much health it gives back each second (share % and plus, up to most),
-- how much faster a pit breeds, and the seconds a building takes to spread it.
MYCELIUM = { share = 0.6, plus = 1, most = 25, breed = 25, spread = 60 }

-- Hers in all her forms.
local RAIN = { id = 'SporeRain', name = 'Spore rain', target = 'ground', cooldown = 150, radius = 6, manual = true,
    text = '{pods} pods fall where you say, if somebody of yours can see the place. Each one hurts what is under it and brings {young} Skitters, and leaves mycelium for {seconds} seconds. Away from mycelium they only live {life} seconds.',
    auto = 'On the largest group of enemies that comes within {near} of her.', pods = 3, young = 2, seconds = 60, damage = 120, blast = 2, life = 90, near = 40, crowd = 4 }
local VOLATILE = { id = 'Death', name = 'Volatile', text = 'If she dies, everything around her dies with her, like any commander.' }
-- The hunger of the Borers: `young`, what is born and the mass each one takes, in turn.
local function devour(bite, sight, behind, text, young)
    return { id = 'Devour', name = 'Devour', target = 'wreck', range = 2.8, text = 'Eats a wreck, {bite} mass a second. ' .. text, auto = 'With no orders, it looks for wrecks within {sight}.', bite = bite, sight = sight, behind = behind, young = young }
end
local SEEDS = { id = 'Seeds', name = 'Seeds', text = 'What it plants grows by itself, but slowly: much faster with its help. With more orders waiting it plants and moves on, and with none it helps whatever is growing close by.' }

Brood = {
    chl0101 = {
        name = 'Skitter',
        role = 'Swarm. Fast, cheap and weak: dangerous only in a crowd.',
        passives = {
            { id = 'Spring', name = 'Pounce', text = 'Every 6 seconds it jumps on an enemy up to 8 away and lands biting. Not while it is told to go somewhere.' },
            { id = 'Pack', name = 'Pack', text = 'Every other Skitter within {radius} makes its bite {share} % stronger, up to {most} of them.', radius = 5, share = 7, most = 8 },
        },
    },
    chl0001 = {
        name = 'The Regent',
        role = 'Queen of the hive and its commander. She plants buildings that then grow by themselves, and fights with scythes up close and thorns from afar.',
        abilities = {
            RAIN,
        },
        passives = {
            { id = 'Chrysalis', name = 'Chrysalis', text = 'In her improvements she can shut herself in a cocoon and come out as one of three, for good: the Hunter, the Mother or the Plague. Meanwhile she cannot move or fight, and takes half the damage. Each form has improvements of its own.' },
            VOLATILE,
        },
    },
    chl0002 = {
        name = 'The Hunter',
        role = 'The queen that chose to hunt: fast, hard, and four scythes. She plants what is of T2.',
        abilities = {
            { id = 'Pounce', name = 'Leap', target = 'ground', range = 30, cooldown = 18, radius = 4.5, damage = 700, near = 9,
              text = 'Leaps up to {range} away and falls on it: {damage} damage to all within {radius}, and light units are thrown back.',
              auto = 'On the most valuable enemy unit within reach, unless she is told to move.' },
            RAIN,
        },
        passives = { VOLATILE },
    },
    chl0003 = {
        name = 'The Mother',
        role = 'The queen that chose to breed: plants three times as fast, what is of T2 too, and is never alone.',
        abilities = {
            { id = 'Litter', name = 'Litter', cooldown = 40, young = 6, what = 'chl0101', life = 90, near = 30, crowd = 3,
              text = 'Gives birth to {young} Skitters at once. Away from mycelium they only live {life} seconds.', auto = 'With {crowd} enemies within {near} of her.' },
            RAIN,
        },
        passives = {
            { id = 'Court', name = 'Royal presence', text = 'The Chthon within {radius} of her, allies too, do {share} % more damage.', radius = 20, share = 15 },
            { id = 'Cradle', name = 'Cradle', text = 'Every {every} seconds a Skitter is born and stays to guard her, up to {most}.', every = 14, most = 10, what = 'chl0101' },
            VOLATILE,
        },
    },
    chl0004 = {
        name = 'The Plague',
        role = 'The queen that chose to spread: two cannons for arms, and what they touch falls ill. She plants what is of T2.',
        infects = true,
        abilities = {
            { id = 'Blight', name = 'Blight', target = 'ground', range = 46, cooldown = 35, radius = 7, shells = 8, seconds = 28, damage = 26, crowd = 4,
              text = '{shells} shells full of spores: fungus and mycelium cover {radius} around that place for {seconds} seconds. It infects and hurts enemies, and heals the Chthon on it.',
              auto = 'Where {crowd} enemies stand together.' },
            RAIN,
        },
        passives = {
            { id = 'Trail', name = 'Creeping ground', text = 'Mycelium grows wherever she goes, and stays {seconds} seconds.', radius = 6, seconds = 90 },
            VOLATILE,
        },
    },
    chl0102 = {
        name = 'Mote',
        role = 'Scout. An eye on legs.',
        passives = {
            { id = 'Eyes', name = 'Little eyes', text = 'Every {step} steps it leaves an eye that sees {radius} around for {seconds} seconds.', step = 6, radius = 14, seconds = 5 },
        },
    },
    chl0104 = {
        name = 'Vaulter',
        role = 'Anti-air. They come six at a time and each one is a shell: keep them among the others.',
        passives = {
            { id = 'Leap', name = 'One leap, one life', text = 'Jumps at aircraft up to {range} away, bites with all it has, and dies. A litter shares out its prey. If somebody else gets it first, it comes back down.', range = 28 },
        },
    },
    chb0101 = {
        name = 'Brood Pit',
        role = 'Land factory. The creatures of T1 come out in litters. It can grow into the T2 and the T3 pit.',
        passives = {
            { id = 'Nest', name = 'Warm nest', text = 'A minute after it is ready, when its mycelium has spread, it breeds {breed} % faster.', breed = MYCELIUM.breed },
        },
    },
    chb0201 = {
        name = 'Deep Brood Pit',
        role = 'Land factory of T2: the Borer that plants T2, the great beasts and the ones that help. It can grow once more.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb0301 = {
        name = 'Open Brood Pit',
        role = 'Land factory of T3, open for good: everything on foot that the hive has, but the great ones.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb4202 = {
        name = 'Spore Canopy',
        role = 'The shield of the hive. It stops nothing: it suffers for the others. It can grow into the Great Canopy.',
        passives = {
            { id = 'Cloud', name = 'Living cloud', text = 'What is within {radius}, allies too, is not hurt by shots from outside: the cloud pays, up to {cloud} damage, and grows {grows} a second when it is left in peace. Something that hits many at once makes it pay for each. With nothing left it wilts, and needs {rest} seconds to come back.',
              radius = 13, cloud = 9000, grows = 130, rest = 22 },
        },
    },
    chb4201 = {
        name = 'Swatter',
        role = 'Against tactical missiles.',
        passives = { { id = 'Catch', name = 'Snatch', text = 'Catches one missile every second and a half, up to 34 away, and eats it: {mass} mass for you.', mass = 12 } },
    },
    chb2101 = {
        name = 'Spine',
        role = 'Turret against land units: one heavy thorn at a time. Young, it is worth half of a T1 turret; grown, almost two.',
        passives = {
            { id = 'Growth', name = 'Growth', text = 'Grows with what it kills: at {second} mass, range {r2} and {d2} times the damage; at {third}, range {r3} and {d3} times.',
              second = 150, third = 500, r2 = 25, r3 = 30, d2 = 2, d3 = 3.7,
              stages = { { range = 21, health = 950, damage = 1, size = 0.62, show = { 'Thorn5' } }, { range = 25, health = 1700, damage = 2, size = 0.80, show = { 'Thorn2', 'Thorn4' } },
                         { range = 30, health = 2900, damage = 3.7, size = 1, show = { 'Thorn1', 'Thorn3', 'Meals' } } } },
        },
    },
    chb2104 = {
        name = 'Barb',
        role = 'Turret against aircraft.',
        passives = {
            { id = 'Growth', name = 'Growth', text = 'Grows with what it kills: at {second} mass, range {r2} and {d2} times the damage; at {third}, range {r3} and {d3} times.',
              second = 120, third = 400, r2 = 41, r3 = 46, d2 = 1.6, d3 = 2.5,
              stages = { { range = 36, health = 700, damage = 1, size = 0.66, show = {} }, { range = 41, health = 1200, damage = 1.6, size = 0.82, show = {} }, { range = 46, health = 2000, damage = 2.5, size = 1, show = {} } } },
        },
    },
    chl0103 = {
        name = 'Slagtail',
        role = 'Light artillery. Stands behind the swarm and throws slag over it.',
        passives = {
            { id = 'Slag', name = 'Molten slag', text = 'Each shot leaves the ground burning for 3 seconds. Keep moving.' },
        },
    },
    chl0105 = {
        name = 'Borer',
        role = 'Plants the buildings, which then grow by themselves, and turns wrecks into more creatures.',
        passives = {
            SEEDS,
        },
        abilities = { devour(13, 36, 1.6, 'For every 42 mass a Skitter is born, and every third time a Slagtail, for 66.', { { 'chl0101', 42 }, { 'chl0101', 42 }, { 'chl0103', 66 } }) },
    },
    chl0208 = {
        name = 'Elder Borer',
        role = 'Plants what is of T1 and T2, and eats faster.',
        passives = { SEEDS },
        abilities = { devour(28, 40, 2, 'For every 275 mass a Lurcher is born, and in between Skitters, for 42.', { { 'chl0101', 42 }, { 'chl0101', 42 }, { 'chl0201', 275 } }) },
    },
    chl0309 = {
        name = 'Great Borer',
        role = 'Plants all that the hive has, the great ones too, and eats as much as an army.',
        passives = { SEEDS },
        abilities = { devour(60, 44, 2.6, 'For every 460 mass a Ramback is born, and in between Lurchers, for 275.', { { 'chl0201', 275 }, { 'chl0201', 275 }, { 'chl0202', 460 } }) },
    },
    chl0204 = {
        name = 'Droner',
        role = 'Anti-air of T2. An ox that carries a hive.',
        passives = {
            { id = 'Gnats', name = 'Gnats', text = 'Its flies burst on the aircraft and stay there: for 4 seconds, whatever flies within 4 of that place gets hurt. Two clouds hurt twice as much; more, no.' },
        },
    },
    chl0201 = {
        name = 'Lurcher',
        role = 'Hunting beast. Very fast: catches what runs, and avoids what stands.',
        abilities = {
            { id = 'Hunt', name = 'Hunt', target = 'enemy',
              text = 'Runs circles around its prey, shooting quills at ground and air, and goes in for a bite every {pass} turns, until it is dead.',
              auto = 'Hunts whatever it is shooting at, unless it is told to move.', pass = 4, ring = 6.5 },
        },
        passives = {
            { id = 'Spring', name = 'Pounce', text = 'Every 6 seconds it jumps on an enemy up to 10 away and bites.' },
            { id = 'Feast', name = 'Feast', text = 'Each kill heals it {heal} % and for {seconds} seconds makes it {speed} % faster and {fury} % stronger.', heal = 18, seconds = 6, speed = 30, fury = 35 },
        },
    },
    chl0202 = {
        name = 'Ramback',
        role = 'Tank. Opens the way: breaks walls and throws light units aside.',
        abilities = {
            { id = 'Charge', name = 'Charge', target = 'ground', range = 24, cooldown = 9,
              text = 'Runs in a straight line, up to {range} away: {damage} damage to all it meets, {double} to buildings. Light units are thrown {throw} away; buildings, commanders and experimentals stop it.',
              auto = 'Charges at enemies between {near} and {range} away, if there is a clear way.',
              near = 6, damage = 440, double = 880, throw = 6, wall = 2, speed = 1.15, past = 4, longest = 4 },
        },
        passives = {
            { id = 'Plates', name = 'Armoured front', text = 'Takes {share} % less damage from the front. Hit it from the sides or from behind.', share = 30 },
        },
    },
    chl0203 = {
        name = 'Cinder Tick',
        infects = true,
        role = 'Living bomb. One use: into a crowd or against a wall.',
        abilities = {
            { id = 'Burst', name = 'Burst',
              text = 'Bursts half a second later: 1000 damage within 3.6. What it hits is infected for {infect} seconds, and it leaves infectious fungus for {fungus}.',
              auto = 'Bursts when it reaches an enemy. On manual it waits for your order.', infect = 6, fungus = 12, fuse = 0.55 },
        },
        passives = {
            { id = 'Shot', name = 'Unstable', text = 'Shot down before that, it still does {share} % of the damage. Kill it far away.', share = 50 },
        },
    },
    chl0206 = {
        name = 'Shepherd',
        role = 'Mender. Keeps the others alive: a field instead of a shield.',
        abilities = {
            { id = 'Bloom', name = 'Bloom', cooldown = 45, one = true,
              text = 'Heals everything of its side within {radius} by {heal} % of its health at once, and cures infection and stone.',
              auto = 'When {hurt} units around it are below half their health.', radius = 16, heal = 15, hurt = 3 },
        },
        passives = {
            { id = 'Field', name = 'Regeneration field', text = 'Heals units and buildings within {radius}, allies too: {share} % of their health and {plus} more every second, up to {most}. Two fields do not add up.', radius = 16, share = 1.6, plus = 4, most = 130 },
        },
    },
    chl0207 = {
        name = 'Veilcap',
        role = 'Walking grove. Brings an army close without being seen.',
        abilities = {
            { id = 'Fog', name = 'Thick fog', cooldown = 45, one = true,
              text = 'For {seconds} seconds, its herd stays cloaked even while it fights. Radar still finds it.',
              auto = 'When {fighting} units of its herd are fighting.', seconds = 7, fighting = 4 },
        },
        passives = {
            { id = 'Veil', name = 'Veil of spores', text = 'Cloaks land units within {radius}, allies too, until {calm} seconds after they fight or are hit. Nobody can see them, but radar finds them. Not commanders or experimentals.', radius = 15, calm = 4 },
        },
    },
    chl0303 = {
        name = 'Mantle',
        role = 'Elite ambusher. Leave it on a path, and let them come.',
        abilities = {
            { id = 'Ambush', name = 'Ambush', cooldown = 1,
              text = 'Folds up under its cloak: nobody can see it or shoot at it, except a commander close by or an omni sensor. Use it again to jump out at the closest enemy within {leap}, {speed} % faster; the first cut does {first} times the damage.',
              auto = 'Hides after {patience} seconds standing still, and jumps out at what comes within {startle} or hurts it. On manual it stays hidden until you say.',
              patience = 2.5, startle = 9, leap = 15, first = 2.6, speed = 80 },
        },
        passives = { { id = 'Spring', name = 'Pounce', text = 'Every 7 seconds it jumps on an enemy up to 13 away and cuts.' } },
    },
    chl0304 = {
        name = 'Kiln Weaver',
        infects = true,
        role = 'Heavy artillery. Prepares the ground the others fight on.',
        abilities = {
            { id = 'Seed', name = 'Seed', target = 'ground', range = 42, cooldown = 25, one = true,
              text = 'Shells full of spores: fungus covers {radius} around that place for {seconds} seconds. It infects and hurts enemies, and heals the Chthon on it.',
              auto = 'Where {crowd} enemies stand together.', radius = 5.5, seconds = 25, damage = 16, crowd = 4 },
        },
        passives = {
            { id = 'Spores', name = 'Living shells', text = 'Its shells infect what they hit, and half of them leave a patch of fungus.' },
        },
    },
    chl0305 = {
        name = 'Basilisk',
        infects = true,
        role = 'Elite spitter. Stops the strongest enemy, and then eats it.',
        abilities = {
            { id = 'Petrify', name = 'Petrify', target = 'enemy', range = 29, cooldown = 25, one = true,
              text = 'Turns a land unit to stone for {seconds} seconds and infects it. Commanders are only slowed; experimentals resist it.',
              auto = 'On the most valuable enemy in range.', seconds = 4, infect = 12 },
        },
        passives = {
            { id = 'Acid', name = 'Acid', text = 'Its spit slows a little more with every hit and infects. The fifth dose turns the victim to stone for 2.5 seconds.' },
            { id = 'Jaws', name = 'Finish', text = 'Its bite does double damage to what is slowed or petrified.' },
        },
    },
    chl0401 = {
        name = 'The Warden',
        role = 'The ram of the hive: drills for what is close, fire for what is not, and burning rock for what thinks it is safe.',
        abilities = {
            { id = 'Roar', name = 'Roar', cooldown = 45,
              text = 'For {seconds} seconds the Chthon within {radius} are {share} % faster and stronger, and nothing within {stagger} of it can move for a moment.',
              auto = 'At 75, 50 and 25 % of its health.', radius = 42, seconds = 10, share = 30, stagger = 13 },
        },
        passives = {
            { id = 'Shell', name = 'Armoured front', text = 'Takes {share} % less damage from the front.', share = 35 },
            { id = 'Meteors', name = 'Burning rock', text = 'Every 8 seconds, three rocks at what is up to 72 away: 950 damage each, and the ground burns.' },
        },
    },
    chl0402 = {
        name = 'Broodmother',
        role = 'A nursery on legs. Keep her behind the others: they will not stop coming.',
        infects = true,
        abilities = {
            { id = 'GreatLitter', name = 'Great litter', cooldown = 50, near = 40, crowd = 4, first = { 'chl0202', 3 }, second = { 'chl0201', 3 },
              text = 'Gives birth to 3 Rambacks and 3 Lurchers at once.', auto = 'With {crowd} enemies within {near} of her.' },
        },
        passives = {
            { id = 'Sacs', name = 'Birth sacs', text = 'Three at a time, up to 64 away: 800 damage each. They leave infectious fungus, and {young} Skitters hatch from each one, that live {life} seconds.', young = 2, life = 45 },
            { id = 'Nursery', name = 'Nursery', text = 'With enemies within {near}, she gives birth every {every} seconds, up to {most} at a time.', near = 70, every = 14, most = 26 },
            { id = 'Lamps', name = 'Healing lamps', text = 'Heals units and buildings within {radius}, allies too: {share} % of their health and {plus} more every second, up to {most}. It does not add up with a Shepherd.', radius = 24, share = 1.8, plus = 6, most = 220 },
            { id = 'Mill', name = 'Mill', text = 'When she is hurt she grinds the wrecks within {reach}, {bite} mass a second, and each one gives her {heals} health.', reach = 11, bite = 70, heals = 7 },
        },
    },
    -- the third version: what shoots from afar, and the rest of what the others have
    chl0106 = {
        name = 'Bristle',
        role = 'Porcupine. The first that shoots from afar: keep it behind the Skitters.',
        abilities = {
            { id = 'Bristle', name = 'Bristle', cooldown = 14, radius = 4.5, damage = 45, crowd = 2,
              text = 'Throws all its quills at once: {damage} damage to every enemy on the ground within {radius}.', auto = 'With {crowd} enemies on top of it.' },
        },
    },
    chl0205 = {
        name = 'Brazier',
        role = 'Tank that shoots. It is not in a hurry: the longer the fight, the better it gets.',
        passives = {
            { id = 'Heat', name = 'White heat', text = 'Each shot makes the next one {share} % faster, up to {most} times. After {cool} seconds without shooting it cools down.', share = 12, most = 6, cool = 3 },
        },
    },
    chl0209 = {
        name = 'Stinger',
        role = 'Missiles from very far, against buildings and whatever stays still. Antimissile turrets can shoot them down.',
        passives = {
            { id = 'Sting', name = 'None is wasted', text = 'Each hornet holds on to its victim and bites {bites} times. If the victim falls before that, the hornet goes for the next one within {reach}, with the bites it has left.', bites = 4, reach = 11 },
        },
    },
    chl0306 = {
        name = 'Impaler',
        role = 'Assault from afar: slow, hard, and worth a lot against enemies in a line.',
        passives = {
            { id = 'Pierce', name = 'Through and through', text = 'Its bones come out of whoever they hit and go on: up to {most} in a row, each one with {less} % less damage. Shields stop them.', most = 5, less = 25, range = 48 },
            { id = 'Collar', name = 'Bone collar', text = 'Takes {share} % less damage from the front.', share = 25 },
        },
    },
    chl0307 = {
        name = 'Lancet',
        role = 'Sniper. Very fragile: several of them on one enemy are worth much more than one on each.',
        abilities = {
            { id = 'Dart', name = 'Dart', target = 'enemy', range = 72, cooldown = 30, one = true, damage = 1400, seconds = 3, worth = 400,
              text = 'Takes aim for a second and shoots further than usual: {damage} damage, and the victim cannot move for {seconds} seconds. Commanders and experimentals are only slowed.',
              auto = 'On the most valuable enemy in sight, if it is worth {worth} mass or more.' },
        },
        passives = {
            { id = 'Mark', name = 'Marked prey', text = 'What it hits is seen by all of you for {seconds} seconds, and every needle of any Lancet does {more} % more damage to it than the one before, up to {most} times.', seconds = 12, more = 20, most = 4 },
            { id = 'Low', name = 'Lying in wait', text = 'After {patience} seconds standing still it lies down: it reaches {more} further and nobody sees it, except for {seconds} seconds after each shot. Radar finds it.', patience = 4, more = 6, seconds = 4 },
        },
    },
    chl0308 = {
        name = 'Stormcoil',
        role = 'Anti-air of T3, best against many planes together. On the ground it only defends itself.',
        passives = {
            { id = 'Storm', name = 'Rods and lightning', text = 'Its rods stick to planes for {rod} seconds. Its lightning jumps from one plane to the next, up to {jumps} more: all of it if they have a rod, up to {far} away, and {weak} % of it if they do not, up to {near}.', rod = 8, jumps = 4, near = 8, far = 18, weak = 40 },
        },
    },
    chl0310 = {
        name = 'Parasol',
        role = 'The shield of the hive, on legs. It uses 175 energy a second.',
        passives = {
            { id = 'Cloud', name = 'Living cloud', text = 'What is within {radius}, allies too, is not hurt by shots from outside: the cloud pays, up to {cloud} damage, and grows {grows} a second in peace. With nothing left it wilts, and needs {rest} seconds to come back.', radius = 10, cloud = 8500, grows = 130, rest = 20 },
        },
    },
    chl0301 = {
        name = 'Princess',
        role = 'A small queen: plants all that the hive has, and fights as well as she plants. Give her improvements.',
        abilities = {
            { id = 'Flight', name = 'Flight', target = 'ground', cooldown = 45, range = 110, damage = 500, radius = 5, manual = true, needs = 'Wings',
              text = 'Flies up to {range} away, over whatever there is in between, and lands on whoever is there: {damage} damage. With the improvement Wings.' },
            { id = 'Leap', name = 'Leap', target = 'enemy', cooldown = 11, range = 32, damage = 700, radius = 4, needs = 'Leaping',
              text = 'Falls on an enemy up to {range} away: {damage} damage around, and leaves them dazed. By itself, on what is worth it. With the improvement Steel tendons.' },
            { id = 'Root', name = 'Take root', cooldown = 4, radius = 20, faster = 1.75, heals = 3, manual = true,
              text = 'Settles where she is: mycelium grows {radius} around her, she plants and helps 75 % faster and heals {heals} times as fast. Use it again, or send her somewhere, to get her up.' },
        },
        passives = {
            { id = 'Court', name = 'Royal blood', text = 'The Chthon within {radius} of her do {share} % more damage. It does not add up with another princess or with the Mother.', radius = 16, share = 10 },
        },
    },
    chl0403 = {
        name = 'Siegemaw',
        role = 'Siege beast. Walking it is an easy prey; planted, it takes a base apart from 120 away.',
        abilities = {
            { id = 'Plant', name = 'Plant', cooldown = 3, seconds = 2.8, patience = 25,
              text = 'Digs its claws in and raises the mortar: only like that does it shoot far, three shells every 5.6 seconds. Use it again to get up. It takes {seconds} seconds.',
              auto = 'When there is something to shoot at and it is not told to move. It gets up when you send it somewhere, or when there is nothing left.' },
        },
        passives = {
            { id = 'Bulwark', name = 'Bulwark', text = 'Planted, it takes {share} % less damage.', share = 40 },
        },
    },
    chb1102 = {
        name = 'Gas Maw',
        role = 'Power plant on a hydrocarbon vent. Its mycelium reaches 14, more than twice as far as that of the others.',
    },
    chb1104 = {
        name = 'Rumen',
        role = 'Makes mass out of energy.',
        passives = { { id = 'Digest', name = 'Digestion', text = 'Dissolves the wrecks within {radius}, {bite} mass a second, for free.', radius = 14, bite = 4 } },
    },
    chb1303 = {
        name = 'Great Rumen',
        role = 'Makes a lot of mass out of a lot of energy.',
        passives = { { id = 'Digest', name = 'Digestion', text = 'Dissolves the wrecks within {radius}, {bite} mass a second, for free.', radius = 26, bite = 18 } },
    },
    chb0104 = {
        name = 'Tender',
        role = 'Station. By itself it helps what grows and what breeds within its reach, the closest first.',
        passives = { { id = 'Mend', name = 'Mending', text = 'Also mends up to {most} hurt Chthon at a time, units and buildings, within {radius}: {heal} health a second each.', radius = 18, most = 3, heal = 35 } },
    },
    chb2301 = {
        name = 'Nailer',
        role = 'Turret of T2 against land units, with a long range.',
        passives = { { id = 'Nails', name = 'Nailed down', text = 'What it hits cannot move for {seconds} seconds, or {big} if it is of T3. Not commanders or experimentals.', seconds = 1.2, big = 0.5 } },
    },
    chb2306 = {
        name = 'Gullet',
        role = 'Turret of T3. Nothing gets past it on foot, but it can be shot from further away.',
        passives = {
            { id = 'Tongues', name = 'Tongues', text = 'Up to {count} at a time: they grab land units within {radius}, bring them to the mouth and grind them, {chew} damage a second. Each one it eats gives you {mass} % of its mass and heals it. Not commanders or experimentals; what lasts more than {most} seconds is thrown back out.',
              count = 4, radius = 30, speed = 14, chew = 350, most = 10, mass = 25, heals = 12 },
        },
    },
    chb2303 = {
        name = 'Acid Bladder',
        role = 'Artillery of T2 against buildings and whatever does not move.',
        passives = { { id = 'Mire', name = 'Standing acid', text = 'Its acid stays {seconds} seconds and does {damage} damage a second to all that is in it. Every shell that falls on a pool makes it wider, from 4 to 8.', seconds = 20, damage = 70 } },
    },
    chb2108 = {
        name = 'Wormhole',
        role = 'Tactical missiles. Load it, and choose a target up to 256 away.',
        passives = { { id = 'Tunnel', name = 'Under the ground', text = 'The worm goes under the ground, at {speed} a second, and everybody sees the furrow it leaves. Antimissile turrets can only shoot it in the {air} seconds between coming out and falling on its target: 6000 damage.', speed = 9, jump = 12, air = 2.2 } },
    },
    chb2302 = {
        name = 'Sower',
        role = 'Artillery of T3. It does not aim well, and does not need to.',
        passives = { { id = 'Sow', name = 'Sowing', text = 'Each shell opens in the air into {seeds} seeds that cover {radius} around: 260 damage each, and some leave acid.', seeds = 30, radius = 26, before = 1.6 } },
    },
    chb2305 = {
        name = 'Great Spore',
        infects = true,
        role = 'Nuclear missile. It does less than others when it lands, and much more afterwards.',
        passives = { { id = 'Plague', name = 'Plague', text = '{damage} damage within {radius}, none to yours. What is left standing falls ill, and for {seconds} seconds the land is yours: it burns enemies {burn} health a second, heals the Chthon, and beasts come out of it.',
              damage = 16000, edge = 500, radius = 30, seconds = 120, burn = 110, infect = 40, harsh = 3, lasts = 180, life = 120, young = { 'chl0202', 'chl0201', 'chl0201', 'chl0202', 'chl0201', 'chl0201', 'chl0205', 'chl0205' } } },
    },
    chb2204 = {
        name = 'Choker',
        role = 'Turret of T2 against groups of planes.',
        passives = { { id = 'Dust', name = 'Contagious dust', text = 'Bursts within {radius}. What breathes its dust goes on choking for {seconds} seconds, {damage} damage a second, and passes it to the planes within {near}.', radius = 4, seconds = 6, damage = 40, near = 3.5 } },
    },
    chb2304 = {
        name = 'Leech Tree',
        role = 'Turret of T3 against planes.',
        passives = { { id = 'Hold', name = 'They hold on', text = 'Each leech bites {bites} times, {damage} damage each, and slows the plane by {slow} %, up to half. If the plane falls, it jumps to another one within {reach}.', bites = 6, damage = 32, slow = 10, reach = 12 } },
    },
    chb4302 = {
        name = 'Slinger',
        role = 'Against nuclear missiles. Load it: each beast stops one, up to 90 away.',
        passives = { { id = 'Feast', name = 'Feast', text = 'The beast eats the missile: {mass} mass for you.', mass = 900 } },
    },
    chb3201 = {
        name = 'Great Listener',
        role = 'Radar of T2. It can grow into the All-Seer.',
        passives = { { id = 'Hear', name = 'Fine hearing', text = 'Enemies that are shooting within its range are seen for a moment, up to {most} at a time.', every = 3, most = 6, sees = 5, seconds = 3.5 } },
    },
    chb3104 = {
        name = 'All-Seer',
        role = 'Omni sensor: nothing hides from it within 200.',
        abilities = {
            { id = 'Gaze', name = 'Gaze', target = 'ground', cooldown = 45, radius = 26, seconds = 15, energy = 8000, manual = true,
              text = 'Looks at any place on the map: you see {radius} around it for {seconds} seconds. It costs {energy} energy, and whoever is there sees the eye.' },
        },
    },
    chb4203 = {
        name = 'Mistcap',
        role = 'Hides what is within 28 from radar.',
        passives = { { id = 'Mist', name = 'Blinding mist', text = 'Enemy land units in the mist only see {sees} around them. Not experimentals.', sees = 9 } },
    },
    chb4301 = {
        name = 'Great Canopy',
        role = 'The Spore Canopy, grown. The same cloud, and much more of it.',
        passives = { { id = 'Cloud', name = 'Living cloud', text = 'What is within {radius}, allies too, is not hurt by shots from outside: the cloud pays, up to {cloud} damage, and grows {grows} a second when it is left in peace. With nothing left it wilts, and needs {rest} seconds to come back.', radius = 22, cloud = 20000, grows = 170, rest = 28 } },
    },
    chb0304 = {
        name = 'Royal Chamber',
        role = 'Breeds princesses.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb2401 = {
        name = 'Broodhurler',
        role = 'A pit that breeds every creature on foot and throws it anywhere on the map. Its rally point is where they fall.',
        abilities = {
            { id = 'Volley', name = 'Volley', target = 'ground', most = 12, spread = 9, blast = 4, damage = 250,
              text = 'Throws there all the litters it has waiting, and the next ones too. Each pod does {damage} damage to what it falls on. A shield breaks the pods: what is inside comes out in front of it, with half its health.',
              auto = 'Throws each litter as soon as it is ready. On manual it keeps up to {most} for you to throw together.' },
        },
    },
    chb2402 = {
        name = 'Usurper',
        role = 'Takes the units and buildings of the enemy. It uses 1500 energy a second.',
        abilities = {
            { id = 'Usurp', name = 'Usurp', target = 'enemy', range = 110, cooldown = 4, seconds = 1.8,
              text = 'Calls one unit or building up to {range} away, and in {seconds} seconds it is yours. Not commanders, experimentals or what costs more than 8000 mass.', auto = 'The most valuable enemy in range, every {cooldown} seconds.' },
        },
        passives = {
            { id = 'Puppets', name = 'Puppets', text = 'What it takes fights for you while the fungus eats it, {share} % of its health a second. When it falls, a creature of about its worth hatches from it. Up to {most} at a time; if the Usurper dies, they all fall and nothing hatches.', share = 0.9, most = 24, mass = 8000, life = 120 },
        },
    },
    -- the fourth version: what flies
    cha0101 = {
        name = 'Flit',
        role = 'Scout. An eye with wings.',
        passives = { { id = 'Eye', name = 'It goes on seeing', text = 'Where it falls, its eye sees {radius} around for {seconds} seconds.', radius = 18, seconds = 25 } },
    },
    cha0302 = {
        name = 'Seer',
        role = 'Spy. A Flit that grew old: very fast, and it sees what hides close to it.',
        passives = { { id = 'Eye', name = 'It goes on seeing', text = 'Where it falls, its eye sees {radius} around for {seconds} seconds.', radius = 34, seconds = 60 } },
    },
    cha0102 = {
        name = 'Spitfly',
        role = 'Fighter. It does not turn and come back like the others: it stays behind its prey and spits without stopping. They come in threes.',
    },
    cha0103 = {
        name = 'Smearwing',
        role = 'Bomber. Send it along a line, not across.',
        passives = { { id = 'Trail', name = 'Trail of acid', text = 'Six drops in a row that go on burning the ground for 5 seconds.' } },
    },
    cha0105 = {
        name = 'Cinderfly',
        role = 'Four living shots against what is on the ground. Fast to breed, and made to be spent.',
        abilities = { { id = 'Dive', name = 'Dive', target = 'enemy', manual = true, text = 'Throws itself at whoever you say. It also does it when it attacks, patrols or guards somebody.', auto = 'Also when it has no orders, at anything that comes near. It starts switched off.' } },
        passives = { { id = 'Next', name = 'None is wasted', text = 'If its prey dies on the way, it goes for the next one.' } },
    },
    cha0206 = {
        name = 'Martyr',
        role = 'The missile of the hive: 1300 damage, once. Antimissile turrets do nothing to it; anti-air does.',
        abilities = { { id = 'Dive', name = 'Dive', target = 'enemy', manual = true, text = 'Throws itself at whoever you say. It also does it when it attacks, patrols or guards somebody.', auto = 'Also when it has no orders, at anything that comes near. It starts switched off.' } },
        passives = { { id = 'Pool', name = 'What is left of it', text = 'A pool of acid that burns for 10 seconds, 50 damage each.' } },
    },
    cha0207 = {
        name = 'Puffer',
        role = 'It flies into the middle of the planes and bursts: 320 damage to all within 4.',
        abilities = { { id = 'Dive', name = 'Dive', target = 'enemy', manual = true, text = 'Throws itself at whoever you say. It also does it when it attacks, patrols or guards somebody.', auto = 'Also when it has no orders, at any plane that comes near. It starts switched off.' } },
        passives = { { id = 'Dust', name = 'Contagious dust', text = 'What breathes its dust goes on choking for {seconds} seconds, and passes it to the planes beside it.', radius = 4.5, seconds = 6 } },
    },
    cha0306 = {
        name = 'Womb',
        role = 'It crashes on purpose: 1600 damage, and an attack from inside.',
        abilities = { { id = 'Dive', name = 'Dive', target = 'enemy', manual = true, text = 'Throws itself at whoever you say. It also does it when it attacks, patrols or guards somebody.', auto = 'Also when it has no orders, at anything that comes near. It starts switched off.' } },
        passives = { { id = 'Litter', name = 'What it had inside', text = 'Two Lurchers and two Braziers come out fighting, and live {life} seconds. On the water, Needlefry. A shield stops them.', life = 120, young = { 'chl0201', 'chl0205', 'chl0201', 'chl0205' }, wet = { 'chs0104', 'chs0104', 'chs0104', 'chs0104' } } },
    },
    cha0107 = {
        name = 'Podbearer',
        role = 'Transport. It carries up to six small ones.',
        passives = { { id = 'Pods', name = 'Living pods', text = 'If it is shot down, what it carries falls in its pods and gets out alive, with {hurt} % less health.', hurt = 25 } },
    },
    cha0208 = {
        name = 'Great Podbearer',
        role = 'Transport of T2, with much more room.',
        passives = { { id = 'Pods', name = 'Living pods', text = 'If it is shot down, what it carries falls in its pods and gets out alive, with {hurt} % less health.', hurt = 25 } },
    },
    cha0202 = {
        name = 'Razorwing',
        role = 'Fighter of T2. The fastest thing the hive has, and thin as paper.',
        passives = { { id = 'Rake', name = 'Rake', text = 'It comes down on ground units, bites on its way past for 280 and heals {heal}.', heal = 140 } },
    },
    cha0203 = {
        name = 'Drencher',
        role = 'Gunship. It stops on top of its prey: strong against groups, and dead if there is anti-air.',
        infects = true,
        passives = { { id = 'Bath', name = 'Acid bath', text = 'Its acid stays on the ground for 4 seconds, slows down and infects.' } },
    },
    cha0204 = {
        name = 'Gannet',
        role = 'Torpedo bomber. It drops five live eels that look for their prey by themselves.',
    },
    cha0205 = {
        name = 'Broodrain',
        role = 'Bomber of T2 against groups of units.',
        passives = { { id = 'Larvae', name = 'Hungry larvae', text = 'Eight larvae: each one holds on to whoever it finds within {reach} and bites {bites} times, {damage} damage each, and slows it by {slow} %. If its prey dies, it goes for another.', reach = 5, bites = 6, damage = 20, slow = 10 } },
    },
    cha0303 = {
        name = 'Urchin',
        role = 'Anti-air that floats: it shoots 60 away in every direction and takes a lot of punishment. Too slow to catch anybody: put it where they have to pass.',
    },
    cha0304 = {
        name = 'Harrow',
        role = 'Strategic bomber: one bomb, 2500 damage within 6.',
        infects = true,
        passives = { { id = 'Plague', name = 'Plague', text = 'What survives within 7 of it is infected for 16 seconds, and the ground too. Whatever dies like that comes back as a creature of about its worth.' } },
    },
    cha0305 = {
        name = 'Snatcher',
        role = 'Heavy gunship. It takes away the one that hurts the most, and hurts the others with it.',
        abilities = { { id = 'Snatch', name = 'Snatch', target = 'enemy', range = 12, cooldown = 9, seconds = 4, throw = 13, radius = 3.2, damage = 900,
            text = 'Lifts a land unit and drops it on another one within {throw}: {damage} damage to both and to all around. Not commanders or experimentals.', auto = 'The most valuable one under it.' } },
    },
    cha0401 = {
        name = 'Vespiary',
        role = 'A nest that floats. It almost does not fight: its wasps do it, by themselves. Fighters are its worst enemy.',
        abilities = { { id = 'Point', name = 'Point', target = 'ground', cooldown = 5, seconds = 20, text = 'Sends all its wasps to that place for {seconds} seconds.' } },
        passives = {
            { id = 'Swarm', name = 'Wasps', text = 'A wasp is born every {every} seconds, for free, up to {most}. They go by themselves for any enemy within {reach}, on the ground, on the water or in the air: 420 health and 42 damage a second each.', every = 1.8, most = 28, reach = 60 },
            { id = 'Wrath', name = 'Orphans', text = 'If it falls, they go mad: for {seconds} seconds they throw themselves at the closest enemy, 260 damage each, and then they die.', seconds = 20 },
        },
    },
    chb0102 = {
        name = 'Brood Spire',
        role = 'Air factory. What it breeds leaves by the top. It can grow twice.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb0202 = {
        name = 'High Brood Spire',
        role = 'Air factory of T2.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb0302 = {
        name = 'Great Brood Spire',
        role = 'Air factory of T3.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb5202 = {
        name = 'Roost',
        role = 'A tree to rest on. Yours do not burn fuel: they come here to heal.',
        passives = { { id = 'Rest', name = 'Rest', text = 'Heals what flies within {radius}, allies too: {share} % of its health a second, and {still} times as fast if it is stopped.', radius = 22, share = 1.5, still = 3, most = 200 } },
    },
    -- and what swims
    chs0103 = {
        name = 'Shoalback',
        role = 'Frigate. A raft of reef with a mouth that spits.',
        passives = { { id = 'Colony', name = 'Colony', text = 'Any Chthon that swims within {radius} of it heals {share} % of its health a second. Two of them do not add up.', radius = 14, share = 1.2, most = 60 } },
    },
    chs0104 = {
        name = 'Needlefry',
        role = 'Submarine. Alone it is nothing: they come in threes, and there are never enough.',
        passives = { { id = 'Shoal', name = 'Shoal', text = 'Each Needlefry within {radius} makes it shoot {share} % faster, up to {most} of them.', radius = 9, share = 8, most = 10 } },
    },
    chs0102 = {
        name = 'Stingbell',
        role = 'Anti-air of T1 for the water. A small bell that discharges upwards.',
    },
    chs0201 = {
        name = 'Reefbreaker',
        role = 'Destroyer. On the water, two mouths and eels; on a beach, a fortress.',
        abilities = { { id = 'Beach', name = 'Take root', target = 'ground', cooldown = 4, manual = true, deep = 3.5, further = 20, fury = 1.25, share = 30, heal = 45, radius = 14,
            text = 'Goes to that shore, on land or where the bottom is close, and puts down roots: it shoots {further} further and 25 % harder, takes {share} % less damage, heals and spreads mycelium. Use it again, or send it somewhere, to pull it out.' } },
        passives = { { id = 'Snap', name = 'It eats torpedoes', text = 'Catches a torpedo every 3 seconds.' }, { id = 'Crawl', name = 'Crawls', text = 'It can go up on land, very slowly.' } },
    },
    chs0202 = {
        name = 'Medusa',
        role = 'Cruiser. The sky over it belongs to nobody.',
        passives = {
            { id = 'Storm', name = 'Chain of lightning', text = 'Its lightning jumps from one plane to the next, up to {jumps} more, 8 away: 40 % of the damage, or all of it if a Stormcoil has put a rod in them.', jumps = 4 },
            { id = 'Zap', name = 'Burns missiles', text = 'Burns a tactical missile every 1.6 seconds, up to 44 away.' },
        },
    },
    chs0204 = {
        name = 'Remora',
        role = 'Submarine of T2. It prefers to hold on to a big ship and let itself be carried.',
        abilities = { { id = 'Latch', name = 'Latch on', target = 'enemy', range = 9, sight = 36, cooldown = 2, drink = 150, heal = 110, slow = 10, most = 4,
            text = 'Holds on to a hull from below: {drink} damage a second, {heal} health for it, and the ship goes {slow} % slower. Up to {most} on each ship. Send it somewhere to let go.', auto = 'It swims to the ship you sent it for, or to the most valuable one within {sight}.' } },
        passives = { { id = 'Snap', name = 'It eats torpedoes', text = 'Catches a torpedo every 8 seconds.' } },
    },
    chs0302 = {
        name = 'Maelstrom',
        role = 'It blows from 150 away, slowly. Whoever stops where it falls does not leave.',
        passives = {
            { id = 'Whirl', name = 'Whirlpool', text = 'On the water, its breath opens a whirlpool of {radius} around for {seconds} seconds: it drags ships to the middle, up to {damage} damage a second. The great ones, only a little.', radius = 13, seconds = 10, pull = 5, damage = 150 },
            { id = 'Snap', name = 'It eats torpedoes', text = 'Catches a torpedo every 2 seconds.' },
        },
    },
    chs0303 = {
        name = 'Atoll',
        role = 'Heavy cruiser: the shield of the fleet, and leeches for the planes. It uses 300 energy a second.',
        passives = {
            { id = 'Cloud', name = 'Living cloud', text = 'What is within {radius}, allies too, is not hurt by shots from outside: the cloud pays, up to {cloud} damage, and grows {grows} a second in peace. With nothing left it wilts, and needs {rest} seconds to come back.', radius = 18, cloud = 16000, grows = 190, rest = 22 },
        },
    },
    chs0304 = {
        name = 'Abyssal',
        role = 'Submarine with a nuclear seed and worms. It has to come up to throw them.',
        infects = true,
        passives = { { id = 'Seeds', name = 'Seeds', text = 'Its Great Spore is the same as that of the land, up to 460 away. You see on its back how many it has.' } },
    },
    chs0305 = {
        name = 'Strangler',
        role = 'It has to arrive. When it does, there is one ship less.',
        abilities = {
            { id = 'Grip', name = 'Grip', target = 'enemy', range = 10, cooldown = 6, seconds = 9, chew = 620, mouth = 5.5,
              text = 'Takes hold of a ship with its arms, brings it to the mouth and chews it: {chew} damage a second for {seconds} seconds. Meanwhile it cannot move. Not experimentals.', auto = 'The most valuable ship within reach.' },
            { id = 'Spawn', name = 'Spawn', cooldown = 9, eggs = 15, near = 4, far = 11,
              text = 'Lays {eggs} eggs around itself, that sink and burst: 420 damage each. Nothing stops them.', auto = 'With an enemy ship within {far}.' },
        },
        passives = { { id = 'Snap', name = 'It eats torpedoes', text = 'Catches a torpedo every 2 seconds.' } },
    },
    chs0401 = {
        name = 'Kraken',
        role = 'It lives at the bottom and does not come up: its arms do. It can be reached with torpedoes and depth charges.',
        abilities = { { id = 'Maw', name = 'Maw', cooldown = 40, radius = 18, seconds = 9, pull = 7, damage = 260, crowd = 2,
            text = 'Swallows water: everything within {radius} is dragged on top of it for {seconds} seconds, up to {damage} damage a second.', auto = 'With {crowd} enemy ships on top of it.' } },
        passives = {
            { id = 'Arms', name = 'Arms', text = 'Up to {most} arms come up beside enemy ships and buildings on the water within {reach}: {damage} damage every {every} seconds, and what they hold goes {slow} % slower. They can be cut off: 6500 health, and {rest} seconds until it grows another.',
              most = 7, reach = 52, damage = 950, radius = 3.4, every = 2.6, slow = 35, rest = 16 },
            { id = 'Snap', name = 'It eats torpedoes', text = 'Catches a torpedo every 1.2 seconds.' },
        },
    },
    chb0103 = {
        name = 'Spawning Reef',
        role = 'Naval factory. What it breeds leaves by the mouth of the reef. It can grow twice.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb0203 = {
        name = 'Deep Spawning Reef',
        role = 'Naval factory of T2.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb0303 = {
        name = 'Great Spawning Reef',
        role = 'Naval factory of T3.',
        passives = { { id = 'Nest', name = 'Warm nest', text = 'On ready mycelium it breeds {breed} % faster.', breed = MYCELIUM.breed } },
    },
    chb2109 = {
        name = 'Polyp',
        role = 'Turret of T1 against what swims, on the surface.',
        passives = {
            { id = 'Growth', name = 'Growth', text = 'Grows with what it kills: at {second} mass, range {r2} and a second mouth; at {third}, range {r3} and a third one.', second = 250, third = 900, r2 = 50, r3 = 58,
              stages = { { range = 44, health = 1100, damage = 1, size = 0.66, show = { 'Head1', 'Coral1' } }, { range = 50, health = 2100, damage = 1.15, size = 0.84, show = { 'Head2', 'Coral2' } }, { range = 58, health = 3800, damage = 1.35, size = 1, show = { 'Head3', 'Coral3' } } } },
        },
    },
    chb2205 = {
        name = 'Roe Buoy',
        role = 'Turret of T2 against what swims, above and below.',
        passives = { { id = 'Eggs', name = 'Eggs that sink', text = 'Throws four eggs at a time. They sink beside their prey and burst, 260 damage each to all within 3: no anti-torpedo defence stops them.' } },
    },
    chb2308 = {
        name = 'Coral Choir',
        role = 'It grows on the bottom, taller than anything else down there: six mouths that throw eels, up to 72 away.',
        passives = { { id = 'Choir', name = 'Choir', text = 'Takes a torpedo out of the water every {every} seconds, up to 36 away, and sends it back to whoever threw it, with the same damage.', every = 1 } },
    },
    chb3102 = {
        name = 'Tide Ear',
        role = 'Sonar.',
        passives = { { id = 'Hear', name = 'Fine hearing', text = 'Enemies that fight in the water within {far} are seen for a moment, up to {most} at a time.', every = 3, most = 4, sees = 5, seconds = 3.5, far = 100 } },
    },
    chb3202 = {
        name = 'Great Tide Ear',
        role = 'Sonar of T2.',
        passives = { { id = 'Hear', name = 'Fine hearing', text = 'Enemies that fight in the water within {far} are seen for a moment, up to {most} at a time.', every = 3, most = 8, sees = 6, seconds = 3.5, far = 180 } },
    },
}

-- What the commander can become and what each form can grow, as the player reads it. The
-- numbers and the costs are in Enhancements, in the blueprint of each one.
local ELDER = { name = 'Elder seeds', text = 'She plants what is of T3 too, the great ones included, and does it more than twice as fast.' }
Upgrades = {
    chl0001 = {
        Hunter = { name = 'Chrysalis: the Hunter', text = 'She comes out faster, with 16000 health, four scythes that cut deeper and a leap that crushes. Plants T2. The other two forms are lost.' },
        Mother = { name = 'Chrysalis: the Mother', text = 'She comes out with 13000 health, plants three times as fast, gives birth as she goes, and the hive around her does 15 % more damage. Plants T2. The other two forms are lost.' },
        Plague = { name = 'Chrysalis: the Plague', text = 'She comes out with 12500 health and two cannons for arms that infect from 34 away. Mycelium grows where she walks. Plants T2. The other two forms are lost.' },
    },
    chl0002 = {
        Elder = ELDER,
        Blades = { name = 'Long blades', text = 'Her scythes do 60 % more damage and reach further.' },
        Bloodlust = { name = 'Bloodlust', text = 'Each kill heals her 4 % and for 8 seconds makes her 25 % faster and stronger.' },
        Plates = { name = 'Thick plates', text = '8000 more health, and she heals almost twice as fast.' },
        Tendons = { name = 'Steel tendons', text = 'She leaps up to 42 away, twice as often, and falls 70 % harder.' },
    },
    chl0003 = {
        Elder = ELDER,
        Soil = { name = 'Rich soil', text = 'She feeds on the ground itself: 9 mass and 1500 energy a second.' },
        Jelly = { name = 'Royal jelly', text = 'Her presence reaches 30, gives 30 % more damage, and heals the hive around her 1.6 % a second.' },
        Brood = { name = 'Great brood', text = 'Her litters are Lurchers and Rambacks, no longer Skitters.' },
    },
    chl0004 = {
        Elder = ELDER,
        Barrels = { name = 'Long barrels', text = 'Her cannons reach 46 and do 40 % more damage.' },
        Virulence = { name = 'Virulence', text = 'What she infects suffers three times as much, and what hatches from it lives 240 seconds.' },
        Bark = { name = 'Living bark', text = '7000 more health, and she heals more than twice as fast.' },
        Miasma = { name = 'Miasma', text = 'A cloud goes with her: all enemies on the ground within 11 get infected and lose 55 health a second.' },
    },
}

-- The princess has three slots, and chooses one of three for each: body, arms and belly.
Upgrades.chl0301 = {
    Carapace = { name = 'Royal carapace', text = '9000 more health, and she heals more than twice as fast.' },
    Wings = { name = 'Wings', text = '3000 more health and Flight: every 45 seconds she flies up to 110 away and lands on whoever is there.' },
    Roots = { name = 'Deep roots', text = 'When she takes root, mycelium grows 30 around her, she plants and helps 2.6 times as fast, and mends every building of the hive on it.' },
    Venom = { name = 'Venom', text = 'Her scythes and thorns do 70 % more damage, and what she cuts falls ill.' },
    Marrow = { name = 'Marrow', text = 'She throws bones from 42 away that go through whoever they hit: 1000 damage every 2.2 seconds.' },
    Leaping = { name = 'Steel tendons', text = 'Leap: every 11 seconds she falls on an enemy up to 32 away.' },
    Nursery = { name = 'Nursery', text = 'Every 18 seconds a Lurcher is born and stays with her, up to 8. Every third one is a Ramback.' },
    Nectar = { name = 'Nectar', text = 'Gives 10 mass and 1000 energy a second.' },
    Stomach = { name = 'Great stomach', text = 'Dissolves the wrecks within 24 of her: 26 mass a second for you, and health for her.' },
}
for _, name in { 'Carapace', 'Wings', 'Roots', 'Venom', 'Marrow', 'Leaping', 'Nursery', 'Nectar', 'Stomach' } do
    local was = Upgrades.chl0301[name]
    Upgrades.chl0301[name .. 'Remove'] = { name = 'Remove: ' .. was.name, text = 'Leaves the slot free for another.' }
end

-- What infection is, for the cards of the ones that cause it (infects = true).
INFECTION = 'Infection: the unit loses a little health, and if it dies infected, a creature of about its worth hatches from it. Away from mycelium it only lives ' .. FLEETING .. ' seconds.'

-- The text with its numbers in it.
function Say(entry, text)
    return (string.gsub(text or '', '{(%w+)}', function(k) return tostring(entry[k]) end))
end

function Ability(id, name)
    for _, a in ipairs((Brood[id] or {}).abilities or {}) do if a.id == name then return a end end
end

function Passive(id, name)
    for _, a in ipairs((Brood[id] or {}).passives or {}) do if a.id == name then return a end end
end
