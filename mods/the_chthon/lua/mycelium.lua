-- The ground that belongs to the hive. Every building spreads it around itself, and
-- spore pods and fungus leave some for a while. On it the Chthon heal, and what was
-- not bred to last does not run out of time.
--
-- The map is cut in cells: each army keeps how many patches cover each of its cells,
-- so asking for a place costs nothing however many patches there are.
local Data = import('/mods/the_chthon/lua/chdata.lua')
local MEND = Data.MYCELIUM
local CELL = 2
local DECAL = '/mods/the_chthon/textures/ch_carpet.dds'

local cells = {}           -- [army] = { [cell] = patches over it }
local patches = {}
local thread

local floor, getn, insert, remove = math.floor, table.getn, table.insert, table.remove

function On(army, x, z)
    local cell = floor(x / CELL) * 4096 + floor(z / CELL)
    for owner, set in cells do
        if set[cell] and (owner == army or IsAlly(owner, army)) then return true end
    end
    return false
end

-- Covers what is within its radius now, and lets go of the rest.
local function cover(g)
    local set, mine, r = cells[g.army], g.cells, g.radius
    local x0, x1, z0, z1 = floor((g.x - g.reach) / CELL), floor((g.x + g.reach) / CELL), floor((g.z - g.reach) / CELL), floor((g.z + g.reach) / CELL)
    for cx = x0, x1 do
        for cz = z0, z1 do
            local cell = cx * 4096 + cz
            local inside = r > 0 and VDist2((cx + 0.5) * CELL, (cz + 0.5) * CELL, g.x, g.z) <= r
            if inside and not mine[cell] then
                mine[cell] = true
                set[cell] = (set[cell] or 0) + 1
            elseif not inside and mine[cell] then
                mine[cell] = nil
                set[cell] = set[cell] > 1 and set[cell] - 1 or nil
            end
        end
    end
end

local function paint(g)
    if g.bare then return end
    local old = g.decal
    g.decal = nil
    if g.radius > 0.5 then
        local size = g.radius * 2.5
        g.decal = CreateDecal({ g.x, GetSurfaceHeight(g.x, g.z), g.z }, g.turn, DECAL, '', 'Albedo', size, size, 500, 0, g.army, 0)
    end
    if old then old:Destroy() end
end

local function resize(g, radius)
    g.radius = radius
    cover(g)
    if radius <= 0 or not g.painted or math.abs(radius - g.painted) >= 1 or radius == g.reach then
        g.painted = radius
        paint(g)
    end
end

local function mend()
    for army, brain in ipairs(ArmyBrains) do
        for _, u in brain:GetListOfUnits(categories.CHTHON * categories.MOBILE - categories.AIR - categories.INSIGNIFICANTUNIT - categories.NPLITTER, false) do
            if not u.Dead and u:GetFractionComplete() == 1 then
                local health, most = u:GetHealth(), u:GetMaxHealth()
                if health < most then
                    local p = u:GetPosition()
                    if On(army, p[1], p[3]) then u:AdjustHealth(u, math.min(MEND.most, most * MEND.share / 100 + MEND.plus) * 2) end
                end
            end
        end
    end
end

local function loop()
    local beat = 0
    while getn(patches) > 0 do
        WaitSeconds(1)
        beat = beat + 1
        local now = GetGameTimeSeconds()
        for k = getn(patches), 1, -1 do
            local g = patches[k]
            if g.till and now >= g.till then g.dying = true end
            if g.dying then
                resize(g, math.max(0, g.radius - g.reach / 8))
                if g.radius <= 0 then remove(patches, k) end
            elseif g.radius < g.reach then
                resize(g, math.min(g.reach, g.radius + g.speed))
            end
        end
        if math.mod(beat, 2) == 0 then mend() end
    end
    thread = nil
end

-- A patch that grows to `reach`. how: seconds (it withers after them), quick (at once),
-- bare (without its own drawing on the ground).
function Spread(army, x, z, reach, how)
    how = how or {}
    if not cells[army] then cells[army] = {} end
    local g = { army = army, x = x, z = z, reach = reach, radius = 0, cells = {}, turn = Random() * 6.28, speed = reach / MEND.spread,
                till = how.seconds and GetGameTimeSeconds() + how.seconds, bare = how.bare }
    insert(patches, g)
    resize(g, (how.quick or how.seconds) and reach or math.min(2, reach))
    if not thread then thread = ForkThread(loop) end
    return g
end

function Wither(g)
    if g then g.dying = true end
end

function Grown(g)
    return g and not g.dying and g.radius >= g.reach or false
end
