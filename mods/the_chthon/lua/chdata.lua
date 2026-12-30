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
        role = 'The shield of the hive. It stops nothing: it suffers for the others.',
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
