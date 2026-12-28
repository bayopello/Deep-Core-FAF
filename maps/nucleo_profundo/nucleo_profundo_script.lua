-- DEEP CORE: a co-op digging campaign for 1-8 players.
--
-- The map is solid rock with one cave in the middle. The rock is a grid of 8x8
-- cells. Every closed cell next to open ground holds a boulder: reclaim it (or
-- blow it up) and the cell opens, the terrain drops with FlattenMapRect and new
-- boulders appear behind it.
--
-- Campaign: 1) find and claim the T2 Archive near the base, 2) the map expands:
-- find the T3 Archive in the outer ring, 3) the vault opens: beat the guardian,
-- extract the Core and escort it back to the elevator.
--
-- Contents, in order:
--   1. Settings       numbers to tune
--   2. Helpers        messages, units, players
--   3. Grid           open cells and how the terrain drops
--   4. Rocks          the boulders you reclaim
--   5. Noise
--   6. Rooms          random placement, and claiming them
--   7. Rewards        what each room gives
--   8. Fauna          nests, enemy tunnels, breaches
--   9. Guardian
--  10. Core           extraction, carrier, elevator, victory and defeat
--  11. Excavators     auto-tunnel, and digging for AI allies (M28...)
--  12. Start          OnPopulate and OnStart
--
-- Deterministic: all randomness is Random(), and no result depends on pairs()
-- order, so every player simulates the same game.

local ScenarioUtils = import('/lua/sim/ScenarioUtilities.lua')
local ScenarioFramework = import('/lua/ScenarioFramework.lua')
local Entity = import('/lua/sim/Entity.lua').Entity
local Game = import('/lua/game.lua')

-- 1. Settings -----------------------------------------------------------------

local CELL = 8                 -- side of a cell
local N = 64                   -- cells per side (512 / 8)
local FLOOR = 20               -- height of cave floors
local MID = 32                 -- the elevator's cell (both axes)
-- diggable cells in each phase, both axes
local AREA = { { 12, 51 }, { 2, 61 } }

local FAUNA, COLONY = 'ARMY_9', 'ARMY_10'
local MOD = '/mods/nucleo_profundo_mod'
local EXCAVATOR, CARRIER, CORE, NEST = 'npl0101', 'npl0201', 'npb0101', 'npb0201'
local ELEVATOR_BP = 'ueb0304'

-- Work to dig a cell: seconds = work / build power.
-- T1 engineer 5, commander 10, excavator 20.
local ROCKS = {
    normal = { bp = MOD .. '/props/NP_Roca/NP_Roca_prop.bp',         work = 90,  mass = 8,  health = 2500 },
    hard   = { bp = MOD .. '/props/NP_RocaDura/NP_RocaDura_prop.bp', work = 160, mass = 16, health = 6000 },
    rich   = { bp = MOD .. '/props/NP_RocaRica/NP_RocaRica_prop.bp', work = 120, mass = 80, health = 2500 },
}

local NOISE_ENGINEER, NOISE_EXCAVATOR, NOISE_BLAST, NOISE_ROOM = 2, 5, 7, 6
local NOISE_DECAY = 0.5        -- per second
local NOISE_AFTER_ATTACK = 30
local ATTACK_GAP = 60          -- least seconds between two noise attacks

local CLAIM_TIME = 6           -- seconds next to a terminal
local EXTRACT_TIME = 40        -- seconds next to the Core
local FINAL_GAP = 40           -- seconds between attacks while the Core travels

local BREACH_FIRST = 150       -- seconds until the first breach
local BREACH_GAP = { 75, 115 } -- seconds between breaches (divided by the pace)

-- What each creature costs, to spend an attack's strength.
local CREATURES = {
    { bp = 'url0106', cost = 1,   from = 1, to = 5 },
    { bp = 'url0107', cost = 1.6, from = 1, to = 8 },
    { bp = 'xrl0302', cost = 2.5, from = 3, to = 14 },
    { bp = 'url0202', cost = 3.5, from = 3, to = 15 },
    { bp = 'url0203', cost = 3.5, from = 4, to = 15 },
    { bp = 'url0303', cost = 9,   from = 7, to = 99 },
    { bp = 'xrl0305', cost = 14,  from = 9, to = 99 },
}

-- Rooms by ring (1: around the base, 2: the outer ring, after the expansion).
local ROOMS = {
    { 'archive2', 'nest', 'nest', 'vein', 'vein', 'relic', 'reactor', 'ruin', 'outpost' },
    { 'archive3', 'nest', 'nest', 'nest', 'relic', 'relic', 'vein', 'vein', 'ruin', 'reactor', 'outpost', 'outpost' },
}

-- 2. Helpers ------------------------------------------------------------------

local players = {}             -- the players' brains, in slot order
local humans = {}
local faunaArmy, colonyArmy = 0, 0
local difficulty, noiseFactor, pace = 1, 1, 1
local rushEnd = nil            -- game time when the mountain collapses (rush)
local over = false
local phase = 1

local function round(v) return math.floor(v + 0.5) end

local function count(t) return table.getn(t) end

local function option(key, default)
    return tonumber(ScenarioInfo.Options[key]) or default
end

-- A message on the panel. With `pos`, clicking it moves the camera there.
local function news(kind, title, text, pos)
    LOG('DEEPCORE: ' .. title .. ': ' .. text)
    Sync.NPAvisos = Sync.NPAvisos or {}
    table.insert(Sync.NPAvisos, { tipo = kind, titulo = title, texto = text, pos = pos })
end

-- A radio transmission: campaign-style dialogue at the top of the screen.
local function radio(who, text)
    LOG('DEEPCORE radio: ' .. who .. ': ' .. text)
    Sync.NPRadio = Sync.NPRadio or {}
    table.insert(Sync.NPRadio, { quien = who, texto = text })
end

-- A camera sequence on every player's screen (each can skip it).
local function cutscene(shots)
    if option('NPCutscenes', 1) == 1 then Sync.NPCine = shots end
end

local function alive(list)
    local r = {}
    for _, u in ipairs(list) do
        if u and not u.Dead and not u:BeenDestroyed() then table.insert(r, u) end
    end
    return r
end

local function spawn(bp, army, x, z, heading)
    return CreateUnitHPR(bp, army, x, GetSurfaceHeight(x, z), z, 0, heading or 0, 0)
end

-- FAF destroys units of a restricted tech as they appear. What the map gives
-- (elevator, carrier, ruins) skips that check.
local function gift(bp, army, x, z, heading)
    Game.IgnoreRestrictions(true)
    local u = spawn(bp, army, x, z, heading)
    Game.IgnoreRestrictions(false)
    return u
end

local function playerUnits(category, x, z, radius)
    local r = {}
    for _, brain in ipairs(players) do
        local list
        if x then
            list = brain:GetUnitsAroundPoint(category, { x, 0, z }, radius, 'Ally') or {}
        else
            list = brain:GetListOfUnits(category, false) or {}
        end
        for _, u in ipairs(list) do
            if not u.Dead and u:GetArmy() == brain:GetArmyIndex() then table.insert(r, u) end
        end
    end
    return r
end

local function bearing(x0, z0, x1, z1)
    local dx, dz = x1 - x0, z1 - z0
    local ns = (dz < 0) and 'north' or 'south'
    local ew = (dx < 0) and 'west' or 'east'
    if math.abs(dx) > 2.4 * math.abs(dz) then return ew end
    if math.abs(dz) > 2.4 * math.abs(dx) then return ns end
    return ns .. '-' .. ew
end

-- The closest thing in `list` to (x, z); `where(item)` gives its x, z.
local function closest(list, x, z, where)
    local best, dmin = nil, 1e12
    for _, v in ipairs(list) do
        local a, b = where(v)
        local d = (a - x) * (a - x) + (b - z) * (b - z)
        if d < dmin then best, dmin = v, d end
    end
    return best, math.sqrt(dmin)
end

local function unitXZ(u) local p = u:GetPosition() return p[1], p[3] end
local function roomXZ(s) return s.x, s.z end

-- 3. Grid ---------------------------------------------------------------------
-- A cell is one number: i = bz * N + bx.

local open = {}                -- [i] = true once dug
local roomAt = {}              -- [i] = the room it belongs to
local rock = {}                -- [i] = the boulder on it

local function cellOf(x, z) return math.floor(z / CELL) * N + math.floor(x / CELL) end
local function bxbz(i) local bz = math.floor(i / N) return i - bz * N, bz end
local function centre(i) local bx, bz = bxbz(i) return bx * CELL + 4, bz * CELL + 4 end
local function diggable(bx, bz)
    local a = AREA[phase]
    return bx >= a[1] and bz >= a[1] and bx <= a[2] and bz <= a[2]
end

-- How far a cell is from the cave, 0 at the middle, 1 at the map's edge.
local function depth(i)
    local bx, bz = bxbz(i)
    return math.min(1, math.max(math.abs(bx - MID), math.abs(bz - MID)) / 30)
end

local NEIGHBOURS = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } }

-- A fixed number from 0 to 1 per vertex: the rough outline of the walls,
-- without spending the game's randomness.
local function hash(x, z)
    return math.mod(x * 73 + z * 179 + math.mod(x * z, 97) * 31, 211) / 211
end

-- A vertex drops to the floor when everything closer than `r` is open.
local function vertexOpen(x, z)
    local r = 0.5 + 1.7 * hash(math.floor(x / 2), math.floor(z / 2))
    return open[cellOf(x - r, z - r)] and open[cellOf(x + r, z - r)]
        and open[cellOf(x - r, z + r)] and open[cellOf(x + r, z + r)]
end

-- Drops the terrain around newly opened cells, row by row: each run of
-- vertices is one FlattenMapRect.
local function lowerTerrain(list)
    local done = {}
    for _, i in ipairs(list) do
        local bx, bz = bxbz(i)
        local x0, x1 = bx * CELL - 3, bx * CELL + CELL + 3
        for z = bz * CELL - 3, bz * CELL + CELL + 3 do
            local first = nil
            for x = x0, x1 + 1 do
                local key = z * 1024 + x
                local drop = false
                if x <= x1 and not done[key] and GetTerrainHeight(x, z) > FLOOR + 0.05 and vertexOpen(x, z) then
                    drop = true
                    done[key] = true
                end
                if drop and not first then
                    first = x
                elseif not drop and first then
                    FlattenMapRect(first, z, x - 1 - first, 0, FLOOR)
                    first = nil
                end
            end
        end
    end
end

local DUST = {
    '/effects/emitters/dust_cloud_06_emit.bp',
    '/effects/emitters/dirtchunks_01_emit.bp',
}

local function dust(x, z, scale)
    local e = Entity()
    Warp(e, Vector(x, FLOOR + 1, z))
    for _, bp in ipairs(DUST) do
        CreateEmitterAtEntity(e, faunaArmy, bp):ScaleEmitter(scale)
    end
    ForkThread(function() WaitSeconds(6) e:Destroy() end)
end

local function decal(x, z, texture, size)
    CreateDecal({ x, FLOOR, z }, Random(0, 3) * 1.5708, MOD .. '/textures/' .. texture .. '.dds', '', 'Albedo', size, size, 900, 0, -1, 0)
end

local placeRocks, openRoom     -- (below: they need each other)

-- Opens a list of cells at once.
local function dig(list, texture)
    local fresh = {}
    for _, i in ipairs(list) do
        if not open[i] then
            open[i] = true
            table.insert(fresh, i)
        end
    end
    if count(fresh) == 0 then return end
    for _, i in ipairs(fresh) do
        local p = rock[i]
        rock[i] = nil
        if p and not p:BeenDestroyed() then p:Destroy() end
    end
    lowerTerrain(fresh)
    for _, i in ipairs(fresh) do
        local x, z = centre(i)
        decal(x, z, texture or 'np_suelo', 13)
    end
    placeRocks(fresh)
end

-- The fauna digs: opens cells, and any room it breaks into, unannounced.
local function burrow(list)
    local plain = {}
    for _, i in ipairs(list) do
        if not open[i] then
            local s = roomAt[i]
            if not s then
                table.insert(plain, i)
            elseif s.kind ~= 'core' then
                openRoom(s, nil, true)
            end
        end
    end
    dig(plain)
end

-- 4. Rocks --------------------------------------------------------------------

local noise = 0
local lastX, lastZ = 260, 260  -- where the last digging was
local digSpeed = 1             -- raised by a relic

local function addNoise(amount, x, z)
    -- more players dig more: the noise is shared out a little
    noise = math.min(100, noise + amount * noiseFactor / math.pow(math.max(1, count(players)), 0.6))
    if x then lastX, lastZ = x, z end
end

local function pickRock(i)
    local d = depth(i)
    local r = Random()
    if r < 0.08 + 0.05 * d then return 'rich' end
    if r < 0.05 + 0.5 * d then return 'hard' end
    return 'normal'
end

local rooms = {}
local core                     -- the core's room
local dug = 0
local sealedHint = -999

-- Digging near a closed room gives an echo: bearing and distance.
local function echo(i)
    local x, z = centre(i)
    for _, s in ipairs(rooms) do
        if not s.open and not s.hinted then
            local dx, dz = s.x - x, s.z - z
            local d = math.sqrt(dx * dx + dz * dz)
            if d < (s.radius + 5) * CELL then
                s.hinted = true
                news('eco', 'Echo', 'It sounds hollow to the ' .. bearing(x, z, s.x, s.z) .. ', about ' ..
                    round(d / 5) * 5 .. ' m away.', { s.x, FLOOR, s.z })
                return
            end
        end
    end
end

local function onDug(i, unit, blast)
    rock[i] = nil
    if open[i] or over then return end
    dug = dug + 1
    local x, z = centre(i)
    addNoise(blast and NOISE_BLAST or (unit and unit.UnitId == EXCAVATOR and NOISE_EXCAVATOR or NOISE_ENGINEER), x, z)
    dust(x, z, blast and 1.4 or 0.8)
    if roomAt[i] then
        openRoom(roomAt[i], unit)
    else
        dig({ i })
        echo(i)
    end
end

local function placeRock(i, dx, dz)
    local s = roomAt[i]
    if s and s.kind == 'core' and not s.unlocked then
        -- the vault's wall can't be dug until both archives are claimed
        if GetGameTimeSeconds() - sealedHint > 90 then
            sealedHint = GetGameTimeSeconds()
            news('eco', 'The vault', 'This wall is not rock. Something sealed it from inside: claim both Archives to open it.', { s.x, FLOOR, s.z })
        end
        s.found = true
        return
    end
    local data = ROCKS[pickRock(i)]
    local x, z = centre(i)
    -- a little towards the open side, so it can be reached from the floor
    x, z = x + dx * 1.7, z + dz * 1.7
    local p = CreatePropHPR(data.bp, x, FLOOR + 6.2, z, Random(0, 359), 0, 0)
    -- FAF: time = multiplier * mass / build power / 10
    p:SetMaxReclaimValues(data.work * (1 + 0.6 * depth(i)) * 10 / data.mass, data.mass, 0)
    p.NPCasilla = i
    -- FAF recomputes props' health when it loads, so it is set here. Without
    -- CanBeKilled, RTS Core Engine 0.5.8 never lets a prop die to damage.
    p:SetMaxHealth(data.health)
    p:SetHealth(p, data.health)
    p.CanBeKilled = true
    p:AddPropCallback(function(prop, who) onDug(i, who, false) end, 'OnReclaimed')
    p:AddPropCallback(function(prop) onDug(i, nil, true) end, 'OnKilled')
    rock[i] = p
end

placeRocks = function(cells)
    for _, i in ipairs(cells) do
        local bx, bz = bxbz(i)
        for _, v in ipairs(NEIGHBOURS) do
            local nx, nz = bx + v[1], bz + v[2]
            local j = nz * N + nx
            if diggable(nx, nz) and not open[j] and not rock[j] then placeRock(j, -v[1], -v[2]) end
        end
    end
end

-- Boulders again along every open cell: after the map expands or the vault unlocks.
local function refreshRocks()
    local list = {}
    for i = 0, N * N - 1 do
        if open[i] then table.insert(list, i) end
    end
    placeRocks(list)
end

-- 6. Rooms --------------------------------------------------------------------

local TITLES = {
    vein = 'Mass vein', reactor = 'Geothermal vent', ruin = 'Expedition ruins', nest = 'A nest!', relic = 'Relic chamber',
    archive2 = 'T2 Archive', archive3 = 'T3 Archive', outpost = 'Lost colony', core = 'THE VAULT',
}
local FLOORS = {
    vein = 'np_suelo_veta', reactor = 'np_suelo_veta', ruin = 'np_suelo_metal', nest = 'np_suelo_nido', relic = 'np_suelo_veta',
    archive2 = 'np_suelo_metal', archive3 = 'np_suelo_metal', outpost = 'np_suelo_metal', core = 'np_suelo_veta',
}

local function ringOf(bx, bz, radius)
    local d = math.max(math.abs(bx - MID), math.abs(bz - MID))
    if bx - radius > AREA[1][1] and bx + radius < AREA[1][2] and bz - radius > AREA[1][1] and bz + radius < AREA[1][2] then return 1 end
    if d - radius > 19 then return 2 end
    return 0
end

local function fits(bx, bz, radius, gap)
    if bx - radius < 3 or bz - radius < 3 or bx + radius > 60 or bz + radius > 60 then return false end
    local r = radius + gap
    for z = math.max(0, bz - r), math.min(N - 1, bz + r) do
        for x = math.max(0, bx - r), math.min(N - 1, bx + r) do
            local i = z * N + x
            if open[i] or roomAt[i] then return false end
        end
    end
    return true
end

local function newRoom(kind, ring, bx, bz, radius)
    local s = { id = count(rooms) + 1, kind = kind, ring = ring, bx = bx, bz = bz, radius = radius,
        x = bx * CELL + 4, z = bz * CELL + 4, cells = {}, claim = 0 }
    for z = bz - radius, bz + radius do
        for x = bx - radius, bx + radius do
            local dx, dz = x - bx, z - bz
            local rough = (kind == 'core') and 0 or Random() * radius * 0.9
            if dx * dx + dz * dz <= (radius + 0.35) * (radius + 0.35) - rough or (math.abs(dx) <= 1 and math.abs(dz) <= 1) then
                local i = z * N + x
                roomAt[i] = s
                table.insert(s.cells, i)
            end
        end
    end
    table.insert(rooms, s)
    return s
end

local function placeRoom(kind, ring)
    local radius = (kind == 'core') and 4 or ((kind == 'nest' or kind == 'outpost') and 3 or Random(2, 3))
    for gap = 3, 1, -1 do
        for _ = 1, 90 do
            local bx, bz = Random(5, 58), Random(5, 58)
            if ringOf(bx, bz, radius) == ring and fits(bx, bz, radius, gap) then return newRoom(kind, ring, bx, bz, radius) end
        end
        if kind ~= 'core' then radius = 2 end
    end
    LOG('DEEPCORE: no space for ' .. kind .. ' in ring ' .. ring)
end

local function placeRooms()
    -- anywhere in the outer ring: a different side of the map every game
    core = placeRoom('core', 2)
    local civil = option('NPCivil', 1)
    for ring, list in ipairs(ROOMS) do
        for _, kind in ipairs(list) do
            if kind ~= 'outpost' or civil > 0 then placeRoom(kind, ring) end
        end
    end
    -- more players, more rooms
    for k = 3, count(players) do
        placeRoom('vein', math.mod(k, 2) + 1)
        if math.mod(k, 2) == 0 then placeRoom('nest', 2) else placeRoom('relic', 2) end
    end
end

local REWARD, FOUND            -- section 7
local fillNest, wakeNest, wakeVault

-- `quiet`: the fauna broke in, so nobody is told what it is.
openRoom = function(s, unit, quiet)
    if s.open or (s.kind == 'core' and not s.unlocked) then return end
    s.open = true
    s.hinted = true
    dig(s.cells, FLOORS[s.kind])
    if s.kind == 'nest' then
        fillNest(s)
        if quiet then return end
        s.known = true
        wakeNest(s)
    elseif s.kind == 'core' then
        s.known = true
        wakeVault(s)
    else
        s.known = not quiet
        s.terminal = CreatePropHPR(MOD .. '/props/NP_Terminal/NP_Terminal_prop.bp', s.x, FLOOR, s.z, 0, 0, 0)
        if s.kind == 'outpost' then FOUND.outpost(s) end
    end
    addNoise(NOISE_ROOM, s.x, s.z)
    if not quiet then
        news((s.kind == 'nest' or s.kind == 'core' or s.hostile) and 'alerta' or 'bien', TITLES[s.kind], FOUND.text(s), { s.x, FLOOR, s.z })
    end
end

-- Rooms only pay when somebody walks in and holds the terminal.
local function claimThread()
    while not over do
        WaitSeconds(1)
        for _, s in ipairs(rooms) do
            if s.open and s.terminal and not s.claimed then
                local near = playerUnits(categories.MOBILE - categories.WALL, s.x, s.z, 13)
                local guards = s.hostile and count(alive(s.defenders or {})) or 0
                if count(near) > 0 and guards == 0 then
                    s.known = true
                    s.claim = s.claim + 1
                    if s.claim >= CLAIM_TIME then
                        s.claimed = true
                        s.terminal:Destroy()
                        s.terminal = nil
                        dust(s.x, s.z, 1)
                        news('bien', TITLES[s.kind] .. ' claimed', REWARD[s.kind](s, near[1]), { s.x, FLOOR, s.z })
                    end
                elseif s.claim > 0 then
                    s.claim = s.claim - 0.5
                end
            end
        end
    end
end

-- 7. Rewards ------------------------------------------------------------------

local tech = 1
local banned                   -- categories that stay restricted all game

local function unlockTech(level)
    if tech >= level then return end
    tech = level
    local cat = categories.TECH2
    if level == 3 then cat = categories.TECH3 + categories.EXPERIMENTAL end
    for _, brain in ipairs(players) do
        ScenarioFramework.RemoveRestriction(brain:GetArmyIndex(), cat - banned, true)
    end
end

local function deposit(kind, x, z)
    x, z = math.floor(x) + 0.5, math.floor(z) + 0.5
    local mass = kind == 'Mass'
    CreateResourceDeposit(kind, x, FLOOR, z, mass and 1 or 3)
    CreatePropHPR(mass and '/env/common/props/massDeposit01_prop.bp' or '/env/common/props/hydrocarbonDeposit01_prop.bp', x, FLOOR, z, Random(0, 360), 0, 0)
    CreateSplat({ x, FLOOR, z }, 0, mass and '/env/common/splats/mass_marker.dds' or '/env/common/splats/hydrocarbon_marker.dds', mass and 2 or 6, mass and 2 or 6, mass and 100 or 200, 0, -1, 0)
end

local function ownerOf(unit)
    if unit and not unit:BeenDestroyed() then
        for _, brain in ipairs(players) do
            if brain:GetArmyIndex() == unit:GetArmy() then return brain end
        end
    end
    return players[Random(1, count(players))]
end

local function everyone(kind, amount)
    for _, brain in ipairs(players) do brain:GiveResource(kind, amount) end
end

-- What a ruin holds: one squad, drawn at random.
local RUINS = {
    { { 'uel0202', 'uel0202', 'uel0202' }, { 'url0203', 'url0203', 'drl0204' }, { 'ual0202', 'ual0202', 'ual0205' }, { 'xsl0202', 'xsl0202' } },
    { { 'uel0303', 'uel0303', 'xel0305' }, { 'xrl0305', 'url0303' }, { 'ual0303', 'ual0303', 'ual0303' }, { 'xsl0303', 'xsl0303' } },
}
-- One ruin in five of the outer ring has a wrecked experimental instead.
local WRECKS = { 'uel0401', 'ual0401', 'url0402', 'xsl0401' }

local relics = { 'drills', 'dampers', 'tap', 'plating', 'cache', 'survey' }
local relicCount = 0
local tapped = 0
local survey = false

local RELICS = {
    drills = function()
        digSpeed = digSpeed * 1.5
        return 'Diamond drills: every excavator digs 50 % faster.'
    end,
    dampers = function()
        noiseFactor = noiseFactor * 0.6
        return 'Sound dampers: digging makes 40 % less noise.'
    end,
    tap = function()
        tapped = tapped + 1
        return 'Core tap: +4 mass and +80 energy per second for every player.'
    end,
    plating = function()
        for _, u in ipairs(playerUnits(categories.COMMAND)) do
            u:SetMaxHealth(u:GetMaxHealth() + 6000)
            u:SetHealth(u, u:GetHealth() + 6000)
        end
        return 'Deep alloy: every commander gains 6000 health.'
    end,
    cache = function(s)
        local squad = RUINS[math.min(2, math.max(1, tech - 1))][Random(1, 4)]
        for n, brain in ipairs(players) do
            for k, bp in ipairs(squad) do
                gift(bp, brain:GetArmyIndex(), s.x + (k - 2) * 3, s.z + 3 + math.mod(n, 4) * 3)
            end
        end
        return 'War cache: a squad for every player.'
    end,
    survey = function()
        survey = true
        return 'Survey charts: every hidden room is now marked on the map.'
    end,
}

REWARD = {
    vein = function(s)
        local n = 2 + s.ring + math.floor(count(players) / 3)
        for k = 0, n - 1 do
            local a = 6.2832 * k / n
            deposit('Mass', s.x + math.cos(a) * 9, s.z + math.sin(a) * 9)
        end
        everyone('MASS', 150 * s.ring)
        return n .. ' mass deposits, and ' .. 150 * s.ring .. ' mass for every player.'
    end,

    reactor = function(s)
        deposit('Hydrocarbon', s.x, s.z)
        everyone('ENERGY', 5000 * s.ring)
        return 'A hydrocarbon deposit, and ' .. 5000 * s.ring .. ' energy for every player.'
    end,

    ruin = function(s, unit)
        local army = ownerOf(unit):GetArmyIndex()
        if s.ring == 2 and Random(1, 5) == 1 then
            local u = gift(WRECKS[Random(1, 4)], army, s.x, s.z)
            u:SetHealth(u, u:GetMaxHealth() * 0.12)
            return 'A wrecked experimental, barely alive. Repair it, and dig a tunnel two cells wide to get it out.'
        end
        for k, bp in ipairs(RUINS[s.ring][Random(1, 4)]) do
            local u = gift(bp, army, s.x + (k - 2) * 3, s.z + 2)
            u:SetHealth(u, u:GetMaxHealth() * 0.6)
        end
        return 'Machines from an earlier expedition. They still work.'
    end,

    relic = function(s)
        relicCount = relicCount + 1
        local n = count(relics)
        if n == 0 then
            everyone('MASS', 1000)
            return '1000 mass for every player.'
        end
        local k = Random(1, n)
        local id = relics[k]
        table.remove(relics, k)
        return RELICS[id](s)
    end,

    outpost = function(s, unit)
        if s.hostile then
            everyone('MASS', 400 * s.ring)
            return 'The colony is quiet at last. ' .. 400 * s.ring .. ' mass for every player.'
        end
        local army = ownerOf(unit):GetArmyIndex()
        for _, u in ipairs(alive(s.buildings)) do ChangeUnitArmy(u, army) end
        Game.IgnoreRestrictions(true)
        for k = -1, 1, 2 do spawn(s.ring == 1 and 'ueb2101' or 'ueb2301', army, math.floor(s.x + k * 8), math.floor(s.z + 8)) end
        Game.IgnoreRestrictions(false)
        everyone('ENERGY', 3000)
        return 'The survivors join you, with their turrets and 3000 energy for every player.'
    end,

    archive2 = function(s) return NPArchive(s, 2) end,
    archive3 = function(s) return NPArchive(s, 3) end,
}

local HOUSES = { 'uec1101', 'uec1301', 'uec1501', 'uac1101', 'uac1301', 'urc1101', 'urc1301', 'xsc1101', 'xsc1301' }

FOUND = {
    text = function(s)
        if s.kind == 'nest' then return 'Destroy it: every nest you kill makes all attacks weaker. It jams radar around it.' end
        if s.kind == 'core' then return 'The guardian is asleep. It wakes when somebody walks in.' end
        if s.kind == 'outpost' and s.hostile then return 'These colonists shoot first. Clear their turrets, then claim the terminal.' end
        return 'Move a unit next to the green terminal to claim it.'
    end,

    -- civilians: friendly or hostile, by the lobby option
    outpost = function(s)
        local mode = option('NPCivil', 1)
        s.hostile = mode == 3 or (mode == 1 and Random(1, 2) == 1)
        s.buildings, s.defenders = {}, {}
        local army = s.hostile and FAUNA or COLONY
        local turn = Random() * 6.28
        for k = 0, 3 do
            local a = turn + 1.5708 * k
            table.insert(s.buildings, spawn(HOUSES[Random(1, count(HOUSES))], army, math.floor(s.x + math.cos(a) * 14), math.floor(s.z + math.sin(a) * 14)))
        end
        if s.hostile then
            for k = 0, 1 + s.ring do
                local a = turn + 0.785 + 1.5708 * k
                table.insert(s.defenders, spawn((s.ring == 2 and k < 2) and 'ueb2301' or 'ueb2101', army, math.floor(s.x + math.cos(a) * 10), math.floor(s.z + math.sin(a) * 10)))
            end
        end
    end,
}

-- 8. Fauna --------------------------------------------------------------------

local attacks = 0
local lastAttack = -999
local pack = {}                -- fauna that is out hunting
local nestsKilled = 0
local transport                -- the core carrier, while it exists
local guardian                 -- (section 9)

local function faunaLevel()
    return 1 + math.floor(GetGameTimeSeconds() / 240) + (tech - 1)
end

local function strength()
    return difficulty * (0.55 + 0.45 * count(players))
end

-- Every nest killed takes 12 % off all attacks.
local function weakened() return math.max(0.4, 1 - 0.12 * nestsKilled) end

-- Spends `force` on creatures allowed at `level`; `only` limits it to one kind.
local function squad(force, level, only)
    local list = {}
    while force > 0 and count(list) < 40 do
        local choices = {}
        for _, c in ipairs(CREATURES) do
            if (only and c.bp == only or not only and level >= c.from and level <= c.to) and c.cost <= force + 0.7 then table.insert(choices, c) end
        end
        if count(choices) == 0 then break end
        local c = choices[Random(1, count(choices))]
        table.insert(list, c.bp)
        force = force - c.cost
    end
    return list
end

local function release(list, x, z)
    local r = {}
    for k, bp in ipairs(list) do
        local a = k * 2.4
        local d = 2 + 1.1 * math.sqrt(k)
        table.insert(r, spawn(bp, FAUNA, x + math.cos(a) * d, z + math.sin(a) * d, a))
    end
    return r
end

local function hunt(list)
    for _, u in ipairs(alive(list)) do table.insert(pack, u) end
end

local function crowded() return count(pack) > 50 + 12 * count(players) end

fillNest = function(s)
    if s.nest then return end
    s.nest = spawn(NEST, FAUNA, s.x, s.z)
    local health = 3500 * s.ring * (0.8 + 0.2 * count(players))
    s.nest:SetMaxHealth(health)
    s.nest:SetHealth(s.nest, health)
    s.nest:SetReclaimable(false)
    s.nest:SetCapturable(false)
    s.nest:AddUnitCallback(function() s.dead = true end, 'OnKilled')
    s.guards = release(squad((4 + 7 * (s.ring - 1)) * strength(), math.max(s.ring * 2 - 1, faunaLevel())), s.x, s.z)
end

wakeNest = function(s)
    ForkThread(function()
        WaitSeconds(1.5)
        hunt(s.guards or {})
        s.guards = {}
    end)
end

local function liveNests()
    local r = {}
    for _, s in ipairs(rooms) do
        if s.kind == 'nest' and not s.dead and s.ring <= phase then table.insert(r, s) end
    end
    return r
end

-- Cheapest way through the grid (Dijkstra with a heap): open ground is cheap,
-- rock costs more, and rooms nobody has found are avoided if possible.
local function findPath(from, to)
    local cost, prev, done = { [from] = 0 }, {}, {}
    local heap, size = { { 0, from } }, 1
    local function push(c, i)
        size = size + 1
        local k = size
        while k > 1 do
            local p = math.floor(k / 2)
            if heap[p][1] <= c then break end
            heap[k] = heap[p]
            k = p
        end
        heap[k] = { c, i }
    end
    local function pop()
        local top, last = heap[1], heap[size]
        heap[size] = nil
        size = size - 1
        if size > 0 then
            local k = 1
            while true do
                local h = k * 2
                if h > size then break end
                if h < size and heap[h + 1][1] < heap[h][1] then h = h + 1 end
                if heap[h][1] >= last[1] then break end
                heap[k] = heap[h]
                k = h
            end
            heap[k] = last
        end
        return top[2]
    end
    while size > 0 do
        local i = pop()
        if i == to then break end
        if not done[i] then
            done[i] = true
            local bx, bz = bxbz(i)
            for _, v in ipairs(NEIGHBOURS) do
                local nx, nz = bx + v[1], bz + v[2]
                local j = nz * N + nx
                if diggable(nx, nz) and not done[j] then
                    local s = roomAt[j]
                    local step = 1
                    if open[j] then step = 0.35
                    elseif s and s.kind == 'core' then step = 500
                    elseif s then step = 7 end
                    local c = cost[i] + step
                    if not cost[j] or c < cost[j] then
                        cost[j] = c
                        prev[j] = i
                        push(c, j)
                    end
                end
            end
        end
    end
    if not prev[to] then return nil end
    local r, i = {}, to
    while i ~= from do
        table.insert(r, 1, i)
        i = prev[i]
    end
    return r
end


local function closedOn(path)
    local n = 0
    for _, i in ipairs(path) do
        if not open[i] then n = n + 1 end
    end
    return n
end

-- A nest digs towards (x, z), and its creatures come out through the tunnel.
local function nestAttack(s, x, z, force)
    attacks = attacks + 1
    lastAttack = GetGameTimeSeconds()
    local list = squad(force * weakened(), faunaLevel())
    ForkThread(function()
        if not s.open then openRoom(s, nil, true) end
        local path = findPath(cellOf(s.x, s.z), cellOf(x, z)) or {}
        local closed = closedOn(path)
        news('alerta', closed > 0 and 'Something is digging towards you' or 'They are coming through the tunnels',
            'From the ' .. bearing(x, z, s.x, s.z) .. '. ' .. (closed > 0 and 'Here in about ' .. round(closed * 0.8 / 5) * 5 + 5 .. ' seconds.' or 'The way is already open.'),
            { s.x, FLOOR, s.z })
        for _, i in ipairs(path) do
            if over then return end
            if not open[i] then
                local px, pz = centre(i)
                dust(px, pz, 1)
                burrow({ i })
                WaitSeconds(0.8)
            end
        end
        if s.dead or over then return end
        hunt(release(list, s.x, s.z))
        hunt(s.guards or {})
        s.guards = {}
    end)
end

local KINDS = {
    { name = 'Breach!', text = 'The wall is giving way to the ' },
    { name = 'Swarm!', text = 'Dozens of small ones to the ', only = 'url0106', force = 0.8 },
    { name = 'Sappers!', text = 'Living bombs to the ', only = 'xrl0302', force = 0.8, from = 4 },
    { name = 'Brutes!', text = 'Something heavy to the ', only = 'url0303', force = 1.1, from = 8 },
}

-- Breaches: every minute or two something breaks through a wall close to the
-- players, whether they are digging or not.
local function breachThread()
    WaitSeconds(BREACH_FIRST)
    while not over do
        local targets = playerUnits(categories.STRUCTURE + categories.COMMAND + categories.npl0101 - categories.WALL)
        if count(targets) > 0 and not crowded() then
            local t = targets[Random(1, count(targets))]
            local tx, tz = unitXZ(t)
            local bx, bz = bxbz(cellOf(tx, tz))
            -- a closed cell 5 to 9 cells away
            local spot = nil
            for _ = 1, 40 do
                local nx, nz = bx + Random(-9, 9), bz + Random(-9, 9)
                local i = nz * N + nx
                local d = math.max(math.abs(nx - bx), math.abs(nz - bz))
                if d >= 5 and diggable(nx, nz) and not open[i] and not roomAt[i] then spot = i break end
            end
            if spot then
                local kind = KINDS[Random(1, 4)]
                if faunaLevel() < (kind.from or 1) then kind = KINDS[1] end
                local minutes = GetGameTimeSeconds() / 60
                local force = (5 + 1.1 * minutes) * strength() * weakened() * (kind.force or 1)
                local list = squad(force, faunaLevel(), kind.only)
                local x, z = centre(spot)
                news('alerta', kind.name, kind.text .. bearing(tx, tz, x, z) .. ' of ' .. (EntityCategoryContains(categories.COMMAND, t) and 'a commander' or 'the base') .. '.', { x, FLOOR, z })
                local sx, sz = bxbz(spot)
                local pocket = {}
                for dz = -1, 1 do
                    for dx = -1, 1 do
                        local j = (sz + dz) * N + sx + dx
                        if diggable(sx + dx, sz + dz) and not roomAt[j] then table.insert(pocket, j) end
                    end
                end
                burrow(pocket)
                for _, i in ipairs(findPath(spot, cellOf(tx, tz)) or {}) do
                    if over then return end
                    if not open[i] then
                        local px, pz = centre(i)
                        dust(px, pz, 1.2)
                        burrow({ i })
                        WaitSeconds(0.5)
                    end
                end
                hunt(release(list, x, z))
            end
        end
        WaitSeconds(Random(BREACH_GAP[1], BREACH_GAP[2]) / pace)
    end
end

-- Every few seconds each group of hunters goes for the closest player unit.
local function packThread()
    while not over do
        WaitSeconds(5)
        pack = alive(pack)
        local targets = count(pack) > 0 and playerUnits(categories.ALLUNITS - categories.WALL) or {}
        if count(targets) > 0 then
            local pos = {}
            for k, t in ipairs(targets) do pos[k] = t:GetPosition() end
            local groups, order = {}, {}
            for _, u in ipairs(pack) do
                local p = u:GetPosition()
                local g = math.floor(p[3] / 24) * 100 + math.floor(p[1] / 24)
                if not groups[g] then
                    groups[g] = { x = p[1], z = p[3], u = {} }
                    table.insert(order, g)
                end
                table.insert(groups[g].u, u)
            end
            for _, g in ipairs(order) do
                local gr = groups[g]
                local best, dmin = nil, 1e12
                for k, p in ipairs(pos) do
                    local dx, dz = p[1] - gr.x, p[3] - gr.z
                    local d = dx * dx + dz * dz
                    if targets[k] == transport then d = d * 0.25 end    -- the Core draws them
                    if d < dmin then best, dmin = k, d end
                end
                IssueClearCommands(gr.u)
                IssueAggressiveMove(gr.u, pos[best])
            end
        end
    end
end

local loudHint = false

local function noiseThread()
    while not over do
        WaitSeconds(1)
        local full = noise >= 99
        noise = math.max(0, noise - NOISE_DECAY)
        if tapped > 0 then
            everyone('MASS', 4 * tapped)
            everyone('ENERGY', 80 * tapped)
        end
        local nests = liveNests()
        if noise > 70 and not loudHint and count(nests) > 0 then
            loudHint = true
            news('alerta', 'Too loud', 'The nests are stirring. Stop digging for a moment, or get ready.')
        elseif noise < 45 then
            loudHint = false
        end
        if full and not transport and GetGameTimeSeconds() - lastAttack > ATTACK_GAP then
            local s = closest(nests, lastX, lastZ, roomXZ)
            if s and not crowded() then nestAttack(s, lastX, lastZ, (7 + 4.5 * attacks) * strength()) end
            noise = NOISE_AFTER_ATTACK
        end
        for _, s in ipairs(rooms) do
            if s.dead and not s.counted then
                s.counted = true
                nestsKilled = nestsKilled + 1
                everyone('MASS', 300 * s.ring)
                news('bien', 'Nest destroyed', '+' .. 300 * s.ring .. ' mass for every player, and all attacks are weaker.', { s.x, FLOOR, s.z })
            end
        end
    end
end

-- 9. Guardian -----------------------------------------------------------------
-- Asleep until somebody walks into the vault (or shoots it). Then it decides:
-- hold the vault, or go and kill the commanders. It digs its own way, three
-- cells wide, so it never gets stuck.

local GUARDIANS = { 'url0402', 'xrl0403' }
local guardianMode = 'asleep'

local function carve(unit, tx, tz)
    local x, z = unitXZ(unit)
    local path = findPath(cellOf(x, z), cellOf(tx, tz)) or {}
    local cells, steps, goal = {}, 0, nil
    for _, i in ipairs(path) do
        local bx, bz = bxbz(i)
        for dz = -1, 1 do
            for dx = -1, 1 do
                local j = (bz + dz) * N + bx + dx
                local s = roomAt[j]
                if diggable(bx + dx, bz + dz) and not open[j] and not (s and s.kind ~= 'core') then table.insert(cells, j) end
            end
        end
        goal = i
        steps = steps + 1
        if steps >= 4 then break end
    end
    if count(cells) > 0 then
        dust(x, z, 2)
        for _, i in ipairs(cells) do addNoise(0.5) end
        dig(cells)
    end
    return goal
end

local function guardianThread(s)
    local full = guardian:GetMaxHealth()
    while not over and not guardian.Dead do
        WaitSeconds(1)
        if count(playerUnits(categories.ALLUNITS - categories.WALL, s.x, s.z, 36)) > 0 or guardian:GetHealth() < full * 0.98 then break end
    end
    if over or guardian.Dead then return end
    guardianMode = Random(1, 2) == 1 and 'hunt' or 'hold'
    hunt(s.guards)
    if guardianMode == 'hunt' then
        radio('SENSORS', 'It is awake, and it is not staying. The guardian is digging straight for your commanders!')
        news('alerta', 'The guardian hunts', 'It is leaving the vault to kill the commanders.', { s.x, FLOOR, s.z })
    else
        radio('SENSORS', 'It is awake. It will not leave the Core... unless you hurt it.')
        news('alerta', 'The guardian holds', 'It defends the vault. Badly hurt, it will come for you.', { s.x, FLOOR, s.z })
    end
    while not over and not guardian.Dead do
        if guardianMode == 'hold' and guardian:GetHealth() < full * 0.5 then
            guardianMode = 'hunt'
            news('alerta', 'The guardian is enraged', 'It leaves the vault and digs for the closest commander.', { s.x, FLOOR, s.z })
        end
        local gx, gz = unitXZ(guardian)
        local near = playerUnits(categories.ALLUNITS - categories.WALL, gx, gz, 26)
        local target
        if count(near) > 0 then
            target = closest(near, gx, gz, unitXZ)
        elseif guardianMode == 'hunt' then
            target = closest(playerUnits(categories.COMMAND), gx, gz, unitXZ)
        else
            -- on a leash: chases what is close to the vault, or walks back
            target = closest(playerUnits(categories.ALLUNITS - categories.WALL, s.x, s.z, 60), gx, gz, unitXZ)
        end
        local tx, tz = s.x, s.z + 10
        if target then tx, tz = unitXZ(target) end
        local goal = carve(guardian, tx, tz)
        IssueClearCommands({ guardian })
        if count(near) > 0 or not goal then
            IssueAggressiveMove({ guardian }, { tx, FLOOR, tz })
        else
            local x, z = centre(goal)
            IssueAggressiveMove({ guardian }, { x, FLOOR, z })
        end
        WaitSeconds(3)
    end
end

-- 10. Core --------------------------------------------------------------------

local elevator
local objective = 'Find and claim the T2 Archive near the base.'
local progress = nil
local lateMarks = {}

local function shot(x, z, zoom, seconds, text)
    return { x = x, z = z, zoom = zoom, segundos = seconds, texto = text }
end

local function finish(victory, reason)
    if over then return end
    over = true
    Sync.NPFin = { victoria = victory, texto = reason }
    LOG('DEEPCORE: ' .. (victory and 'VICTORY' or 'DEFEAT') .. ': ' .. reason)
    ForkThread(function()
        -- time to see it: the engine stops the simulation (and the clock) at EndGame
        WaitSeconds(12)
        local cond = import('/lua/sim/victorycondition/VictoryConditionSingleton.lua').GetSingleton()
        for _, brain in ipairs(players) do
            if victory then cond:VictoryForArmy(brain) else cond:DefeatForArmy(brain) end
        end
        cond:EndGame()
    end)
end

-- An archive claimed: tech, and the campaign moves on.
function NPArchive(s, level)
    if rushEnd then rushEnd = rushEnd + 120 end
    if level == 2 then
        unlockTech(2)
        phase = 2
        ScenarioFramework.SetPlayableArea({ x0 = 0, y0 = 0, x1 = 512, y1 = 512 }, false)
        refreshRocks()
        objective = 'The map has expanded. Find the T3 Archive in the outer ring.'
        radio('COMMAND', 'T2 schematics recovered. The Archive also had charts: there is a whole outer ring to explore. Find the second Archive.')
        cutscene({ shot(260, 260, 620, 2.5, 'The map has expanded') })
        return 'T2 technology for everyone. The map expands.'
    end
    unlockTech(2)
    unlockTech(3)
    core.unlocked = true
    core.found = true
    refreshRocks()
    objective = 'Dig to the vault and beat the guardian.'
    radio('COMMAND', 'That is it: T3 schematics, and the code for the vault. The Core is to the ' .. bearing(260, 260, core.x, core.z) .. '. Experimentals need tunnels two cells wide.')
    cutscene({ shot(core.x, core.z, 170, 3.5, 'The vault is here') })
    return 'T3 and experimentals for everyone. The vault can now be opened.'
end

local function makeCore(x, z)
    local n = spawn(CORE, FAUNA, x, z)
    n:SetCanTakeDamage(false)
    n:SetCanBeKilled(false)
    n:SetReclaimable(false)
    n:SetCapturable(false)
    n:SetDoNotTarget(true)
    return n
end

-- Waits by the Core; when done, swaps it for a carrier.
local function extract(unit, x, z, seconds)
    local done = 0
    while not over do
        WaitSeconds(1)
        local near = playerUnits(categories.MOBILE, x, z, 14)
        if count(near) > 0 then
            done = done + 1
            progress = done / seconds
            if done >= seconds then
                progress = nil
                unit:Destroy()
                -- to a person if there is one close by, else to an AI ally
                local owner = ownerOf(near[1])
                for _, u in ipairs(near) do
                    local brain = ownerOf(u)
                    if brain.BrainType == 'Human' then owner = brain break end
                end
                if owner.BrainType ~= 'Human' and count(humans) > 0 then owner = humans[1] end
                transport = gift(CARRIER, owner:GetArmyIndex(), x, z, 0)
                transport:SetMaxHealth(9000 + 1500 * count(players))
                transport:SetHealth(transport, transport:GetMaxHealth())
                return
            end
        else
            done = math.max(0, done - 0.5)
            progress = done > 0 and done / seconds or nil
        end
    end
end

local function finalThread(s, unit)
    while not over and not guardian.Dead do WaitSeconds(1) end
    local x, z, seconds = s.x, s.z, EXTRACT_TIME
    local nextAttack = 0
    while not over do
        objective = 'Hold units next to the Core to extract it.'
        news('bien', 'The Core is yours to take', 'Keep a unit next to it for ' .. seconds .. ' seconds.', { x, FLOOR, z })
        extract(unit, x, z, seconds)
        if over then return end
        objective = 'Escort the Core Carrier to the elevator.'
        radio('COMMAND', 'We have it! The whole mountain is awake. Get that carrier to the elevator, now!')
        while not over and transport and not transport.Dead do
            x, z = unitXZ(transport)
            local ex, ez = unitXZ(elevator)
            if VDist2(x, z, ex, ez) < 14 then
                transport:SetCanTakeDamage(false)
                finish(true, 'The Core is on its way to the surface.')
                return
            end
            if GetGameTimeSeconds() > nextAttack then
                nextAttack = GetGameTimeSeconds() + FINAL_GAP / pace
                local s2 = closest(liveNests(), x, z, roomXZ)
                if s2 and count(pack) < 90 then nestAttack(s2, x, z, (10 + 2.5 * attacks) * strength()) end
            end
            WaitSeconds(1)
        end
        if over then return end
        -- destroyed: the Core stays where it fell, and is quicker to take again
        transport = nil
        unit = makeCore(math.floor(x / CELL) * CELL + 4, math.floor(z / CELL) * CELL + 4)
        x, z = unitXZ(unit)
        seconds = 15
        news('alerta', 'The carrier is down', 'The Core fell in the tunnel. Take it back.', { x, FLOOR, z })
    end
end

wakeVault = function(s)
    s.unit = makeCore(s.x, s.z)
    local bp = GUARDIANS[Random(1, 2)]
    guardian = spawn(bp, FAUNA, s.x, s.z + 13)
    local health = guardian:GetMaxHealth() * difficulty * (0.45 + 0.15 * count(players))
    guardian:SetMaxHealth(health)
    guardian:SetHealth(guardian, health)
    s.guards = release(squad(16 * strength(), 9), s.x, s.z - 12)
    objective = 'Beat the guardian of the Core.'
    ForkThread(guardianThread, s)
    ForkThread(finalThread, s, s.unit)
end

local function defeatThread()
    WaitSeconds(10)
    while not over do
        WaitSeconds(1)
        if count(playerUnits(categories.COMMAND)) == 0 then
            finish(false, 'The last commander has fallen.')
        elseif rushEnd and GetGameTimeSeconds() >= rushEnd then
            finish(false, 'Time is up: the mountain has collapsed.')
        end
    end
end

-- Everything the interface draws, once a second.
local function statusThread()
    while true do
        local claimed, total, marks = 0, 0, {}
        for _, s in ipairs(rooms) do
            if s.kind ~= 'nest' and s.kind ~= 'core' then
                total = total + 1
                if s.claimed then
                    claimed = claimed + 1
                elseif s.open then
                    table.insert(marks, { x = s.x, z = s.z, tipo = s.hostile and s.known and 'enemigo' or 'sala',
                        texto = s.known and TITLES[s.kind] or 'Unexplored cavern', progreso = s.claim > 0 and s.claim / CLAIM_TIME or nil })
                elseif survey and s.ring <= phase then
                    table.insert(marks, { x = s.x, z = s.z, tipo = 'oculta', texto = 'Hidden room' })
                end
            elseif s.kind == 'nest' and s.known and not s.dead then
                table.insert(marks, { x = s.x, z = s.z, tipo = 'enemigo', texto = 'Nest' })
            end
        end
        if elevator then
            local ex, ez = unitXZ(elevator)
            table.insert(marks, { x = ex, z = ez, tipo = 'ascensor', texto = 'ELEVATOR', grande = true, activo = transport and true or false })
        end
        if transport and not transport.Dead then
            local x, z = unitXZ(transport)
            table.insert(marks, { x = x, z = z, tipo = 'nucleo', texto = 'CORE CARRIER', grande = true, activo = true, unidad = transport:GetEntityId() })
        elseif core and core.found then
            local x, z = core.x, core.z
            if core.unit and guardian and guardian.Dead then x, z = core.x, core.z end
            table.insert(marks, { x = x, z = z, tipo = 'nucleo', texto = core.unlocked and 'THE CORE' or 'Sealed vault', grande = true, progreso = progress })
        end
        if guardian and not guardian.Dead and guardianMode ~= 'asleep' then
            local x, z = unitXZ(guardian)
            table.insert(marks, { x = x, z = z, tipo = 'enemigo', texto = guardianMode == 'hunt' and 'GUARDIAN (hunting)' or 'GUARDIAN' })
        end
        Sync.NPEstado = {
            ruido = math.floor(noise), nidos = count(liveNests()), tecnica = tech, salas = claimed, total = total,
            objetivo = objective, progreso = progress, final = transport and true or false, fase = phase,
            tiempo = rushEnd and math.max(0, math.floor(rushEnd - GetGameTimeSeconds())) or nil,
        }
        Sync.NPMarcas = marks
        if over then return end
        WaitSeconds(1)
    end
end

-- 11. Excavators --------------------------------------------------------------
-- Auto-tunnel: out of orders, an excavator goes on with the rock in front.
-- AI allies (M28AI and others) don't know they can dig, so the map drives
-- their excavators, and sends part of their army at the nests.

local function aiGoal(u)
    local x, z = unitXZ(u)
    local wanted = {}
    for _, s in ipairs(rooms) do
        if s.ring <= phase then
            if s.open and s.terminal and not s.claimed and not s.hostile then table.insert(wanted, s)
            elseif not s.open and s.kind ~= 'nest' and s.kind ~= 'core' then table.insert(wanted, s) end
        end
    end
    if count(wanted) == 0 and core.unlocked and not core.open then wanted = { core } end
    return closest(wanted, x, z, roomXZ)
end

local function driveExcavator(u)
    -- M28: leave this unit alone
    u.M28UnitSpecialMicroActive = true
    u.M28UnitTimeToResetMicro = GetGameTimeSeconds() + 60
    if u.EntityBeingReclaimed or u.NPBusy and GetGameTimeSeconds() < u.NPBusy then return end
    local s = aiGoal(u)
    if not s then return end
    u.NPBusy = GetGameTimeSeconds() + 6
    IssueClearCommands({ u })
    if s.open then
        IssueMove({ u }, { s.x + 3, FLOOR, s.z + 3 })
        return
    end
    for _, i in ipairs(findPath(cellOf(unitXZ(u)), cellOf(s.x, s.z)) or {}) do
        if not open[i] then
            if rock[i] and not rock[i]:BeenDestroyed() then
                IssueReclaim({ u }, rock[i])
                u.NPBusy = GetGameTimeSeconds() + 25
            end
            return
        end
    end
end

local function excavatorThread()
    while not over do
        WaitSeconds(0.5)
        for _, u in ipairs(playerUnits(categories.npl0101)) do
            if u.NPSpeed ~= digSpeed then
                u.NPSpeed = digSpeed
                u:SetBuildRate(20 * digSpeed)
            end
            local prop = u.EntityBeingReclaimed
            if u:GetAIBrain().BrainType ~= 'Human' then
                driveExcavator(u)
            elseif prop and prop.NPCasilla then
                if u.NPLast ~= prop.NPCasilla then
                    -- note the direction while digging
                    local x, z = unitXZ(u)
                    local cx, cz = centre(prop.NPCasilla)
                    local dx, dz = cx - x, cz - z
                    u.NPLast = prop.NPCasilla
                    if math.abs(dx) > math.abs(dz) then u.NPDir = { dx > 0 and 1 or -1, 0 } else u.NPDir = { 0, dz > 0 and 1 or -1 } end
                end
            elseif u.NPLast and u.TunelAuto and count(u:GetCommandQueue()) == 0 then
                local i = u.NPLast
                u.NPLast = nil
                if open[i] and not roomAt[i] then
                    local bx, bz = bxbz(i)
                    local j = (bz + u.NPDir[2]) * N + bx + u.NPDir[1]
                    if rock[j] and not rock[j]:BeenDestroyed() then IssueReclaim({ u }, rock[j]) end
                end
            elseif u.NPLast and open[u.NPLast] and u:IsUnitState('Moving') then
                u.NPLast = nil     -- the player sent it elsewhere
            end
        end
    end
end

local function aiArmyThread()
    while not over do
        WaitSeconds(25)
        for _, brain in ipairs(players) do
            if brain.BrainType ~= 'Human' then
                local army = {}
                for _, u in ipairs(brain:GetListOfUnits(categories.MOBILE * categories.LAND * categories.DIRECTFIRE - categories.COMMAND - categories.ENGINEER, false) or {}) do
                    if not u.Dead then table.insert(army, u) end
                end
                local x, z = brain:GetArmyStartPos()
                local goal
                if transport and not transport.Dead then
                    goal = transport:GetPosition()
                    if transport:GetArmy() == brain:GetArmyIndex() then IssueMove({ transport }, elevator:GetPosition()) end
                elseif guardian and not guardian.Dead then
                    goal = guardian:GetPosition()
                elseif core.open then
                    goal = { core.x, FLOOR, core.z + 6 }
                else
                    local seen = {}
                    for _, s in ipairs(rooms) do
                        if s.open and (s.kind == 'nest' and not s.dead or s.hostile and not s.claimed) then table.insert(seen, s) end
                    end
                    local s = closest(seen, x, z, roomXZ)
                    if s then goal = { s.x, FLOOR, s.z } end
                end
                -- two thirds go, the rest guards the base
                local group = {}
                for k = 1, math.floor(count(army) * 0.67) do
                    army[k].M28UnitSpecialMicroActive = true
                    army[k].M28UnitTimeToResetMicro = GetGameTimeSeconds() + 26
                    table.insert(group, army[k])
                end
                if goal and count(group) >= 5 then
                    IssueClearCommands(group)
                    IssueAggressiveMove(group, goal)
                else
                    for _, u in ipairs(group) do u.M28UnitSpecialMicroActive = nil end
                end
            end
        end
    end
end

-- 12. Start -------------------------------------------------------------------

local function marker(name)
    local m = Scenario.MasterChain._MASTERCHAIN_.Markers[name]
    return m and m.position
end

function OnPopulate()
    -- this script ends the game, not the lobby's victory option
    ScenarioInfo.Options.Victory = 'sandbox'
    -- no deposits for empty slots
    local present = {}
    for _, name in ListArmies() do present[name] = true end
    local markers = ScenarioUtils.GetMarkers()
    for k = 1, 8 do
        if not present['ARMY_' .. k] then
            for j = 1, 4 do markers['NP_M' .. k .. '_' .. j] = nil end
        end
    end
    ScenarioUtils.InitializeArmies()
end

-- What stays off all game: no flying or sailing underground, and what the
-- lobby options leave out.
local function banList()
    local cat = categories.AIR + categories.NAVAL + categories.NUKE
    if option('NPArty', 0) == 0 then
        -- FAF files the Fatboy under artillery; it is UEF's only land experimental.
        cat = cat + (categories.ARTILLERY - categories.uel0401)
    end
    if option('NPTML', 0) == 0 then
        cat = cat + categories.TACTICALMISSILEPLATFORM
        ScenarioFramework.RestrictEnhancements({ 'TacticalMissile', 'TacticalNukeMissile', 'Missile', 'BlastAttack_' })
    end
    if option('NPAA', 0) == 0 then
        cat = cat + (categories.ANTIAIR * (categories.LAND + categories.STRUCTURE) - categories.DIRECTFIRE - categories.COMMAND - categories.SUBCOMMANDER - categories.EXPERIMENTAL)
    end
    return cat
end

-- (Three functions, not one: the original game's Lua allows 32 upvalues each.)
local function setupArmies()
    difficulty = ({ 0.65, 1, 1.4, 1.9 })[option('NPDificultad', 2)] or 1
    noiseFactor = option('NPRuido', 1)
    pace = option('NPRitmo', 1)
    local minutes = option('NPModo', 0)
    if minutes > 0 then rushEnd = minutes * 60 end

    for _, brain in ipairs(ArmyBrains) do
        if brain.Name == FAUNA then
            faunaArmy = brain:GetArmyIndex()
        elseif brain.Name == COLONY then
            colonyArmy = brain:GetArmyIndex()
        elseif not ArmyIsCivilian(brain:GetArmyIndex()) then
            table.insert(players, brain)
            if brain.BrainType == 'Human' then table.insert(humans, brain) end
        end
    end
    SetIgnoreArmyUnitCap(faunaArmy, true)
    SetIgnoreArmyUnitCap(colonyArmy, true)
    SetArmyColor(FAUNA, 200, 60, 30)
    SetArmyColor(COLONY, 210, 200, 170)
    SetAlliance(faunaArmy, colonyArmy, 'Neutral')
    banned = banList()
    for _, a in ipairs(players) do
        local ia = a:GetArmyIndex()
        for _, b in ipairs(players) do
            if a ~= b then SetAlliance(ia, b:GetArmyIndex(), 'Ally') end
        end
        SetAlliance(ia, faunaArmy, 'Enemy')
        SetAlliance(ia, colonyArmy, 'Ally')
        ScenarioFramework.AddRestriction(ia, banned + categories.TECH2 + categories.TECH3 + categories.EXPERIMENTAL)
    end
end

local function setupWorld()
    -- the grid comes from the terrain itself: open where the map is already low
    local cave = {}
    for i = 0, N * N - 1 do
        local x, z = centre(i)
        if GetTerrainHeight(x, z) < FLOOR + 4 then
            open[i] = true
            table.insert(cave, i)
        end
    end
    for _, i in ipairs(cave) do
        local x, z = centre(i)
        decal(x, z, 'np_suelo', 13)
    end
    placeRooms()
    placeRocks(cave)
    ScenarioFramework.SetPlayableArea({ x0 = AREA[1][1] * CELL - 8, y0 = AREA[1][1] * CELL - 8, x1 = AREA[1][2] * CELL + 16, y1 = AREA[1][2] * CELL + 16 }, false)

    local a = marker('ASCENSOR')
    elevator = gift(ELEVATOR_BP, COLONY, a[1], a[3])
    elevator:SetCanTakeDamage(false)
    elevator:SetCanBeKilled(false)
    elevator:SetReclaimable(false)
    elevator:SetCapturable(false)
    elevator:SetCustomName('Elevator')
    import('/lua/objectivearrow.lua').ObjectiveArrow({ AttachTo = elevator, Size = 0.9 })
    for _, brain in ipairs(players) do
        local p = marker(brain.Name)
        if p then
            for k = -1, 1, 2 do spawn(EXCAVATOR, brain:GetArmyIndex(), p[1] + k * 4, p[3] + (p[3] < 260 and -6 or 6), 3.14) end
        end
    end
end

local function startThreads()
    local a = marker('ASCENSOR')
    ForkThread(function()
        WaitSeconds(2)
        cutscene({
            shot(a[1], a[3], 70, 4, 'The elevator: your only way out, and where the Core must go'),
            shot(a[1] + 88, a[3], 90, 4, 'Reclaim the boulders in the walls to dig'),
            shot(a[1], a[3], 330, 3, 'Rooms are hidden in the rock all around you'),
        })
        WaitSeconds(13)
        radio('COMMAND', 'You are on your own down there, commander. Somewhere in this mountain there is a power core. Find the Archives, open its vault, and bring it back to the elevator.')
        WaitSeconds(10)
        news('bien', 'First steps', 'Order an excavator to reclaim a boulder: it will tunnel straight on by itself.')
        news('eco', 'Mind the noise', 'Digging makes noise. When the bar is full, the closest nest digs a tunnel to you.')
    end)
    ForkThread(statusThread)
    ForkThread(noiseThread)
    ForkThread(packThread)
    ForkThread(claimThread)
    ForkThread(breachThread)
    ForkThread(excavatorThread)
    ForkThread(aiArmyThread)
    ForkThread(defeatThread)
end

function OnStart(self)
    if not __blueprints[EXCAVATOR] then
        WARN('DEEPCORE: the Deep Core mod is not active')
        ForkThread(function()
            WaitSeconds(1)
            local d = import('/lua/SimDialogue.lua').Create('This map needs the Deep Core mod.\n\nLeave, turn it on in the mod manager and start again.', { 'OK' }, 'center')
            d.OnButtonPressed = function(dialog) dialog:Destroy() end
        end)
        return
    end

    setupArmies()
    setupWorld()
    startThreads()
end

-- For the automated tests (--script): a look at what this file holds.
function NPPrueba()
    return {
        rooms = rooms, rock = rock, open = open, players = players, centre = centre, cellOf = cellOf,
        openRoom = openRoom, findPath = findPath, dig = dig, burrow = burrow,
        core = function() return core end,
        noise = function() return noise end,
        transport = function() return transport end,
        guardian = function() return guardian, guardianMode end,
        pack = function() return count(alive(pack)) end,
        over = function() return over end,
        phase = function() return phase end,
        elevator = function() return elevator end,
        rush = function() return rushEnd end,
    }
end
