-- DEEP CORE: a co-op digging campaign for 1-8 players.
--
-- The map is solid rock with one cave in the middle. The rock is a grid of 8x8
-- cells. Every closed cell next to open ground holds a boulder: reclaim it (or
-- blow it up) and the cell opens, the terrain drops with FlattenMapRect and new
-- boulders appear behind it.
--
-- Campaign: 1) find and claim the T2 Archive near the base, 2) the map expands:
-- find the T3 Archive in the outer ring, 3) the vault opens: beat the guardian,
-- extract the Core and escort it back to the elevator. Meanwhile the fauna
-- wants the Archives and relics back, and when the countdown ends the Reaping
-- begins.
--
-- Contents, in order:
--   1. Settings       numbers to tune
--   2. Helpers        messages, units, players, votes
--   3. Grid           open cells and how the terrain drops
--   4. Rocks          the boulders you reclaim
--   5. Noise
--   6. Rooms          random placement, and claiming them
--   7. Rewards        what each room gives
--   8. Fauna          nests, tunnels, breaches; Archives and relics to hold
--   9. Guardian       and the champions, the Reaping and the countdown
--  10. Core           extraction, carrier, elevator, victory and defeat
--  11. Excavators     auto-tunnel, and digging for AI allies (M28...)
--  12. Start          OnPopulate and OnStart
--
-- Functions without `local` belong to this map's own environment: Lua allows
-- 200 locals per file, and this one has more.
--
-- Deterministic: all randomness is Random(), and no result depends on pairs()
-- order, so every player simulates the same game. The engine starts a
-- one-player skirmish with the same random numbers every time, so the
-- interface sends a different number at the start (see `seed`).

local ScenarioUtils = import('/lua/sim/ScenarioUtilities.lua')
local ScenarioFramework = import('/lua/ScenarioFramework.lua')
local Entity = import('/lua/sim/Entity.lua').Entity
local Game = import('/lua/game.lua')
local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')

-- 1. Settings -----------------------------------------------------------------

local CELL = 8                 -- side of a cell
local N = 128                  -- cells per side (1024 / 8)
local FLOOR = 20               -- height of cave floors
local MID = 64                 -- the elevator's cell (both axes)
-- diggable cells in each phase, both axes; the second one by map size
local AREA = { { 44, 83 }, { 34, 93 } }
local WIDE = { 6, 121 }        -- phase 2 on the 20x20 map

local FAUNA, COLONY = 'ARMY_9', 'ARMY_10'
local MOD = '/mods/nucleo_profundo_mod'
local EXCAVATOR, CARRIER, CORE, NEST = 'npl0101', 'npl0201', 'npb0101', 'npb0201'
local ARCHIVE, RELIC = 'npb0401', 'npb0301'
local ELEVATOR_BP = 'ueb0304'

-- Work to dig a cell: seconds = work / build power.
-- T1 engineer 5, commander 10, excavator 20.
local ROCKS = {
    normal = { bp = MOD .. '/props/NP_Roca/NP_Roca_prop.bp',         work = 90,  mass = 8,  health = 2500 },
    hard   = { bp = MOD .. '/props/NP_RocaDura/NP_RocaDura_prop.bp', work = 160, mass = 16, health = 6000 },
    rich   = { bp = MOD .. '/props/NP_RocaRica/NP_RocaRica_prop.bp', work = 120, mass = 80, health = 2500 },
}

-- Ore crates: how much mass each one holds.
local CRATE = {
    start = 1000,              -- two next to every commander
    lost = 1500,               -- hidden in the rock
    store = { 2000, 3500 },    -- in an ore store, by ring
    chance = 0.03,             -- of finding a lost one behind a boulder
}

local NOISE_ENGINEER, NOISE_EXCAVATOR, NOISE_BLAST, NOISE_ROOM = 2, 5, 7, 6
local NOISE_DECAY = 0.5        -- per second
local NOISE_AFTER_ATTACK = 30
local ATTACK_GAP = 60          -- least seconds between two noise attacks

local CLAIM_TIME = 6           -- seconds next to a terminal
local EXTRACT_TIME = 40        -- seconds next to the Core
local FINAL_GAP = 40           -- seconds between attacks while the Core travels

local FLIP_TIME = 10           -- seconds alone next to a relic to take it
local CHAMPION_FIRST = 540     -- seconds until the first champion
local CHAMPION_GAP = { 240, 330 }
local START_VOTE, RELIC_VOTE = 25, 15

local BREACH_FIRST = 150       -- seconds until the first breach
local BREACH_GAP = { 75, 115 } -- seconds between breaches (divided by the pace)

-- The brood: what each creature costs, to spend an attack's strength, the
-- levels it comes at, and how many of the ones that help go in one group.
local CREATURES = {
    { bp = 'chl0101', cost = 1,   from = 1,  to = 6 },
    { bp = 'chl0103', cost = 1.6, from = 1,  to = 9 },
    { bp = 'chl0105', cost = 1.6, from = 2,  to = 12, max = 1 },
    { bp = 'chl0203', cost = 2.5, from = 3,  to = 14, max = 4 },
    { bp = 'chl0201', cost = 3.2, from = 3,  to = 16 },
    { bp = 'chl0202', cost = 4.8, from = 4,  to = 18 },
    { bp = 'chl0206', cost = 3.5, from = 5,  to = 99, max = 1 },
    { bp = 'chl0207', cost = 3.5, from = 5,  to = 99, max = 1 },
    { bp = 'chl0303', cost = 9,   from = 7,  to = 99 },
    { bp = 'chl0304', cost = 9,   from = 8,  to = 99, max = 2 },
    { bp = 'chl0305', cost = 15,  from = 9,  to = 99 },
}

-- Rooms by ring (1: around the base, 2: the outer ring, after the expansion).
-- `always` are in every game; the rest are drawn, so no two mountains are alike.
local ROOMS = {
    { always = { 'archive2', 'nest', 'nest', 'vein', 'relic' }, drawn = 4,
      from = { 'vein', 'vein', 'reactor', 'reactor', 'ruin', 'ruin', 'outpost', 'outpost', 'relic', 'nest' } },
    { always = { 'archive3', 'nest', 'nest', 'relic', 'vein' }, drawn = 7,
      from = { 'vein', 'vein', 'relic', 'relic', 'reactor', 'ruin', 'ruin', 'outpost', 'outpost', 'nest', 'nest' } },
}
local WIDE_DRAWN = 14          -- more of them in the outer ring of the 20x20 map

-- 2. Helpers ------------------------------------------------------------------

local players = {}             -- the players' brains, in slot order
local humans = {}
local faunaArmy, colonyArmy = 0, 0
local difficulty, noiseFactor, pace = 1, 1, 1
local faunaBrain
-- What changes during the game and more than one section needs.
local G = {
    power = {},                -- [relic] = 'players' or 'fauna'
    noiseBase = 1,
    bossPower = 1,             -- grows with every Archive lost
    lost = 0,                  -- Archives lost
    deadline = nil,            -- game time when the countdown ends
    reaping = false,
    ready = false,             -- the rooms are placed
}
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

-- Votes: everybody sees a window with one or more rows of choices. Ties, and
-- rows nobody voted on, go to the row's `default`. `done` gets the choices.
local ballots = { queue = {}, id = 0 }

local function tally(v)
    local r, votes = {}, {}
    for k, row in ipairs(v.rows) do
        local n = {}
        for c = 1, count(row.choices) do n[c] = 0 end
        for _, brain in ipairs(humans) do
            local b = v.ballots[brain:GetArmyIndex()]
            if b and b[k] then n[b[k]] = n[b[k]] + 1 end
        end
        local best = row.default
        for c = 1, count(row.choices) do if n[c] > n[best] then best = c end end
        r[k], votes[k] = best, n
    end
    return r, votes
end

local function runVotes()
    while count(ballots.queue) > 0 do
        local v = table.remove(ballots.queue, 1)
        ballots.id = ballots.id + 1
        v.id, v.ballots, v.ready = ballots.id, {}, {}
        ballots.now = v
        for left = v.seconds, 1, -1 do
            local result, votes = tally(v)
            Sync.NPVoto = { id = v.id, titulo = v.title, texto = v.text, filas = v.rows, votos = votes, gana = result, segundos = left }
            WaitSeconds(1)
            local missing = 0
            for _, brain in ipairs(humans) do
                if not v.ready[brain:GetArmyIndex()] and not brain:IsDefeated() then missing = missing + 1 end
            end
            if missing == 0 then break end
        end
        ballots.now = nil
        local result = tally(v)
        Sync.NPVoto = { id = v.id, fin = true }
        v.done(result)
        WaitSeconds(0.5)
    end
    ballots.running = false
end

local function callVote(title, text, rows, seconds, done)
    if count(humans) == 0 or option('NPVoto', 1) ~= 1 then
        local r = {}
        for k, row in ipairs(rows) do r[k] = row.default end
        done(r)
        return
    end
    table.insert(ballots.queue, { title = title, text = text, rows = rows, seconds = seconds, done = done })
    if not ballots.running then
        ballots.running = true
        ForkThread(runVotes)
    end
end

-- What the interface sends (see hook/lua/SimCallbacks.lua in the mod).
function NPCallback(data)
    if data.que == 'semilla' and not G.seed then
        G.seed = math.mod(math.floor(math.abs(tonumber(data.valor) or 1)), 4999) + 1
    elseif data.que == 'voto' and ballots.now and ballots.now.id == data.id and OkayToMessWithArmy(data.army) then
        local v = ballots.now
        local row = v.rows[data.fila]
        if row and row.choices[data.opcion] then
            v.ballots[data.army] = v.ballots[data.army] or {}
            v.ballots[data.army][data.fila] = data.opcion
        end
        if data.listo then v.ready[data.army] = true end
    end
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
    return math.min(1, math.max(math.abs(bx - MID), math.abs(bz - MID)) / (AREA[2][2] - MID + 1))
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
                local key = z * 2048 + x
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

local function crate(x, z, mass)
    local p = CreatePropHPR(MOD .. '/props/NP_Caja/NP_Caja_prop.bp', x, FLOOR, z, Random(0, 359), 0, 0)
    p:SetMaxReclaimValues(1, mass, 0)
    return p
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
local lastX, lastZ = 516, 516  -- where the last digging was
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
        if unit and unit:GetAIBrain().BrainType ~= 'Human' then G.aiNext = GetGameTimeSeconds() + 55 end
        openRoom(roomAt[i], unit)
    else
        dig({ i })
        echo(i)
        if Random() < CRATE.chance then
            crate(x, z, CRATE.lost)
            news('bien', 'Lost crate', 'An ore crate from the first expedition was buried here. Reclaim it: ' .. CRATE.lost .. ' mass.', { x, FLOOR, z })
        end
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
    vein = 'Ore store', reactor = 'Geothermal vent', ruin = 'Expedition ruins', nest = 'A nest!', relic = 'Relic chamber',
    archive2 = 'T2 Archive', archive3 = 'T3 Archive', outpost = 'Lost colony', core = 'THE VAULT',
}
local FLOORS = {
    vein = 'np_suelo_veta', reactor = 'np_suelo_veta', ruin = 'np_suelo_metal', nest = 'np_suelo_nido', relic = 'np_suelo_veta',
    archive2 = 'np_suelo_metal', archive3 = 'np_suelo_metal', outpost = 'np_suelo_metal', core = 'np_suelo_veta',
}

local function ringOf(bx, bz, radius)
    local d = math.max(math.abs(bx - MID), math.abs(bz - MID))
    if bx - radius > AREA[1][1] and bx + radius < AREA[1][2] and bz - radius > AREA[1][1] and bz + radius < AREA[1][2] then return 1 end
    if d - radius > AREA[1][2] - MID then return 2 end
    return 0
end

local function fits(bx, bz, radius, gap)
    local lo, hi = AREA[2][1] + 1, AREA[2][2] - 1
    if bx - radius < lo or bz - radius < lo or bx + radius > hi or bz + radius > hi then return false end
    local r = radius + gap
    for z = math.max(0, bz - r), math.min(N - 1, bz + r) do
        for x = math.max(0, bx - r), math.min(N - 1, bx + r) do
            local i = z * N + x
            if open[i] or roomAt[i] then return false end
        end
    end
    return true
end

-- The random numbers of the layout: the engine's, stirred with the game's seed.
local salt = 0
local function roll(a, b)
    salt = math.mod(salt * 31 + 17 + (G.seed or 0) * 101, 99991)
    return a + math.mod(Random(0, 99999) + salt, b - a + 1)
end

local function newRoom(kind, ring, bx, bz, radius)
    local s = { id = count(rooms) + 1, kind = kind, ring = ring, bx = bx, bz = bz, radius = radius,
        x = bx * CELL + 4, z = bz * CELL + 4, cells = {}, claim = 0 }
    for z = bz - radius, bz + radius do
        for x = bx - radius, bx + radius do
            local dx, dz = x - bx, z - bz
            local rough = (kind == 'core') and 0 or roll(0, 999) / 1000 * radius * 0.9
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
    local radius = (kind == 'core') and 4 or ((kind == 'nest' or kind == 'outpost') and 3 or roll(2, 3))
    local lo, hi = AREA[ring][1] + 3, AREA[ring][2] - 3
    for gap = 3, 1, -1 do
        for _ = 1, 90 do
            local bx, bz = roll(lo, hi), roll(lo, hi)
            -- on the 20x20 map, the T3 Archive is not in the far corners
            local far = kind == 'archive3' and math.max(math.abs(bx - MID), math.abs(bz - MID)) > 40
            if not far and ringOf(bx, bz, radius) == ring and fits(bx, bz, radius, gap) then return newRoom(kind, ring, bx, bz, radius) end
        end
        if kind ~= 'core' then radius = 2 end
    end
    LOG('DEEPCORE: no space for ' .. kind .. ' in ring ' .. ring)
end

local function placeRooms()
    -- anywhere in the outer ring: a different side of the map every game
    core = placeRoom('core', 2)
    local relicRooms = 0
    local function add(kind, ring)
        if kind == 'outpost' and option('NPCivil', 1) == 0 then kind = 'vein' end
        if kind == 'relic' then
            relicRooms = relicRooms + 1
            if relicRooms > 6 then kind = 'vein' end
        end
        placeRoom(kind, ring)
    end
    for ring, list in ipairs(ROOMS) do
        for _, kind in ipairs(list.always) do add(kind, ring) end
        for _ = 1, list.drawn + (ring == 2 and G.size == 20 and WIDE_DRAWN or 0) do
            add(list.from[roll(1, count(list.from))], ring)
        end
    end
    -- more players, more rooms
    for k = 3, count(players) do
        add('vein', math.mod(k, 2) + 1)
        add(math.mod(k, 2) == 0 and 'nest' or 'relic', 2)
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
function claimThread()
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

local function vent(x, z)
    x, z = math.floor(x) + 0.5, math.floor(z) + 0.5
    CreateResourceDeposit('Hydrocarbon', x, FLOOR, z, 3)
    CreatePropHPR('/env/common/props/hydrocarbonDeposit01_prop.bp', x, FLOOR, z, Random(0, 360), 0, 0)
    CreateSplat({ x, FLOOR, z }, 0, '/env/common/splats/hydrocarbon_marker.dds', 6, 6, 200, 0, -1, 0)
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

local relics = { 'drills', 'dampers', 'tap', 'plating', 'forge', 'survey' }
local survey = false

-- Each relic works for whoever holds it.
local RELICS = {
    drills =  { name = 'Diamond drills', good = 'Excavators dig 50 % faster.', bad = 'Your excavators dig 30 % slower.' },
    dampers = { name = 'Sound dampers', good = 'Digging makes 40 % less noise.', bad = 'Digging makes 40 % more noise.' },
    tap =     { name = 'Core tap', good = '+4 mass and +80 energy per second for every player.', bad = 'Every nest breeds 50 % faster.' },
    plating = { name = 'Deep alloy', good = '+6000 health for every commander.', bad = 'Newborn creatures have 30 % more health.' },
    forge =   { name = 'War forge', good = 'Every minute it builds a unit for each player.', bad = 'Every minute it sends a pack against you.' },
    survey =  { name = 'Survey charts', good = 'Every hidden room is marked on the map.', bad = 'They know where you are: more breaches.' },
}
local FORGED = { 'uel0201', 'uel0202', 'uel0303' }   -- by tech

REWARD = {
    vein = function(s)
        local n, mass = 2 + s.ring + math.floor(count(players) / 3), CRATE.store[s.ring]
        for k = 0, n - 1 do
            local a = 6.2832 * k / n
            crate(s.x + math.cos(a) * 7, s.z + math.sin(a) * 7, mass)
        end
        -- somewhere to keep it (GiveStorage replaces what it gave before)
        G.store = (G.store or 0) + 1000 * s.ring
        for _, brain in ipairs(players) do brain:GiveStorage('MASS', G.store) end
        everyone('MASS', 150 * s.ring)
        return n .. ' ore crates. Reclaim them: ' .. mass .. ' mass each. Every player can store ' .. 1000 * s.ring .. ' more mass.'
    end,

    reactor = function(s)
        vent(s.x, s.z)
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

    relic = function(s, unit)
        if count(relics) == 0 then
            everyone('MASS', 1000)
            return '1000 mass for every player.'
        end
        NPRaiseRelic(s, unit)
        -- two dormant powers: the players choose, the other goes back in the bag
        local a = table.remove(relics, Random(1, count(relics)))
        local b = count(relics) > 0 and table.remove(relics, Random(1, count(relics))) or nil
        local function wake(id)
            s.relic = id
            s.title = RELICS[id].name
            s.point:SetCustomName(s.title)
            G.power[id] = s.owner
            NPPowers()
            news('bien', RELICS[id].name, s.owner == 'players' and RELICS[id].good or RELICS[id].bad, { s.x, FLOOR, s.z })
        end
        if not b then
            wake(a)
            return RELICS[a].name .. '. Keep somebody there: the creatures will want it back.'
        end
        callVote('Relic chamber', 'Which power should it give?', { {
            label = 'Power', default = Random(1, 2),
            choices = { RELICS[a].name, RELICS[b].name }, help = { RELICS[a].good, RELICS[b].good },
        } }, RELIC_VOTE, function(result)
            table.insert(relics, result[1] == 1 and b or a)
            wake(result[1] == 1 and a or b)
        end)
        return 'Two powers sleep here, and only one can wake. Keep somebody there: the creatures will want it back.'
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

    archive2 = function(s, unit) return NPArchive(s, 2, unit) end,
    archive3 = function(s, unit) return NPArchive(s, 3, unit) end,
}

local HOUSES = { 'uec1101', 'uec1301', 'uec1501', 'uac1101', 'uac1301', 'urc1101', 'urc1301', 'xsc1101', 'xsc1301' }

FOUND = {
    text = function(s)
        if s.kind == 'nest' then return 'It breeds, it jams radar and it fights back. Destroy it: every nest you kill makes all attacks weaker.' end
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

local function minutes() return GetGameTimeSeconds() / 60 end

local function faunaLevel()
    return 1 + math.floor(GetGameTimeSeconds() / 240) + (tech - 1)
end

-- Every player adds enemies, but fewer than the first one: alone it is
-- possible, with two or more it is easier for each.
local function strength()
    return difficulty * (0.3 + 0.5 * count(players))
end

-- Every nest killed takes 12 % off all attacks.
local function weakened() return math.max(0.4, 1 - 0.12 * nestsKilled) end

-- Spends `force` on creatures allowed at `level`; `only` limits it to one kind.
local function squad(force, level, only)
    local list, n = {}, {}
    while force > 0 and count(list) < 40 do
        local choices = {}
        for _, c in ipairs(CREATURES) do
            if (only and c.bp == only or not only and level >= c.from and level <= c.to and (n[c.bp] or 0) < (c.max or 99)) and c.cost <= force + 0.7 then
                table.insert(choices, c)
            end
        end
        if count(choices) == 0 then break end
        local c = choices[Random(1, count(choices))]
        table.insert(list, c.bp)
        n[c.bp] = (n[c.bp] or 0) + 1
        force = force - c.cost
    end
    return list
end

local function toughen(u, factor)
    local h = u:GetMaxHealth() * factor
    u:SetMaxHealth(h)
    u:SetHealth(u, h)
end

-- `goal` is a room: these creatures go for its Archive or relic first.
local function release(list, x, z, goal)
    local r = {}
    for k, bp in ipairs(list) do
        local a = k * 2.4
        local d = 2 + 1.1 * math.sqrt(k)
        local u = spawn(bp, FAUNA, x + math.cos(a) * d, z + math.sin(a) * d, a)
        if G.power.plating == 'fauna' then toughen(u, 1.3) end
        u.NPGoal = goal
        u.NPWild = true            -- nobody commands it: it may do as it likes
        table.insert(r, u)
    end
    return r
end

local function hunt(list)
    for _, u in ipairs(alive(list)) do table.insert(pack, u) end
end

-- The ones that take orders now: not those that help (they follow the others),
-- nor any that is busy with something of its own.
local HELPERS = categories.CHTHON * categories.SUPPORT
local function led(list)
    local r, now = {}, GetGameTimeSeconds()
    for _, u in ipairs(alive(list)) do
        if not u.Hidden and (u.NPOwnWay or 0) < now and not EntityCategoryContains(HELPERS, u) then table.insert(r, u) end
    end
    return r
end

local function faunaCount()
    return faunaBrain:GetCurrentUnits(categories.MOBILE)
end
-- Enough of them for now: nothing but the defence of a nest adds more.
local function crowded() return faunaCount() > (32 + 9 * count(players)) * (0.6 + 0.4 * difficulty) end

-- What the creatures' own scripts need from the map.
Chthon.Hooks.Blocked = function(x, z) return not open[cellOf(x, z)] end
Chthon.Hooks.Full = function(army) return army == faunaArmy and crowded() end
Chthon.Hooks.Born = function(child, army)
    if army ~= faunaArmy then return end
    child.NPWild = true
    hunt({ child })
end

-- Nests. One that nobody has disturbed breeds a T1 creature now and then, and
-- keeps them. Once awake it breeds much more and sends out what doesn't fit.
-- While it is hurt or has player units in its room, it defends itself.

local function nestCap(s) return 4 + 2 * s.ring + 2 * count(players) end

fillNest = function(s)
    if s.nest then return end
    s.nest = spawn(NEST, FAUNA, s.x, s.z)
    toughen(s.nest, 0.7 * s.ring * (0.7 + 0.3 * count(players)) * math.max(1, difficulty))
    s.nest:SetReclaimable(false)
    s.nest:SetCapturable(false)
    s.nest:AddUnitCallback(function() s.dead = true end, 'OnKilled')
    s.lastHealth = s.nest:GetHealth()
    s.guards = release(squad((3 + 5 * (s.ring - 1)) * strength(), math.max(s.ring * 2 - 1, faunaLevel())), s.x, s.z)
    -- what it bred while nobody knew about it
    for _, u in ipairs(release(squad(s.stock or 0, 1), s.x, s.z)) do table.insert(s.guards, u) end
    s.stock = 0
    s.nextWave = GetGameTimeSeconds() + 20
end

wakeNest = function(s) s.awake = true end

local function liveNests()
    local r = {}
    for _, s in ipairs(rooms) do
        if s.kind == 'nest' and not s.dead and s.ring <= phase then table.insert(r, s) end
    end
    return r
end

-- `share`: awake nests split what they breed, so many of them don't add up.
function nestTick(s, now, share)
    local hive = pace * (G.power.tap == 'fauna' and 1.5 or 1)
    if not s.nest then
        -- closed: it only fills up
        if now > (s.nextBrood or 60) then
            s.nextBrood = now + 40 / hive
            s.stock = math.min(nestCap(s) - 3, (s.stock or 0) + 1)
        end
        return
    end
    s.guards = alive(s.guards)
    local intruders = playerUnits(categories.ALLUNITS - categories.WALL, s.x, s.z, s.radius * CELL + 8)
    local health = s.nest:GetHealth()
    if health < s.lastHealth - 1 or count(intruders) > 0 then
        s.alarm = now + 12
        s.awake = true
        s.known = true
    end
    s.lastHealth = health
    local alarm = s.alarm and now < s.alarm
    if alarm and now > (s.nextWave or 0) then
        s.nextWave = now + 45 / hive
        news('alerta', 'The nest fights back', 'It hatches everything it has. More keep coming while you attack it.', { s.x, FLOOR, s.z })
        for _, u in ipairs(release(squad((4 + 0.45 * minutes()) * strength() * weakened(), faunaLevel()), s.x, s.z)) do table.insert(s.guards, u) end
    end
    if now > (s.nextBrood or 0) and not crowded() then
        if alarm then
            s.nextBrood = now + 12 / hive
            for _, u in ipairs(release(squad((1 + 0.06 * minutes()) * strength(), faunaLevel()), s.x, s.z)) do table.insert(s.guards, u) end
        elseif s.awake then
            s.nextBrood = now + 24 / hive
            for _, u in ipairs(release(squad((0.9 + 0.035 * minutes()) * strength() * share, faunaLevel()), s.x, s.z)) do table.insert(s.guards, u) end
        else
            s.nextBrood = now + 40 / hive
            if count(s.guards) < nestCap(s) then table.insert(s.guards, release({ 'chl0101' }, s.x, s.z)[1]) end
        end
    end
    if count(s.guards) == 0 then return end
    if alarm then
        local t = closest(count(intruders) > 0 and intruders or playerUnits(categories.ALLUNITS - categories.WALL, s.x, s.z, 70), s.x, s.z, unitXZ)
        if t then
            local guards = led(s.guards)
            IssueClearCommands(guards)
            IssueAggressiveMove(guards, t:GetPosition())
        end
    elseif count(s.guards) > nestCap(s) then
        -- no room for more: half of them leave to hunt
        local out = {}
        for _ = 1, math.floor(count(s.guards) / 2) do table.insert(out, table.remove(s.guards)) end
        hunt(out)
    end
end

function nestThread()
    while not over do
        WaitSeconds(4)
        local now = GetGameTimeSeconds()
        local awake = 0
        for _, s in ipairs(rooms) do if s.awake and not s.dead then awake = awake + 1 end end
        for _, s in ipairs(rooms) do
            if s.kind == 'nest' and not s.dead and (s.open or s.ring <= phase) then nestTick(s, now, 1 / math.sqrt(math.max(1, awake))) end
        end
    end
end

-- A dying nest lets go of living bombs: more and more with the tier.
function deathThroes(s)
    local tier = math.min(3, math.max(tech, s.ring))
    local n = ({ 2, 5, 9 })[tier] + math.floor(count(players) * ({ 0.5, 1, 1.5 })[tier] * difficulty)
    local list = {}
    for _ = 1, n do table.insert(list, 'chl0203') end
    local bombs = release(list, s.x, s.z)
    for _, u in ipairs(bombs) do u:SetSpeedMult(1.15) end
    hunt(bombs)
    hunt(s.guards or {})
    s.guards = {}
end

-- Cheapest way through the grid (A* with a heap): open ground is cheap, rock
-- costs more, and rooms nobody has found are avoided if possible.
local function findPath(from, to)
    local cost, prev, done = { [from] = 0 }, {}, {}
    local tox, toz = bxbz(to)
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
                        push(c + 0.35 * (math.abs(nx - tox) + math.abs(nz - toz)), j)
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
-- `goal` is the Archive or relic they are after, if any.
local function nestAttack(s, x, z, force, goal)
    attacks = attacks + 1
    lastAttack = GetGameTimeSeconds()
    s.awake = true
    local list = squad(force * weakened(), faunaLevel())
    ForkThread(function()
        if not s.open then openRoom(s, nil, true) end
        local path = findPath(cellOf(s.x, s.z), cellOf(x, z)) or {}
        local closed = closedOn(path)
        news('alerta', goal and 'They want the ' .. goal.title or closed > 0 and 'Something is digging towards you' or 'They are coming through the tunnels',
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
        hunt(release(list, s.x, s.z, goal))
    end)
end

local KINDS = {
    { name = 'Breach!', text = 'The wall is giving way to the ' },
    { name = 'Swarm!', text = 'Dozens of small ones to the ', only = 'chl0101', force = 0.8 },
    { name = 'Hounds!', text = 'A pack of Lurchers to the ', only = 'chl0201', force = 0.85, from = 4 },
    { name = 'Living bombs!', text = 'Cinder Ticks to the ', only = 'chl0203', force = 0.8, from = 4 },
    { name = 'Stampede!', text = 'A herd of Rambacks to the ', only = 'chl0202', force = 1, from = 6 },
}

-- Something breaks through a wall 5 to 9 cells from (tx, tz).
local function breach(tx, tz, where, force, goal)
    local bx, bz = bxbz(cellOf(tx, tz))
    local spot = nil
    for _ = 1, 40 do
        local nx, nz = bx + Random(-9, 9), bz + Random(-9, 9)
        local i = nz * N + nx
        local d = math.max(math.abs(nx - bx), math.abs(nz - bz))
        if d >= 5 and diggable(nx, nz) and not open[i] and not roomAt[i] then spot = i break end
    end
    if not spot then return false end
    local kind = KINDS[Random(1, count(KINDS))]
    if faunaLevel() < (kind.from or 1) then kind = KINDS[1] end
    local list = squad(force * (kind.force or 1), faunaLevel(), kind.only)
    local x, z = centre(spot)
    news('alerta', kind.name, kind.text .. bearing(tx, tz, x, z) .. ' of ' .. where .. '.', { x, FLOOR, z })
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
        if over then return true end
        if not open[i] then
            local px, pz = centre(i)
            dust(px, pz, 1.2)
            burrow({ i })
            WaitSeconds(0.5)
        end
    end
    hunt(release(list, x, z, goal))
    return true
end

-- Breaches: every minute or two something breaks through a wall close to the
-- players, whether they are digging or not.
function breachThread()
    WaitSeconds(BREACH_FIRST)
    while not over do
        local targets = playerUnits(categories.STRUCTURE + categories.COMMAND + categories.npl0101 - categories.WALL)
        if count(targets) > 0 and not crowded() then
            local t = targets[Random(1, count(targets))]
            local tx, tz = unitXZ(t)
            breach(tx, tz, EntityCategoryContains(categories.COMMAND, t) and 'a commander' or 'the base',
                (3.5 + 0.75 * minutes()) * strength() * weakened(), t.NPRoom)
        end
        WaitSeconds(Random(BREACH_GAP[1], BREACH_GAP[2]) / pace * (G.power.survey == 'fauna' and 0.75 or 1))
    end
end

-- Archives and relics in the players' hands: what the fauna wants back.
local function heldPoints()
    local r = {}
    for _, s in ipairs(rooms) do
        if s.point and s.owner == 'players' then table.insert(r, s) end
    end
    return r
end

-- An attack at a point: from the closest nest, or through a wall beside it.
local function assault(s, force)
    if not s.point or s.owner ~= 'players' or over or crowded() then return end
    local nest, d = closest(liveNests(), s.x, s.z, roomXZ)
    if nest and d < 30 * CELL then
        nestAttack(nest, s.x, s.z, force, s)
    else
        breach(s.x, s.z, 'the ' .. s.title, force * weakened(), s)
    end
end

-- Right after a capture, three waves; later, a raid now and then.
function siege(s)
    ForkThread(function()
        for k = 1, 3 do
            WaitSeconds(k == 1 and 20 or 50)
            assault(s, (2 + 1.2 * k + 0.35 * minutes()) * strength() * (s.level and 1 or 0.7))
        end
    end)
end

function raidThread()
    WaitSeconds(420)
    while not over do
        local held = heldPoints()
        if count(held) > 0 and not transport and not crowded() then
            assault(held[Random(1, count(held))], (3 + 0.45 * minutes()) * strength())
        end
        WaitSeconds(Random(170, 240) / pace)
    end
end

-- Every few seconds each group of hunters goes for the closest player unit, or
-- for the Archive or relic it was sent to.
function packThread()
    while not over do
        WaitSeconds(5)
        pack = alive(pack)
        local targets = count(pack) > 0 and playerUnits(categories.ALLUNITS - categories.WALL - categories.npb0301) or {}
        if count(pack) > 0 then
            local pos = {}
            for k, t in ipairs(targets) do pos[k] = t:GetPosition() end
            local groups, order = {}, {}
            for _, u in ipairs(led(pack)) do
                local p = u:GetPosition()
                local goal = u.NPGoal
                if goal and not (goal.point and goal.owner == 'players') then
                    u.NPGoal = nil
                    goal = nil
                end
                local g = math.floor(p[3] / 24) * 100 + math.floor(p[1] / 24) + (goal and goal.id * 10000 or 0)
                if not groups[g] then
                    groups[g] = { x = p[1], z = p[3], u = {}, goal = goal }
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
                    if d < dmin then best, dmin = pos[k], d end
                end
                if gr.goal and dmin > 24 * 24 then best = Vector(gr.goal.x, FLOOR, gr.goal.z) end
                if best then
                    IssueClearCommands(gr.u)
                    IssueAggressiveMove(gr.u, best)
                end
            end
        end
    end
end

local loudHint = false

function noiseThread()
    while not over do
        WaitSeconds(1)
        local full = noise >= 99
        noise = math.max(0, noise - NOISE_DECAY)
        if G.power.tap == 'players' then
            everyone('MASS', 4)
            everyone('ENERGY', 80)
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
            if s and not crowded() then nestAttack(s, lastX, lastZ, (6 + 1.5 * math.min(attacks, 16)) * strength()) end
            noise = NOISE_AFTER_ATTACK
        end
        for _, s in ipairs(rooms) do
            if s.dead and not s.counted then
                s.counted = true
                nestsKilled = nestsKilled + 1
                everyone('MASS', 300 * s.ring)
                news('bien', 'Nest destroyed', '+' .. 300 * s.ring .. ' mass for every player, and all attacks are weaker. Its last brood is living bombs: back off!', { s.x, FLOOR, s.z })
                deathThroes(s)
            end
        end
    end
end

-- Archives and relics ---------------------------------------------------------
-- A claimed Archive is a building to protect. If it falls, five minutes are
-- lost and the guardian grows stronger. A relic can't be destroyed: whoever
-- stands by it, alone, takes it, and its power works for them.

local function applyPowers()
    local p = G.power
    digSpeed = p.drills == 'players' and 1.5 or p.drills == 'fauna' and 0.7 or 1
    noiseFactor = G.noiseBase * (p.dampers == 'players' and 0.6 or p.dampers == 'fauna' and 1.4 or 1)
    survey = p.survey == 'players'
    local plated = p.plating == 'players'
    if plated ~= (G.plated or false) then
        G.plated = plated
        for _, u in ipairs(playerUnits(categories.COMMAND)) do
            local extra = plated and 6000 or -6000
            local h = u:GetHealth()
            u:SetMaxHealth(u:GetMaxHealth() + extra)
            u:SetHealth(u, plated and h + 6000 or math.min(h, u:GetMaxHealth()))
        end
    end
end

local function buildPoint(s, bp, army)
    s.point = gift(bp, army, s.x, s.z)
    s.point.NPRoom = s
    s.point:SetReclaimable(false)
    s.point:SetCapturable(false)
    s.point:SetCustomName(s.title)
end

function lostArchive(s)
    s.point = nil
    s.owner = nil
    G.lost = G.lost + 1
    if G.deadline and not G.reaping then G.deadline = math.max(GetGameTimeSeconds() + 45, G.deadline - 300) end
    local text = (G.deadline and 'Five minutes lost, and the' or 'The') .. ' guardian feeds on it: it is now much stronger.'
    news('alerta', s.title .. ' destroyed', text, { s.x, FLOOR, s.z })
    radio('COMMAND', 'We lost the ' .. s.title .. '. Whatever guards the Core just got stronger. Protect what we have left!')
    NPEmpower()
end

function NPRaiseArchive(s, level, unit)
    s.title = TITLES[s.kind]
    s.level = level
    s.owner = 'players'
    buildPoint(s, ARCHIVE, ownerOf(unit):GetArmyIndex())
    toughen(s.point, (0.75 + 0.25 * level) * (0.8 + 0.2 * count(players)))
    s.point:AddUnitCallback(function() lostArchive(s) end, 'OnKilled')
    s.lastHealth = s.point:GetHealth()
    siege(s)
end

function NPRaiseRelic(s, unit)
    s.title = 'relic'
    s.owner = 'players'
    s.flip = 0
    s.army = ownerOf(unit):GetArmyIndex()
    buildPoint(s, RELIC, s.army)
    s.point:SetCanTakeDamage(false)
    s.point:SetCanBeKilled(false)
    s.point:SetDoNotTarget(true)
    siege(s)
end

function flipRelic(s, owner)
    s.owner = owner
    s.flip = 0
    s.point:Destroy()
    buildPoint(s, RELIC, owner == 'players' and s.army or faunaArmy)
    s.point:SetCanTakeDamage(false)
    s.point:SetCanBeKilled(false)
    s.point:SetDoNotTarget(true)
    dust(s.x, s.z, 1.5)
    if s.relic then
        G.power[s.relic] = owner
        applyPowers()
    end
    local r = RELICS[s.relic]
    if owner == 'players' then
        news('bien', 'Relic recovered', r and r.good or 'It is yours again.', { s.x, FLOOR, s.z })
    else
        news('alerta', 'They have taken a relic', (r and r.bad or 'It works for them now.') .. ' Clear the room and stand next to it to take it back.', { s.x, FLOOR, s.z })
    end
end

function pointThread()
    while not over do
        WaitSeconds(1)
        local now = GetGameTimeSeconds()
        for _, s in ipairs(rooms) do
            if s.point and s.level then
                local h = s.point:GetHealth()
                if h < s.lastHealth - 1 then
                    if now > (s.danger or 0) then
                        news('alerta', s.title .. ' under attack', 'Defend it! If it falls the guardian grows stronger' .. (G.deadline and ' and you lose 5 minutes.' or '.'), { s.x, FLOOR, s.z })
                    end
                    s.danger = now + 25
                end
                s.lastHealth = h
            elseif s.point then
                local mine = count(playerUnits(categories.ALLUNITS - categories.WALL - categories.npb0301, s.x, s.z, 14))
                local theirs = 0
                for _, u in ipairs(faunaBrain:GetUnitsAroundPoint(categories.MOBILE, { s.x, FLOOR, s.z }, 14, 'Ally') or {}) do
                    if not u.Dead and u:GetArmy() == faunaArmy then theirs = theirs + 1 end
                end
                if s.owner == 'players' and theirs > 0 then s.danger = now + 5 end
                if s.owner == 'players' and theirs > 0 and mine == 0 or s.owner == 'fauna' and mine > 0 and theirs == 0 then
                    s.flip = s.flip + 1
                    if s.flip >= FLIP_TIME then flipRelic(s, s.owner == 'players' and 'fauna' or 'players') end
                else
                    s.flip = math.max(0, s.flip - 1)
                end
                if s.relic == 'forge' and now > (s.nextForge or 0) then
                    s.nextForge = now + 60
                    if s.owner == 'players' then
                        for n, brain in ipairs(players) do
                            gift(FORGED[tech], brain:GetArmyIndex(), s.x - 6 + math.mod(n, 4) * 4, s.z + 6 + math.floor(n / 4) * 3)
                        end
                    elseif not crowded() then
                        hunt(release(squad((2 + 0.22 * minutes()) * strength(), faunaLevel()), s.x, s.z + 5))
                    end
                end
            end
        end
    end
end

function NPPowers() applyPowers() end

-- 9. Guardian, champions and the Reaping ---------------------------------------
-- Big creatures dig their own way, so they never get stuck.

local WARDEN = 'chl0401'
local guardianMode = 'asleep'

-- Opens the next cells towards (tx, tz): three wide for the biggest.
local function carve(unit, tx, tz, wide)
    local x, z = unitXZ(unit)
    local path = findPath(cellOf(x, z), cellOf(tx, tz)) or {}
    local cells, steps, goal = {}, 0, nil
    for _, i in ipairs(path) do
        local bx, bz = bxbz(i)
        for dz = -wide, wide do
            for dx = -wide, wide do
                local j = (bz + dz) * N + bx + dx
                local s = roomAt[j]
                if diggable(bx + dx, bz + dz) and not open[j] then
                    if not s or s.kind == 'core' and core.open then table.insert(cells, j)
                    elseif dx == 0 and dz == 0 and s.kind ~= 'core' then openRoom(s, nil, true) end
                end
            end
        end
        goal = i
        steps = steps + 1
        if steps >= 4 then break end
    end
    if count(cells) > 0 then
        dust(x, z, 1 + wide)
        dig(cells)
    end
    return goal
end

-- One step of a digging creature: towards (tx, tz), or fight what is close.
local function advance(u, tx, tz, near, wide)
    if (u.NPOwnWay or 0) > GetGameTimeSeconds() then return end
    local goal = carve(u, tx, tz, wide)
    IssueClearCommands({ u })
    if near or not goal then
        -- the biggest walk right up to it: they shoot on the way, and have drills
        local x, z = unitXZ(u)
        if wide > 0 and VDist2(x, z, tx, tz) > 8 then
            IssueMove({ u }, { tx, FLOOR, tz })
        else
            IssueAggressiveMove({ u }, { tx, FLOOR, tz })
        end
    else
        local x, z = centre(goal)
        IssueAggressiveMove({ u }, { x, FLOOR, z })
    end
end

-- More damage for one unit: factor 1.5 is half as much again.
local function sharpen(u, factor)
    for k = 1, u:GetWeaponCount() do
        local w = u:GetWeapon(k)
        local bp = w and w:GetBlueprint()
        if bp and bp.Damage and bp.Damage > 0 and w.AddDamageMod then w:AddDamageMod(bp.Damage * (factor - 1)) end
    end
end

-- An Archive lost: the guardian, awake or not, grows.
function NPEmpower()
    G.bossPower = G.bossPower * 1.35
    if guardian and not guardian.Dead then
        local h = guardian:GetHealth()
        guardian:SetMaxHealth(guardian:GetMaxHealth() * 1.35)
        guardian:SetHealth(guardian, h * 1.35)
        sharpen(guardian, 1.25)
    end
end

function guardianThread(s)
    local full = guardian:GetMaxHealth()
    while not over and not guardian.Dead do
        WaitSeconds(1)
        full = guardian:GetMaxHealth()
        if count(playerUnits(categories.ALLUNITS - categories.WALL, s.x, s.z, 36)) > 0 or guardian:GetHealth() < full * 0.98 then break end
    end
    if over or guardian.Dead then return end
    guardianMode = Random(1, 2) == 1 and 'hunt' or 'hold'
    hunt(s.guards)
    if guardianMode == 'hunt' then
        radio('SENSORS', 'The Warden is awake, and it is not staying. It is digging straight for your commanders!')
        news('alerta', 'The Warden hunts', 'It is leaving the vault to kill the commanders.', { s.x, FLOOR, s.z })
    else
        radio('SENSORS', 'The Warden is awake. It will not leave the Core... unless you hurt it.')
        news('alerta', 'The Warden holds', 'It defends the vault. Badly hurt, it will come for you.', { s.x, FLOOR, s.z })
    end
    local nextBrood = GetGameTimeSeconds() + 8
    while not over and not guardian.Dead do
        full = guardian:GetMaxHealth()
        if guardianMode == 'hold' and guardian:GetHealth() < full * 0.5 then
            guardianMode = 'hunt'
            news('alerta', 'The Warden is enraged', 'It leaves the vault and digs for the closest commander.', { s.x, FLOOR, s.z })
        end
        local gx, gz = unitXZ(guardian)
        -- it breeds as it fights, faster when badly hurt
        if GetGameTimeSeconds() > nextBrood then
            nextBrood = GetGameTimeSeconds() + (guardian:GetHealth() < full * 0.5 and 14 or 22)
            if not crowded() then
                dust(gx, gz, 2)
                hunt(release(squad((4 + 0.25 * minutes()) * strength() * math.min(2, G.bossPower), faunaLevel()), gx, gz - 7))
            end
        end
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
        advance(guardian, tx, tz, count(near) > 0, 1)
        WaitSeconds(3)
    end
end

-- Champions: every few minutes a big one sets out for an Archive or a relic.
local CHAMPIONS = {      -- `size`: how much bigger than its kind it looks
    { bp = 'chl0202', name = 'Gorehorn',        health = 7000,  mass = 300,  from = 0,  wide = 0, size = 1.35 },
    { bp = 'chl0304', name = 'The Kilnmother',  health = 12000, mass = 500,  from = 13, wide = 0, size = 1.35 },
    { bp = 'chl0303', name = 'The Widowmaker',  health = 20000, mass = 700,  from = 18, wide = 0, size = 1.4 },
    { bp = 'chl0305', name = 'Old Stonegaze',   health = 32000, mass = 1000, from = 25, wide = 0, size = 1.35 },
    { bp = 'chl0401', name = 'The Broodlord',   health = 38000, mass = 2000, from = 34, wide = 1, size = 0.75 },
}

local beasts = {}              -- champions and reapers: { u, name, reaper, wide, mass }

-- One of a thread's turns for every digging creature.
function beastThread()
    while not over do
        WaitSeconds(3)
        for k = count(beasts), 1, -1 do
            local b = beasts[k]
            if b.u.Dead or b.u:BeenDestroyed() then
                table.remove(beasts, k)
                everyone('MASS', b.mass)
                news('bien', b.name .. ' killed', '+' .. b.mass .. ' mass for every player.')
            else
                local x, z = unitXZ(b.u)
                local near = playerUnits(categories.ALLUNITS - categories.WALL - categories.npb0301, x, z, b.reaper and 22 or 18)
                local tx, tz
                if b.reaper then
                    local t = closest(playerUnits(categories.COMMAND), x, z, unitXZ)
                    if t then tx, tz = unitXZ(t) end
                else
                    local s = closest(heldPoints(), x, z, roomXZ) or closest(playerUnits(categories.STRUCTURE - categories.WALL), x, z, unitXZ)
                    if s and s.kind then tx, tz = s.x, s.z elseif s then tx, tz = unitXZ(s) end
                end
                if count(near) > 0 and not (b.reaper and tx and VDist2(x, z, tx, tz) < 30) then
                    tx, tz = unitXZ(closest(near, x, z, unitXZ))
                end
                if tx then advance(b.u, tx, tz, count(near) > 0, b.wide) end
            end
        end
    end
end

-- A closed place on the edge of the area in play.
function edgeSpot()
    local a = AREA[phase]
    for _ = 1, 30 do
        local k, side = Random(a[1] + 3, a[2] - 3), Random(1, 4)
        local bx = side == 1 and a[1] + 1 or side == 2 and a[2] - 1 or k
        local bz = side == 3 and a[1] + 1 or side == 4 and a[2] - 1 or k
        if not roomAt[bz * N + bx] then return bx, bz end
    end
    return a[1] + 1, a[1] + 1
end

function hatch(bx, bz)
    local cells = {}
    for dz = -1, 1 do
        for dx = -1, 1 do
            local j = (bz + dz) * N + bx + dx
            if diggable(bx + dx, bz + dz) and not roomAt[j] then table.insert(cells, j) end
        end
    end
    burrow(cells)
    return bx * CELL + 4, bz * CELL + 4
end

function championThread()
    WaitSeconds(CHAMPION_FIRST / pace)
    while not over do
        local n = 0
        for _, b in ipairs(beasts) do if not b.reaper then n = n + 1 end end
        if n < 1 + math.floor(count(players) / 3) and not G.reaping then
            local kind = CHAMPIONS[1]
            for _, c in ipairs(CHAMPIONS) do if minutes() >= c.from then kind = c end end
            local nests = {}
            for _, s in ipairs(liveNests()) do if s.open then table.insert(nests, s) end end
            local x, z
            if count(nests) > 0 then x, z = roomXZ(nests[Random(1, count(nests))]) else x, z = hatch(edgeSpot()) end
            local u = spawn(kind.bp, FAUNA, x, z + 5)
            local health = kind.health * difficulty * (0.6 + 0.4 * count(players))
            u:SetMaxHealth(health)
            u:SetHealth(u, health)
            u:SetCustomName(kind.name)
            u:SetCapturable(false)
            u:SetDrawScale(kind.size)
            u.NPWild = true
            sharpen(u, 1.3)
            table.insert(beasts, { u = u, name = kind.name, wide = kind.wide, mass = kind.mass })
            local s = closest(heldPoints(), x, z, roomXZ)
            hunt(release(squad((2 + 0.25 * minutes()) * strength(), faunaLevel()), x, z, s))
            news('alerta', 'A champion: ' .. kind.name, s and 'It is digging towards the ' .. s.title .. '. Get ready there.' or 'It is digging towards your base.', { x, FLOOR, z })
        end
        WaitSeconds(Random(CHAMPION_GAP[1], CHAMPION_GAP[2]) / pace)
    end
end

-- The Reaping: time is up, and the worst of the mountain digs in from the edges
-- after the commanders, more and more each time. The game can still be won.
local REAPERS = {              -- `tough`: times its health
    { bp = 'chl0303', tough = 5,    wide = 0, size = 1.3 },
    { bp = 'chl0305', tough = 3,    wide = 0, size = 1.25 },
    { bp = 'chl0401', tough = 0.65, wide = 1, size = 0.85 },
}

function reapingThread()
    G.reaping = true
    radio('SENSORS', 'Contacts on every edge of the map. Huge ones. They are coming for the commanders. Finish this, now!')
    news('alerta', 'THE REAPING', 'Time is up. Reapers dig in from the edges to kill your commanders, and more keep coming. Get the Core out!')
    local wave = 0
    while not over do
        wave = wave + 1
        local n = 0
        for _, b in ipairs(beasts) do if b.reaper then n = n + 1 end end
        for _ = 1, math.min(4 + count(players) - n, 1 + math.floor((wave + count(players)) / 3)) do
            local x, z = hatch(edgeSpot())
            local kind = REAPERS[math.min(3, Random(1, 1 + wave))]
            local u = spawn(kind.bp, FAUNA, x, z)
            u:SetDrawScale(kind.size)
            u.NPWild = true
            toughen(u, kind.tough * math.max(0.8, difficulty) * (0.9 + 0.2 * wave))
            sharpen(u, 1.5 + 0.2 * wave)
            u:SetSpeedMult(1.35)
            u:SetCustomName('Reaper')
            u:SetCapturable(false)
            table.insert(beasts, { u = u, name = 'Reaper', reaper = true, wide = kind.wide, mass = 800 })
        end
        WaitSeconds(math.max(25, 60 - 4 * wave))
    end
end

function clockThread()
    while not over do
        WaitSeconds(1)
        local left = G.deadline and G.deadline - GetGameTimeSeconds()
        if left and left <= 0 and not G.reaping then
            if option('NPFinal', 0) == 1 then
                NPFinish(false, 'Time is up: the mountain has collapsed.')
            else
                ForkThread(reapingThread)
            end
        elseif left and left <= 300 and not G.warned then
            G.warned = true
            radio('COMMAND', 'Five minutes left. After that, everything that lives in this mountain comes for you.')
        end
    end
end

-- 10. Core --------------------------------------------------------------------

local elevator
local objective = 'Find and claim the T2 Archive near the base.'
local progress = nil

local function shot(x, z, zoom, seconds, text)
    return { x = x, z = z, zoom = zoom, segundos = seconds, texto = text }
end

function NPFinish(victory, reason)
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
function NPArchive(s, level, unit)
    NPRaiseArchive(s, level, unit)
    if level == 2 then
        unlockTech(2)
        phase = 2
        NPArea(2)
        refreshRocks()
        objective = 'The map has expanded. Find the T3 Archive in the outer ring.'
        radio('COMMAND', 'T2 schematics recovered. The Archive also had charts: there is a whole outer ring to explore. Find the second Archive.')
        cutscene({ shot(516, 516, G.size == 20 and 1150 or 620, 2.5, 'The map has expanded') })
        return 'T2 technology for everyone. The map expands. They are coming for this building: protect it.'
    end
    unlockTech(2)
    unlockTech(3)
    core.unlocked = true
    core.found = true
    refreshRocks()
    objective = 'Dig to the vault and beat the guardian.'
    radio('COMMAND', 'That is it: T3 schematics, and the code for the vault. The Core is to the ' .. bearing(516, 516, core.x, core.z) .. '. Experimentals need tunnels two cells wide.')
    cutscene({ shot(core.x, core.z, 170, 3.5, 'The vault is here') })
    return 'T3 and experimentals for everyone. The vault can now be opened. Protect this building too.'
end

function makeCore(x, z)
    local n = spawn(CORE, FAUNA, x, z)
    n:SetCanTakeDamage(false)
    n:SetCanBeKilled(false)
    n:SetReclaimable(false)
    n:SetCapturable(false)
    n:SetDoNotTarget(true)
    return n
end

-- Waits by the Core; when done, swaps it for a carrier.
function extract(unit, x, z, seconds)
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

function finalThread(s, unit)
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
                NPFinish(true, 'The Core is on its way to the surface.')
                return
            end
            if GetGameTimeSeconds() > nextAttack then
                nextAttack = GetGameTimeSeconds() + FINAL_GAP / pace
                local s2 = closest(liveNests(), x, z, roomXZ)
                if s2 and not crowded() then nestAttack(s2, x, z, (8 + 1 * math.min(attacks, 16)) * strength()) end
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

local VAULT_FX = { '/effects/emitters/cybran_t3power_ambient_01_emit.bp', '/effects/emitters/cybran_t2power_ambient_01_emit.bp' }

-- An invisible thing for effects to hang from.
local function marked(x, z)
    local e = Entity()
    Warp(e, Vector(x, FLOOR + 5, z))
    return e
end

wakeVault = function(s)
    s.unit = makeCore(s.x, s.z)
    guardian = spawn(WARDEN, FAUNA, s.x, s.z + 13)
    guardian:SetCustomName('The Warden')
    guardian:SetCapturable(false)
    -- the vault: veins in the floor, crystals along the wall, and sparks
    for k = 0, 7 do
        local a = 0.785 * k
        local x, z = s.x + math.cos(a) * 31, s.z + math.sin(a) * 31
        CreatePropHPR(ROCKS.rich.bp, x, FLOOR + 4, z, 45 * k, 0, 0):SetMaxReclaimValues(20, 60, 0)
        decal(s.x + math.cos(a) * 17, s.z + math.sin(a) * 17, 'np_suelo_nido', 18)
        for _, e in ipairs(VAULT_FX) do CreateEmitterAtEntity(marked(x, z), faunaArmy, e):ScaleEmitter(2.2) end
    end
    if G.bossPower > 1 then sharpen(guardian, math.pow(1.25, G.lost)) end
    local health = guardian:GetMaxHealth() * difficulty * (0.35 + 0.15 * count(players)) * G.bossPower
    guardian:SetMaxHealth(health)
    guardian:SetHealth(guardian, health)
    s.guards = release(squad(16 * strength(), 9), s.x, s.z - 12)
    objective = 'Beat the guardian of the Core.'
    ForkThread(guardianThread, s)
    ForkThread(finalThread, s, s.unit)
end

function defeatThread()
    WaitSeconds(3)
    -- in a closed cave, one commander's explosion would take all its friends
    for _, u in ipairs(playerUnits(categories.COMMAND)) do u.DeathWeaponEnabled = false end
    WaitSeconds(7)
    while not over do
        WaitSeconds(1)
        if count(playerUnits(categories.COMMAND)) == 0 then
            NPFinish(false, 'The last commander has fallen.')
        end
    end
end

local LEVELS = { 'Easy', 'Normal', 'Hard', 'Nightmare' }

-- Everything the interface draws, once a second.
function statusThread()
    while true do
        local claimed, total, marks = 0, 0, {}
        for _, s in ipairs(rooms) do
            if s.kind ~= 'nest' and s.kind ~= 'core' then
                total = total + 1
                if s.claimed then
                    claimed = claimed + 1
                    if s.point then
                        local danger = s.owner == 'fauna' or s.danger and GetGameTimeSeconds() < s.danger
                        table.insert(marks, { x = s.x, z = s.z, tipo = danger and 'enemigo' or 'punto', texto = s.owner == 'fauna' and s.title .. ' (lost)' or s.title, alerta = danger,
                            progreso = s.level and s.point:GetHealth() / s.point:GetMaxHealth() or s.flip and s.flip > 0 and s.flip / FLIP_TIME or nil })
                    end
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
            table.insert(marks, { x = x, z = z, tipo = 'enemigo', texto = guardianMode == 'hunt' and 'THE WARDEN (hunting)' or 'THE WARDEN' })
        end
        for _, b in ipairs(beasts) do
            if not b.u.Dead then
                local x, z = unitXZ(b.u)
                table.insert(marks, { x = x, z = z, tipo = 'enemigo', texto = b.name, progreso = b.u:GetHealth() / b.u:GetMaxHealth(), unidad = b.u:GetEntityId() })
            end
        end
        Sync.NPEstado = {
            ruido = math.floor(noise), nidos = count(liveNests()), tecnica = tech, salas = claimed, total = total,
            objetivo = objective, progreso = progress, final = transport and true or false, fase = phase,
            tiempo = G.deadline and math.max(0, math.floor(G.deadline - GetGameTimeSeconds())) or nil,
            ambito = phase == 1 and 340 or G.size == 20 and 1024 or 512,
            siega = G.reaping, colapso = option('NPFinal', 0) == 1,
            amenaza = LEVELS[G.level or 2] .. ', ' .. count(players) .. (count(players) == 1 and ' player' or ' players'),
            jefe = guardian and not guardian.Dead and guardianMode ~= 'asleep' and
                { nombre = 'THE WARDEN' .. (G.lost > 0 and '  +' .. math.floor((G.bossPower - 1) * 100 + 0.5) .. ' %' or ''), vida = guardian:GetHealth() / guardian:GetMaxHealth() } or nil,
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

function aiGoal(u)
    local x, z = unitXZ(u)
    local wanted = {}
    -- they keep an eye on the noise, and leave time between rooms to build an army
    local calm = noise < 60 and GetGameTimeSeconds() > (G.aiNext or 0)
    for _, s in ipairs(rooms) do
        if s.ring <= phase then
            if s.open and s.terminal and not s.claimed and not s.hostile then table.insert(wanted, s)
            elseif calm and not s.open and s.kind ~= 'nest' and s.kind ~= 'core' then table.insert(wanted, s) end
        end
    end
    if tech < 3 and minutes() > 12 and calm then
        for _, s in ipairs(rooms) do if s.kind == 'archive3' and not s.open and phase == 2 then wanted = { s } end end
    end
    if core and core.unlocked and not core.open and (minutes() > 18 or G.deadline and G.deadline - GetGameTimeSeconds() < 1080) then wanted = { core } end
    return closest(wanted, x, z, roomXZ)
end

function driveExcavator(u)
    -- M28: leave this unit alone
    u.M28UnitSpecialMicroActive = true
    u.M28UnitTimeToResetMicro = GetGameTimeSeconds() + 60
    local now = GetGameTimeSeconds()
    local idle = count(u:GetCommandQueue()) == 0 and now > (u.NPTold or 0) + 1.5
    if u.EntityBeingReclaimed or not idle and u.NPBusy and now < u.NPBusy then return end
    u.NPTold = now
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
                u.NPBusy = GetGameTimeSeconds() + 60
            end
            return
        end
    end
end

function excavatorThread()
    while not over do
        WaitSeconds(0.5)
        local working = {}
        for _, u in ipairs(playerUnits(categories.npl0101)) do
            if u.NPSpeed ~= digSpeed then
                u.NPSpeed = digSpeed
                u:SetBuildRate(20 * digSpeed)
            end
            local prop = u.EntityBeingReclaimed
            if u:GetAIBrain().BrainType ~= 'Human' then
                -- two per ally: more of them block their own tunnels
                local a = u:GetArmy()
                working[a] = (working[a] or 0) + 1
                if working[a] <= 2 then driveExcavator(u) end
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

function aiArmyThread()
    while not over do
        WaitSeconds(25)
        for _, brain in ipairs(players) do
            if brain.BrainType ~= 'Human' then
                -- AI allies don't know how to replace a lost excavator
                local x0, z0 = brain:GetArmyStartPos()
                if brain:GetCurrentUnits(categories.npl0101) < 2 and brain:GetCurrentUnits(categories.FACTORY) > 0 then
                    spawn(EXCAVATOR, brain:GetArmyIndex(), x0, z0 + (z0 < 516 and -6 or 6))
                end
                local army = {}
                for _, u in ipairs(brain:GetListOfUnits(categories.MOBILE * categories.LAND * categories.DIRECTFIRE - categories.COMMAND - categories.ENGINEER, false) or {}) do
                    if not u.Dead then table.insert(army, u) end
                end
                local x, z = brain:GetArmyStartPos()
                local goal
                local threatened = {}
                for _, s in ipairs(heldPoints()) do if s.danger and s.danger > GetGameTimeSeconds() then table.insert(threatened, s) end end
                local hurt = closest(threatened, x, z, roomXZ)
                if transport and not transport.Dead then
                    goal = transport:GetPosition()
                    if transport:GetArmy() == brain:GetArmyIndex() then IssueMove({ transport }, elevator:GetPosition()) end
                elseif hurt then
                    goal = { hurt.x, FLOOR, hurt.z }
                elseif guardian and not guardian.Dead then
                    goal = guardian:GetPosition()
                elseif core and core.open then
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
function banList()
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

-- The settings that the first vote can change.
function NPSettings(size, level, minutesLeft)
    G.size, G.level, G.countdown = size, level, minutesLeft
    difficulty = ({ 0.65, 1, 1.4, 1.9 })[level] or 1
    AREA[2] = size == 20 and WIDE or { 34, 93 }
end

-- The part of the map in play.
function NPArea(stage)
    local a = AREA[stage]
    if stage == 2 then
        local m = G.size == 20 and 0 or 256
        ScenarioFramework.SetPlayableArea({ x0 = m, y0 = m, x1 = N * CELL - m, y1 = N * CELL - m }, false)
    else
        ScenarioFramework.SetPlayableArea({ x0 = a[1] * CELL - 8, y0 = a[1] * CELL - 8, x1 = a[2] * CELL + 16, y1 = a[2] * CELL + 16 }, false)
    end
end

-- (Three functions, not one: the original game's Lua allows 32 upvalues each.)
function setupArmies()
    G.noiseBase = option('NPRuido', 1)
    noiseFactor = G.noiseBase
    pace = option('NPRitmo', 1)
    NPSettings(option('NPTam', 10), option('NPDificultad', 2), option('NPReloj', 45))

    for _, brain in ipairs(ArmyBrains) do
        if brain.Name == FAUNA then
            faunaArmy = brain:GetArmyIndex()
            faunaBrain = brain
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

function setupWorld()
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
    placeRocks(cave)
    NPArea(1)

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
            for k = -1, 1, 2 do spawn(EXCAVATOR, brain:GetArmyIndex(), p[1] + k * 4, p[3] + (p[3] < 516 and -6 or 6), 3.14) end
            for k = -1, 1, 2 do crate(p[1] + k * 2.5, p[3] + (p[3] < 516 and 8 or -8), CRATE.start) end
        end
    end
end

local SIZES, CLOCKS = { 10, 20 }, { 60, 45, 30, 20, 0 }

local function position(list, value)
    for k, v in ipairs(list) do if v == value then return k end end
    return 1
end

-- The first vote, then a different mountain every game: `seed` comes from the
-- clock of a player's computer, and moves the engine's random numbers on.
function chooseWorld()
    local decided = false
    callVote('Deep Core', 'Vote on this game. The lobby settings win ties.', {
        { label = 'Map size', default = position(SIZES, G.size), choices = { '10x10', '20x20' },
          help = { 'About 25 rooms.', 'Twice as wide, many more rooms. Better with 3 or more players.' } },
        { label = 'Difficulty', default = G.level, choices = LEVELS,
          help = { 'Good for playing alone.', 'The intended strength.', 'Almost half as many enemies again.', 'Almost twice the enemies.' } },
        { label = 'Countdown', default = position(CLOCKS, G.countdown), choices = { '60 min', '45 min', '30 min', '20 min', 'Off' },
          help = { 'A calmer game.', 'The intended time.', 'In a hurry.', 'For people who know the map.', 'No time limit.' } },
    }, START_VOTE, function(r)
        NPSettings(SIZES[r[1]], r[2], CLOCKS[r[3]])
        decided = true
    end)
    while not decided do WaitSeconds(0.2) end
    for _ = 1, 50 do
        if G.seed or count(humans) == 0 then break end
        WaitSeconds(0.2)
    end
    for _ = 1, G.seed or 0 do Random() end
    LOG('DEEPCORE: seed ', G.seed or 0, ', size ', G.size, ', difficulty ', G.level, ', countdown ', G.countdown, ', players ', count(players))
    placeRooms()
    if G.countdown > 0 then G.deadline = GetGameTimeSeconds() + G.countdown * 60 end
    G.ready = true
end

function openingThread()
    WaitSeconds(1)
    chooseWorld()
    ForkThread(noiseThread)
    ForkThread(packThread)
    ForkThread(claimThread)
    ForkThread(nestThread)
    ForkThread(pointThread)
    ForkThread(raidThread)
    ForkThread(breachThread)
    ForkThread(championThread)
    ForkThread(beastThread)
    ForkThread(clockThread)
    ForkThread(aiArmyThread)
    local a = marker('ASCENSOR')
    cutscene({
        shot(a[1], a[3], 70, 4, 'The elevator: your only way out, and where the Core must go'),
        shot(a[1] + 88, a[3], 90, 4, 'Reclaim the boulders in the walls to dig'),
        shot(a[1], a[3], 330, 3, 'Rooms are hidden in the rock all around you'),
    })
    WaitSeconds(12)
    radio('COMMAND', 'You are on your own down there, commander. Somewhere in this mountain there is a power core. Find the Archives, hold them, open its vault, and bring it back to the elevator.')
    WaitSeconds(10)
    news('bien', 'First steps', 'Order an excavator to reclaim a boulder: it will tunnel straight on by itself.')
    news('eco', 'Mind the noise', 'Digging makes noise. When the bar is full, the closest nest digs a tunnel to you.')
    if G.deadline then
        news('alerta', 'The clock is running', option('NPFinal', 0) == 1 and 'Win before the countdown ends, or the mountain collapses.' or 'Win before the countdown ends, or the Reaping begins.')
    end
end

function startThreads()
    ForkThread(statusThread)
    ForkThread(excavatorThread)
    ForkThread(defeatThread)
    ForkThread(openingThread)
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
        G = G, beasts = beasts, hurry = function(t) G.deadline = GetGameTimeSeconds() + t end,
    }
end
