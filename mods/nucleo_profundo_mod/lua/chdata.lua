-- What each creature of the Chthon is for, what it does by itself and what it can
-- be told to do. The unit scripts take their numbers from here and the panel
-- (lua/ui/chthonpanel.lua) explains them with these words, so they always agree:
-- a {name} in a text is replaced by that field.
--
-- Abilities:
--   target    nil: used on the spot; or 'ground', 'enemy', 'wreck': the player clicks one
--   cooldown  seconds until it can be used again
--   one       with several selected, only one of them does it each time
--   auto      when it does it by itself, in words (automatic is how they all start)

Brood = {
    chl0101 = {
        name = 'Skitter',
        role = 'Swarm. Fast, cheap and weak: dangerous only in a crowd.',
        passives = {
            { id = 'Pack', name = 'Pack', text = 'Every other Skitter within {radius} makes its bite {share} % stronger, up to {most} of them.', radius = 5, share = 7, most = 8 },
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
        role = 'Devourer. Turns the wrecks of a battle into more creatures.',
        abilities = {
            { id = 'Devour', name = 'Devour', target = 'wreck', range = 2.8,
              text = 'Eats a wreck, {bite} mass a second. For every {small} mass a Skitter is born, and every third time a Slagtail, for {big}.',
              auto = 'With no orders, it looks for wrecks within {sight}.', bite = 13, small = 42, big = 66, sight = 36 },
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
            { id = 'Feast', name = 'Feast', text = 'Each kill heals it {heal} % and for {seconds} seconds makes it {speed} % faster and {fury} % stronger.', heal = 18, seconds = 6, speed = 30, fury = 35 },
        },
    },
    chl0202 = {
        name = 'Ramback',
        role = 'Tank. Opens the way: breaks walls and throws light units aside.',
        abilities = {
            { id = 'Charge', name = 'Charge', target = 'ground', range = 24, cooldown = 11,
              text = 'Runs in a straight line, up to {range} away: {damage} damage to all it meets, {double} to buildings. Light units are thrown {throw} away; buildings, commanders and experimentals stop it.',
              auto = 'Charges at enemies between {near} and {range} away, if there is a clear way.',
              near = 6, damage = 420, double = 840, throw = 6, wall = 2, speed = 1.15, past = 4, longest = 4 },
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
              text = 'For {seconds} seconds, its herd stays hidden even while it fights. Only omni sensors see through it.',
              auto = 'When {fighting} units of its herd are fighting.', seconds = 7, fighting = 4 },
        },
        passives = {
            { id = 'Veil', name = 'Veil of spores', text = 'Hides land units within {radius}, allies too, from sight and radar, until {calm} seconds after they fight or are hit. Not commanders or experimentals.', radius = 15, calm = 4 },
        },
    },
    chl0303 = {
        name = 'Mantle',
        role = 'Elite ambusher. Leave it on a path, and let them come.',
        abilities = {
            { id = 'Ambush', name = 'Ambush', cooldown = 1,
              text = 'Folds up under its cloak: nobody can see it or shoot at it. Use it again to jump out at the closest enemy within {leap}, {speed} % faster; the first cut does {first} times the damage.',
              auto = 'Hides after {patience} seconds standing still, and jumps out at what comes within {startle}. On manual it stays hidden until you say.',
              patience = 2.5, startle = 9, leap = 15, first = 2.6, speed = 80 },
        },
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
        role = 'Guardian of the Core. The oldest of the hive.',
        abilities = {
            { id = 'Roar', name = 'Roar', cooldown = 45,
              text = 'For {seconds} seconds the Chthon within {radius} are {share} % faster and stronger, and nothing within {stagger} of it can move for a moment.',
              auto = 'At 75, 50 and 25 % of its health.', radius = 42, seconds = 10, share = 30, stagger = 13 },
        },
    },
}

-- What infection is, for the cards of the ones that cause it (infects = true).
INFECTION = 'Infection: the unit loses a little health, and if it dies infected, a creature of about its worth hatches from it.'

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
