-- What the creatures of the Chthon share: how they move and sound, the ground
-- they leave behind them, infection, and the auras of the ones that help.
-- The unit scripts only say what is different about each one.

local CWalkingLandUnit = import('/lua/cybranunits.lua').CWalkingLandUnit
local Weapon = import('/lua/sim/weapon.lua').Weapon
local Entity = import('/lua/sim/entity.lua').Entity
local Game = import('/lua/game.lua')

local MOD = '/mods/the_chthon'
local Data = import(MOD .. '/lua/chdata.lua')
local Mycelium = import(MOD .. '/lua/mycelium.lua')
FX = MOD .. '/effects/ch_'

-- The map fills these in:
--   Born(child, army, mother)  a creature has just hatched
--   Full(army)                 true when there are enough of them already
--   Blocked(x, z)              true where nothing can be pushed to
-- Without a map that does, anything goes that is not a wall of rock or water.
Hooks = {}

BROOD = categories.CHTHON * categories.MOBILE - categories.INSIGNIFICANTUNIT - categories.NPLITTER
local HELPERS = categories.CHTHON * categories.SUPPORT
local SOFT = categories.MOBILE - categories.EXPERIMENTAL - categories.COMMAND - categories.AIR
local HOST = categories.ALLUNITS - categories.COMMAND - categories.EXPERIMENTAL - categories.CHTHON - categories.WALL - categories.AIR - categories.UNTARGETABLE
local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

local getn, insert, remove = table.getn, table.insert, table.remove

local function gone(u) return not u or u.Dead or u:BeenDestroyed() end
Gone = gone

-- Units around a place, as `army` sees them ('Enemy' or 'Ally'): what is hidden
-- from it is not there.
function Around(army, category, x, z, radius, side)
    return ArmyBrains[army]:GetUnitsAroundPoint(category, { x, 0, z }, radius, side) or {}
end

-- Enemies around a place, seen or not: for what hits an area.
function Struck(army, category, x, z, radius)
    local r = {}
    for _, u in GetUnitsInRect(x - radius, z - radius, x + radius, z + radius) or {} do
        if not gone(u) and u.Army ~= army and IsEnemy(army, u.Army) and EntityCategoryContains(category, u) then
            local p = u:GetPosition()
            if VDist2(x, z, p[1], p[3]) <= radius + (u.Blueprint.SizeX or 1) * 0.5 then insert(r, u) end
        end
    end
    return r
end

-- Whether some unit of theirs, or of an ally, has that place in sight.
function Sees(army, x, z)
    for _, u in Around(army, categories.ALLUNITS - categories.INSIGNIFICANTUNIT, x, z, 70, 'Ally') do
        if not gone(u) and u:GetFractionComplete() == 1 then
            local p = u:GetPosition()
            if VDist2(x, z, p[1], p[3]) <= (u:GetIntelRadius('Vision') or 0) then return true end
        end
    end
    return false
end

function Nearest(list, x, z)
    local best, dmin
    for _, u in list do
        if not gone(u) then
            local p = u:GetPosition()
            local d = VDist2Sq(x, z, p[1], p[3])
            if not dmin or d < dmin then best, dmin = u, d end
        end
    end
    return best, dmin and math.sqrt(dmin)
end

-- Whether something on foot can stand there: not rock, a cliff or water.
function Open(x, z)
    if Hooks.Blocked and Hooks.Blocked(x, z) then return false end
    local size = ScenarioInfo.size
    if size and (x < 4 or z < 4 or x > size[1] - 4 or z > size[2] - 4) then return false end
    local y = GetTerrainHeight(x, z)
    if GetSurfaceHeight(x, z) > y + 0.05 then return false end
    return math.abs(GetTerrainHeight(x + 1, z) - GetTerrainHeight(x - 1, z)) < 1.4 and math.abs(GetTerrainHeight(x, z + 1) - GetTerrainHeight(x, z - 1)) < 1.4
end

-- How big it is drawn, next to its size: 1 is as it should be.
function Size(u, k)
    u:SetDrawScale((u.Blueprint.Display.UniformScale or 1) * k)
end

-- One-off effects at a place.
function Burst(army, pos, list, scale)
    local e = Entity()
    Warp(e, Vector(pos[1], pos[2], pos[3]))
    for _, name in list do
        CreateEmitterAtEntity(e, army, FX .. name .. '_emit.bp'):ScaleEmitter(scale or 1)
    end
    ForkThread(function() WaitSeconds(6) e:Destroy() end)
end

-- One of our sounds, from something that is not a unit.
function Cue(e, cue)
    e:PlaySound(Sound({ Bank = 'ChthonHive', Cue = cue, LodCutoff = 'Weapon_LodCutoff' }))
end

-- A little eye on the ground, that sees `radius` around it for so many seconds.
local EYE = MOD .. '/units/chb9102/chb9102_mesh'
function Eye(army, x, z, radius, seconds)
    import('/lua/sim/vizmarker.lua').VizMarker({ X = x, Z = z, Radius = radius, LifeTime = seconds, Army = army, Omni = false, Radar = false, Vision = true, WaterVision = false })
    local eye = Entity()
    eye.Army = army
    eye:SetMesh(EYE, false)
    eye:SetDrawScale(0.05)
    Warp(eye, Vector(x, GetSurfaceHeight(x, z), z))
    ForkThread(function()
        for k = 1, 5 do
            eye:SetDrawScale(0.05 + 0.19 * k / 5)
            WaitTicks(1)
        end
        WaitSeconds(seconds - 1)
        for k = 4, 0, -1 do
            eye:SetDrawScale(0.05 + 0.19 * k / 5)
            WaitTicks(1)
        end
        eye:Destroy()
    end)
end

-- 1. Hatching ------------------------------------------------------------------

function Hatch(bp, army, x, z, mother)
    if Hooks.Full and Hooks.Full(army) then return end
    Game.IgnoreRestrictions(true)
    local u = CreateUnitHPR(bp, army, x, GetSurfaceHeight(x, z), z, 0, Random() * 6.28, 0)
    Game.IgnoreRestrictions(false)
    if gone(u) then return end
    Burst(army, u:GetPosition(), { 'hatch', 'gore' }, 1)
    if u.PlayUnitSound then u:PlayUnitSound('Born') end
    u:ForkThread(function(self)           -- it unfolds as it comes out
        for k = 3, 10 do
            Size(self, k * 0.1)
            WaitTicks(1)
        end
    end)
    if Hooks.Born then Hooks.Born(u, army, mother) end
    return u
end

-- What hatches from the dead or falls from the sky was not bred to last: away from
-- the mycelium it only has some seconds. The bar over it shows how many are left.
function Fleeting(u, seconds)
    if gone(u) or u.NPWild then return end
    u:ForkThread(function(self)
        local left = seconds
        while left > 0 and not self.Dead do
            WaitSeconds(1)
            local p = self:GetPosition()
            if self.NPWild then break end
            if not Mycelium.On(self.Army, p[1], p[3]) then left = left - 1 end
            self:SetWorkProgress(math.max(0, left / seconds))
        end
        if self.Dead then return end
        self:SetWorkProgress(0)
        if left <= 0 then self:Kill() end
    end)
end

-- 2. Infection -----------------------------------------------------------------
-- An infected unit loses a little health. If it dies before it wears off, no
-- wreck is left: something of about the same worth hatches from it.

local HATCHES = { { 5000, 'chl0305' }, { 1100, 'chl0202' }, { 420, 'chl0201' }, { 160, 'chl0103' }, { 0, 'chl0101' } }
local WET = { { 5000, 'chs0204' }, { 420, 'chs0103' }, { 0, 'chs0104' } }

-- Whether there is water there, and enough to float.
function Deep(x, z)
    return GetSurfaceHeight(x, z) > GetTerrainHeight(x, z) + 1.2
end

local function infectedDeath(self)
    local i = self.NPInfection
    if not i or i.till < GetGameTimeSeconds() or self:GetFractionComplete() < 1 then return end
    self.CreateWreckage = function() end
    local p = self:GetPosition()
    local x, z, mass = p[1], p[3], self.Blueprint.Economy.BuildCostMass or 0
    local e = Entity()
    Warp(e, Vector(x, p[2], z))
    CreateEmitterAtEntity(e, i.army, FX .. 'infected_emit.bp'):ScaleEmitter(1.4)
    CreateEmitterAtEntity(e, i.army, FX .. 'spores_emit.bp'):ScaleEmitter(0.5)
    ForkThread(function()
        WaitSeconds(1.8)
        e:Destroy()
        for _, h in Deep(x, z) and WET or HATCHES do
            if mass >= h[1] then Fleeting(Hatch(h[2], i.army, x, z), i.lasts or Data.FLEETING) break end
        end
    end)
end

-- `harsh`: how many times worse than usual; `lasts`: how long what hatches from it lives.
function Infect(target, army, seconds, harsh, lasts)
    if gone(target) or target.Army == army or not EntityCategoryContains(HOST, target) or not IsEnemy(army, target.Army) then return end
    local till = GetGameTimeSeconds() + seconds
    local i = target.NPInfection
    if i then
        i.army = army
        i.harsh, i.lasts = harsh or i.harsh, lasts or i.lasts
        if till > i.till then i.till = till end
        return
    end
    i = { army = army, till = till, harsh = harsh, lasts = lasts }
    target.NPInfection = i
    if not target.NPHost then
        target.NPHost = true
        target:AddUnitCallback(infectedDeath, 'OnKilled')
    end
    local bp = target.Blueprint
    local e = CreateAttachedEmitter(target, 0, army, FX .. 'infected_emit.bp'):ScaleEmitter(math.max(0.7, math.min(2.5, ((bp.SizeX or 1) + (bp.SizeZ or 1)) * 0.5)))
    target.Trash:Add(e)
    target:ForkThread(function(self)
        while GetGameTimeSeconds() < i.till do
            WaitSeconds(1)
            if self.Dead then return end
            -- (nobody does it: what comes from its own side does not hurt)
            Damage(nil, self:GetPosition(), self, math.max(1, self:GetMaxHealth() * 0.007) * (i.harsh or 1), 'Normal')
            if self.Dead then return end
        end
        e:Destroy()
        self.NPInfection = nil
    end)
end

-- One that has come over: `share` % of its health a second goes to the fungus, and what
-- hatches from it when it falls lives so many seconds.
function Puppet(u, army, share, lasts)
    u.NPInfection = { army = army, till = 1e9, lasts = lasts }
    if not u.NPHost then
        u.NPHost = true
        u:AddUnitCallback(infectedDeath, 'OnKilled')
    end
    local bp = u.Blueprint
    local size = math.max(0.8, math.min(3, ((bp.SizeX or 1) + (bp.SizeZ or 1)) * 0.5))
    for _, name in { 'infected', 'puppet' } do u.Trash:Add(CreateAttachedEmitter(u, 0, army, FX .. name .. '_emit.bp'):ScaleEmitter(size)) end
    u:ForkThread(function(u)
        while not u.Dead do
            WaitSeconds(1)
            if u.Dead or not u.NPInfection then return end
            Damage(nil, u:GetPosition(), u, u:GetMaxHealth() * share / 100, 'Normal')
        end
    end)
end

-- 3. Slowed, turned to stone, thrown ---------------------------------------------

-- Every dose slows it 14 %. The fifth holds it still for a moment and starts over.
function Petrify(target, army)
    if gone(target) or not EntityCategoryContains(categories.MOBILE - categories.EXPERIMENTAL - categories.AIR, target) or not IsEnemy(army, target.Army) then return end
    local boss = EntityCategoryContains(categories.COMMAND, target)
    local n = math.min(boss and 2 or 5, (target.NPStone or 0) + 1)
    target.NPStone = n
    if n == 5 then
        target.NPStone = 0
        target:SetStunned(2.5)
        CreateEmitterOnEntity(target, army, FX .. 'acid_ring_emit.bp'):ScaleEmitter(0.8)
    end
    target:SetSpeedMult(1 - 0.14 * n)
    if target.NPStoneThread then KillThread(target.NPStoneThread) end
    target.NPStoneThread = target:ForkThread(function(self)
        WaitSeconds(5)
        self.NPStone = nil
        self.NPStoneThread = nil
        self:SetSpeedMult(1)
    end)
end

-- Rid of infection, stone and slowness.
function Cure(u)
    if u.NPInfection then u.NPInfection.till = 0 end
    if u.NPStoneThread then
        KillThread(u.NPStoneThread)
        u.NPStoneThread, u.NPStone = nil, nil
        u:SetSpeedMult(1)
    end
end

-- Throws it `distance` away from (x, z), unless there is rock behind it, and leaves it
-- dazed for a moment.
function Shove(target, x, z, distance, daze)
    if gone(target) or target.NPShoved or not EntityCategoryContains(SOFT, target) then return end
    local p = target:GetPosition()
    local dx, dz = p[1] - x, p[3] - z
    local d = math.sqrt(dx * dx + dz * dz)
    if d < 0.01 then dx, dz, d = 0, 1, 1 end
    dx, dz = dx / d * distance / 5, dz / d * distance / 5
    target.NPShoved = true
    target:SetStunned(daze or 0.9)
    target:ForkThread(function(self)
        for _ = 1, 5 do
            local q = self:GetPosition()
            local nx, nz = q[1] + dx, q[3] + dz
            if Hooks.Blocked and Hooks.Blocked(nx + dx, nz + dz) then break end
            self:SetPosition({ nx, GetSurfaceHeight(nx, nz), nz }, true)
            WaitTicks(1)
        end
        self.NPShoved = nil
    end)
end

-- A jump to (x, z), `height` over the ground, in so many ticks; `landed(u)` when it
-- comes down. Meanwhile it does not walk, bite or take orders.
function Vault(u, x, z, height, ticks, landed)
    local p = u:GetPosition()
    local x0, z0 = p[1], p[3]
    local y0, y1 = GetSurfaceHeight(x0, z0), GetSurfaceHeight(x, z)
    u.NPBusy = true
    u:SetImmobile(true)
    u:ForkThread(function(self)
        for k = 1, ticks do
            local t = k / ticks
            self:SetPosition({ x0 + (x - x0) * t, y0 + (y1 - y0) * t + 4 * height * t * (1 - t), z0 + (z - z0) * t }, true)
            WaitTicks(1)
        end
        if self.Dead then return end
        self.NPBusy = false
        self:SetImmobile(false)
        if landed then landed(self) end
    end)
end

-- It falls from where it is to (x, z) in so many ticks, as heavy as it is.
function Fall(u, from, x, z, ticks, landed)
    local x0, y0, z0 = from[1], from[2], from[3]
    u.NPBusy = true
    u:SetImmobile(true)
    u:ForkThread(function(self)
        for k = 1, ticks do
            local t = k / ticks
            self:SetPosition({ x0 + (x - x0) * t, y0 + (GetSurfaceHeight(x, z) - y0) * t * t, z0 + (z - z0) * t }, true)
            WaitTicks(1)
        end
        if self.Dead then return end
        self.NPBusy = false
        self:SetImmobile(false)
        if landed then landed(self) end
    end)
end

-- 4. The ground --------------------------------------------------------------------
-- Acid, slag and fungus stay where they fall. One thread looks after them all.

local GROUNDS = {
    slag   = { fx = { 'slag_trail' } },
    acid   = { fx = { 'acid_pool', 'acid_bubbles' }, infect = 5, stone = true },
    fungus = { fx = { 'spores', 'motes' }, infect = 7, heal = 0.012, decal = 'ch_mycelium' },
    mire   = { fx = { 'acid_pool', 'acid_bubbles', 'mire' }, decal = 'ch_mire' },
    blight = { fx = { 'spores', 'motes', 'acid_bubbles' }, infect = 7, heal = 0.012, decal = 'ch_mycelium' },
}
local patches, patchThread = {}, nil

local function patchTick(g, now)
    local kind = GROUNDS[g.kind]
    for _, u in Struck(g.army, GROUND, g.x, g.z, g.radius) do
        if not gone(u) then
            if kind.infect then Infect(u, g.army, kind.infect) end
            if kind.stone and math.mod(math.floor(now), 2) == 0 then Petrify(u, g.army) end
            Damage(gone(g.owner) and g.entity or g.owner, u:GetPosition(), u, g.damage, 'Normal')
        end
    end
    if kind.heal then
        for _, u in Around(g.army, BROOD - categories.AIR, g.x, g.z, g.radius, 'Ally') do
            if not gone(u) and u:GetHealth() < u:GetMaxHealth() then u:AdjustHealth(u, math.min(120, u:GetMaxHealth() * kind.heal)) end
        end
    end
end

local function patchLoop()
    while getn(patches) > 0 do
        WaitSeconds(1)
        local now = GetGameTimeSeconds()
        for k = getn(patches), 1, -1 do
            local g = patches[k]
            if now >= g.till then
                g.entity:Destroy()
                remove(patches, k)
            else
                patchTick(g, now)
            end
        end
    end
    patchThread = nil
end

-- what is seen of it
local function lay(g, seconds)
    local e, look = Entity(), GROUNDS[g.kind]
    e.Army = g.army
    local y = GetSurfaceHeight(g.x, g.z)
    Warp(e, Vector(g.x, y, g.z))
    for _, name in look.fx do
        CreateEmitterAtEntity(e, g.army, FX .. name .. '_emit.bp'):ScaleEmitter(g.radius / 2.5)
    end
    if look.decal then
        CreateDecal({ g.x, y, g.z }, Random() * 6.28, MOD .. '/textures/' .. look.decal .. '.dds', '', 'Albedo', g.radius * 2.7, g.radius * 2.7, 400, seconds + 3, g.army, 0)
    end
    if g.entity then g.entity:Destroy() end
    g.entity = e
end

-- `grow`: what falls on one of its own makes it bigger, up to `most`.
function Ground(kind, pos, army, radius, seconds, damage, owner, grow, most)
    local x, z, now = pos[1], pos[3], GetGameTimeSeconds()
    for _, g in patches do       -- one on top of another only lasts longer
        if g.kind == kind and g.army == army and VDist2(g.x, g.z, x, z) < g.radius * (grow and 1.1 or 0.6) then
            g.till = math.max(g.till, now + seconds)
            if grow and g.radius < most then
                g.radius = math.min(most, g.radius + grow)
                lay(g, seconds)
            end
            return
        end
    end
    if getn(patches) >= 64 then
        patches[1].entity:Destroy()
        remove(patches, 1)
    end
    if GROUNDS[kind].heal then Mycelium.Spread(army, x, z, radius, { seconds = seconds, bare = true }) end
    local g = { kind = kind, x = x, z = z, army = army, radius = radius, till = now + seconds, damage = damage, owner = owner }
    lay(g, seconds)
    insert(patches, g)
    if not patchThread then patchThread = ForkThread(patchLoop) end
end

-- A cloud of gnats in the air: it hurts whatever flies through it for a while.
function Gnats(army, pos, c, owner)
    local e = Entity()
    Warp(e, Vector(pos[1], pos[2], pos[3]))
    CreateEmitterAtEntity(e, army, FX .. 'gnats_cloud_emit.bp'):ScaleEmitter(c.radius / 3.5)
    ForkThread(function()
        for _ = 1, c.seconds * 2 do
            WaitTicks(5)
            for _, u in Struck(army, categories.AIR * categories.MOBILE - categories.UNTARGETABLE, pos[1], pos[3], c.radius) do
                local now = GetGameTimeSeconds()
                if math.abs(u:GetPosition()[2] - pos[2]) < 6 and (u.NPStung or 0) < now - 0.24 then      -- two clouds, at most twice
                    u.NPStung = now
                    Damage(gone(owner) and e or owner, pos, u, c.damage * 0.5, 'Normal')
                end
            end
        end
        e:Destroy()
    end)
end

-- 5. The veil: partial camouflage ----------------------------------------------------
-- Unseen by eyes while it does not fight. Radar and omni still find it.

local veiled, veilThread = {}, nil
local VEIL = Data.Passive('chl0207', 'Veil')

function Fights(u)
    for k = 1, u:GetWeaponCount() do
        local w = u:GetWeapon(k)
        if w and w:WeaponHasTarget() then return true end
    end
    return false
end

local function hide(u, v, on)
    v.on = on
    if v.cloak == nil then
        v.cloak = not u:IsIntelEnabled('Cloak')          -- leaves alone the one it already had
        if v.cloak then u:InitIntel(u.Army, 'Cloak') end
    end
    if v.cloak then
        if on then u:EnableIntel('Cloak') else u:DisableIntel('Cloak') end
    end
end

local function veilLoop()
    while getn(veiled) > 0 do
        WaitTicks(5)
        local now = GetGameTimeSeconds()
        for k = getn(veiled), 1, -1 do
            local u = veiled[k]
            if gone(u) then
                remove(veiled, k)
            else
                local v, health = u.NPVeil, u:GetHealth()
                if health < v.health - 0.5 or Fights(u) then v.calm = now + VEIL.calm end
                v.health = health
                local on = now < v.till and now >= v.calm or now < (v.thick or 0)
                if on ~= v.on then hide(u, v, on) end
                if now > v.till + 1 and not on then
                    u.NPVeil = nil
                    remove(veiled, k)
                end
            end
        end
    end
    veilThread = nil
end

-- `thick`: seconds it stays hidden even if it fights.
function Veil(u, seconds, thick)
    local now = GetGameTimeSeconds()
    if not u.NPVeil then
        u.NPVeil = { health = u:GetHealth(), calm = now + 1, on = false }
        insert(veiled, u)
        if not veilThread then veilThread = ForkThread(veilLoop) end
    end
    u.NPVeil.till = math.max(u.NPVeil.till or 0, now + seconds)
    if thick then u.NPVeil.thick = now + thick end
end

-- Whether some enemy has it on omni: a commander close by, or an omni sensor.
function Found(u)
    for army, brain in ipairs(ArmyBrains) do
        if IsEnemy(army, u.Army) then
            local blip = u:GetBlip(army)
            if blip and blip:IsOnOmni(army) then return true end
        end
    end
    return false
end

-- 6. Orders --------------------------------------------------------------------------
-- What a creature does by itself must not get in the way of what the player says.

local MOVE, BUILD, ATTACK, FORM_ATTACK, GUARD, PATROL, RECLAIM, REPAIR, CAPTURE, AGGRESSIVE = 2, 8, 10, 11, 15, 16, 19, 20, 21, 35
-- Orders that leave it free to fight as it likes: attack, patrol and attack-move.
local LOOSE = { [10] = true, [11] = true, [16] = true, [18] = true, [35] = true, [36] = true }

-- Goes there on its own account.
function Go(u, x, z)
    u.NPMine = { x, z }
    IssueClearCommands({ u })
    IssueMove({ u }, { x, GetSurfaceHeight(x, z), z })
end

local function mine(u, q)
    local m = u.NPMine
    return m and q.commandType == MOVE and q.x and VDist2Sq(q.x, q.z, m[1], m[2]) < 4
end

-- No orders, or only the ones it gave itself. The wild ones are always idle.
function Idle(u)
    if u.NPWild then return true end
    local list = u:GetCommandQueue()
    return not list[1] or not list[2] and mine(u, list[1]) or false
end

-- May it pick a fight by itself?
function Free(u)
    if u.NPWild then return true end
    if u:GetFireState() == 1 then return false end
    local q = u:GetCommandQueue()[1]
    return not q or LOOSE[q.commandType] or mine(u, q) or false
end

-- The player's orders, to go back to them afterwards.
function Orders(u)
    local r = {}
    if u.NPWild then return r end
    for _, q in ipairs(u:GetCommandQueue()) do
        if not mine(u, q) then insert(r, { kind = q.commandType, x = q.x, z = q.z, target = q.target, bp = q.blueprintId }) end
    end
    return r
end

function Resume(u, list)
    for _, q in ipairs(list) do
        local at = q.x and { q.x, GetSurfaceHeight(q.x, q.z), q.z }
        local target = q.target and not gone(q.target) and q.target
        if q.kind == BUILD then
            if at and q.bp then IssueBuildMobile({ u }, at, q.bp, {}) end
        elseif q.kind == RECLAIM or q.kind == REPAIR or q.kind == CAPTURE then
            if target or q.target and q.target.IsProp and not q.target:BeenDestroyed() then
                local give = q.kind == RECLAIM and IssueReclaim or q.kind == REPAIR and IssueRepair or IssueCapture
                give({ u }, q.target)
            end
        elseif q.kind == GUARD then
            if target then IssueGuard({ u }, target) end
        elseif (q.kind == ATTACK or q.kind == FORM_ATTACK) and target then
            IssueAttack({ u }, target)
        elseif at and (q.kind == PATROL or q.kind == PATROL + 2) then
            IssuePatrol({ u }, at)
        elseif at and (q.kind == AGGRESSIVE or q.kind == AGGRESSIVE + 1) then
            IssueAggressiveMove({ u }, at)
        elseif at and q.kind == MOVE then
            IssueMove({ u }, at)
        end
    end
end

-- 7. The creature --------------------------------------------------------------------

local function clip(u, name)
    local id = u.Blueprint.Display.NPBody or string.upper(u.UnitId)
    return MOD .. '/units/' .. id .. '/' .. id .. '_a' .. name .. '.sca'
end

-- Whatever has abilities, creature or building: on their own, or when the player says.
-- lua/chdata.lua lists them; the unit script says how, in its class:
--   Abilities = { Charge = {
--       Use = function(self, a, x, z, target) ... end,    returns false if it can't
--       Auto = function(self, a) return x, z, target end, nothing if it isn't the moment
--   } }
function Skilled(Base) return ClassUnit(Base) {
    Abilities = {},

    OnCreate = function(self)
        Base.OnCreate(self)
        self.NPFury = 1            -- multiplies all its damage
        self.NPReady, self.NPAuto = {}, {}
        for _, a in ipairs(self:Skills()) do self.NPAuto[a.id] = not a.manual end
    end,

    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        for _, what in self.Abilities do
            if what.Auto then self:ForkThread(self.Instinct) break end
        end
    end,

    Skills = function(self)
        return (Data.Brood[self.UnitId] or {}).abilities or {}
    end,

    -- (some come with an improvement: `needs`)
    Skill = function(self, id)
        local a = Data.Ability(self.UnitId, id)
        if a and a.needs and not self:HasEnhancement(a.needs) then return end
        return a
    end,

    Ready = function(self, id)
        return not self.Dead and (self.NPReady[id] or 0) <= GetGameTimeSeconds()
    end,

    Use = function(self, id, x, z, target)
        local a, what = self:Skill(id), self.Abilities[id]
        if not a or not what or not self:Ready(id) or self:GetFractionComplete() < 1 or self:IsUnitState('Attached') then return false end
        if what.Use(self, a, x, z, target) == false then return false end
        if a.cooldown then self.NPReady[id] = GetGameTimeSeconds() + a.cooldown end
        self:Tell()
        return true
    end,

    SetAuto = function(self, id, on)
        if self:Skill(id) then
            self.NPAuto[id] = on
            self:Tell()
        end
    end,

    -- what the panel shows of the ones a person commands
    Tell = function(self)
        if self.Brain.BrainType ~= 'Human' then return end
        Sync.ChthonState = Sync.ChthonState or {}
        local lacks
        for _, a in ipairs(self:Skills()) do
            if a.needs and not self:HasEnhancement(a.needs) then
                lacks = lacks or {}
                lacks[a.id] = true
            end
        end
        Sync.ChthonState[self.EntityId] = { auto = table.copy(self.NPAuto), ready = table.copy(self.NPReady), lacks = lacks }
    end,

    Instinct = function(self)
        WaitSeconds(0.2 + Random() * 0.7)
        while not self.Dead do
            if not self.NPBusy and not self:IsStunned() then
                for _, a in ipairs(self:Skills()) do
                    local what = self.Abilities[a.id]
                    if what.Auto and self.NPAuto[a.id] and self:Ready(a.id) and self:Skill(a.id) then
                        local x, z, target = what.Auto(self, a)
                        if x and self:Use(a.id, x, z, target) then break end
                    end
                end
            end
            WaitSeconds(0.7)
        end
    end,
} end

-- Makes a creature of any class that walks.
function Body(Walker)
    local Base = Skilled(Walker)
    return ClassUnit(Base) {
    ShowUnitDestructionDebris = false,
    GoreScale = 1,

    OnStopBeingBuilt = function(self, builder, layer)
        Base.OnStopBeingBuilt(self, builder, layer)
        self:Rest()
    end,

    -- Walks until `where()` (x, z; nothing if it is gone) is closer than `range` and
    -- then does it. Any other order stops it.
    Approach = function(self, range, where, what)
        if self.NPGoing then KillThread(self.NPGoing) end
        self.NPGoing = self:ForkThread(function(self)
            local gx, gz
            while true do
                local x, z = where()
                if not x then break end
                local p = self:GetPosition()
                if VDist2(p[1], p[3], x, z) <= range then
                    if gx then IssueClearCommands({ self }) end
                    self.NPGoing = nil
                    what()
                    return
                end
                if not gx or VDist2(gx, gz, x, z) > 3 then
                    gx, gz = x, z
                    Go(self, x, z)
                elseif self:IsIdleState() or not Idle(self) then
                    break
                end
                WaitTicks(3)
            end
            self.NPGoing = nil
        end)
    end,

    -- breathing, while it stands still
    Rest = function(self)
        if self.Resting or self.Dead then return end
        self.Resting = CreateAnimator(self)
        self.Resting:PlayAnim(clip(self, 'idle'), true)
        self.Trash:Add(self.Resting)
    end,

    OnMotionHorzEventChange = function(self, new, old)
        if old == 'Stopped' and self.Resting then
            self.Resting:Destroy()
            self.Resting = nil
        end
        Base.OnMotionHorzEventChange(self, new, old)
        if new == 'Stopped' then self:Rest() end
    end,

    -- A clip on top of the walk. With no `seconds` it stays until Calm().
    Act = function(self, name, rate, seconds, loop)
        if self.ActThread then KillThread(self.ActThread) self.ActThread = nil end
        if not self.Acting then
            self.Acting = CreateAnimator(self)
            self.Acting:SetPrecedence(20)
            self.Trash:Add(self.Acting)
        end
        self.Acting:PlayAnim(clip(self, name), loop or false):SetRate(rate or 1)
        if seconds then
            self.ActThread = self:ForkThread(function(self)
                WaitSeconds(seconds)
                self.ActThread = nil
                self:Calm()
            end)
        end
        return self.Acting
    end,

    Calm = function(self)
        if self.ActThread then KillThread(self.ActThread) self.ActThread = nil end
        if self.Acting then
            self.Acting:Destroy()
            self.Acting = nil
        end
    end,

    -- it bursts, it does not explode
    CreateDestructionEffects = function(self, overkill)
        CreateEmitterAtBone(self, 0, self.Army, FX .. 'gore_emit.bp'):ScaleEmitter(self.GoreScale)
        CreateEmitterAtBone(self, 0, self.Army, FX .. 'gore_drops_emit.bp'):ScaleEmitter(self.GoreScale)
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:Calm()
        Base.OnKilled(self, instigator, type, overkill)
    end,
} end
Creature = Body(CWalkingLandUnit)

-- What the player asks for from the panel (hook/lua/SimCallbacks.lua): `units` are
-- theirs. data: id; auto = true or false to switch it, or x, z and target to use it.
function Command(units, data)
    local id, list = data.id, {}
    for _, u in ipairs(units) do
        if not gone(u) and u.Skill and u:Skill(id) then insert(list, u) end
    end
    if getn(list) == 0 then return end
    if data.auto ~= nil then
        for _, u in ipairs(list) do u:SetAuto(id, data.auto and true or false) end
        return
    end
    local a, army = list[1]:Skill(id), list[1].Army
    local x, z, target = tonumber(data.x), tonumber(data.z), nil
    if a.target then
        if not x or not z then return end
        if a.target == 'enemy' then
            target = data.target and GetEntityById(data.target)
            if target and (gone(target) or not IsUnit(target) or not IsEnemy(army, target.Army)) then target = nil end
            if not target then
                -- the closest one it can see to where the player clicked
                local seen = {}
                for _, u in Around(army, GROUND, x, z, 5, 'Enemy') do
                    local blip = u:GetBlip(army)
                    if blip and (blip:IsSeenNow(army) or blip:IsOnRadar(army)) then insert(seen, u) end
                end
                target = Nearest(seen, x, z)
            end
            if not target then return end
        elseif a.target == 'wreck' then
            target = Wreck(x, z, 7)
            if not target then return end
        end
    end
    if a.one then
        -- only one of them: the closest that is ready
        local best, dmin
        for _, u in ipairs(list) do
            if u:Ready(id) and not u.NPBusy then
                local p = u:GetPosition()
                local d = x and VDist2Sq(p[1], p[3], x, z) or 0
                if not dmin or d < dmin then best, dmin = u, d end
            end
        end
        if best then best:Use(id, x, z, target) end
        return
    end
    -- all of them, each keeping its place in the group
    local cx, cz, n = 0, 0, getn(list)
    for _, u in ipairs(list) do
        local p = u:GetPosition()
        cx, cz = cx + p[1] / n, cz + p[3] / n
    end
    for _, u in ipairs(list) do
        local tx, tz = x, z
        if a.target == 'ground' and n > 1 then
            local p = u:GetPosition()
            local dx, dz = p[1] - cx, p[3] - cz
            local far = math.max(1, math.sqrt(dx * dx + dz * dz) / 8)
            tx, tz = x + dx / far, z + dz / far
        end
        u:Use(id, tx, tz, target)
    end
end

-- Whether a blow came from in front.
function InFront(u, instigator, vector, damageType)
    if not vector or not vector[1] or not instigator or instigator == u or damageType == 'Reclaimed' then return false end
    local h, l = u:GetHeading(), math.sqrt(vector[1] * vector[1] + vector[3] * vector[3])
    return l > 0.01 and (vector[1] * math.sin(h) + vector[3] * math.cos(h)) / l < -0.5
end

-- The closest wreck to a place, with something left to eat.
function Wreck(x, z, radius)
    local best, dmin
    for _, w in GetReclaimablesInRect(Rect(x - radius, z - radius, x + radius, z + radius)) or {} do
        if w.IsWreckage and not w:BeenDestroyed() and (w.MaxMassReclaim or 0) * (w.ReclaimLeft or 0) > 4 then
            local q = w:GetPosition()
            local d = VDist2(x, z, q[1], q[3])
            if d < radius and (not dmin or d < dmin) then best, dmin = w, d end
        end
    end
    return best, dmin
end

-- The ones that help walk behind the closest fighters, not in front of them.
-- Only for creatures nobody commands (the map sets NPWild).
function Shadow(self, behind)
    while not self.Dead do
        if self.NPWild then
            local p = self:GetPosition()
            local friend = Nearest(Around(self.Army, BROOD - HELPERS, p[1], p[3], 70, 'Ally'), p[1], p[3])
            if friend then
                local f = friend:GetPosition()
                local x, z = f[1], f[3]
                local foe = Nearest(Around(self.Army, GROUND, x, z, 40, 'Enemy'), x, z)
                if foe then
                    local q = foe:GetPosition()
                    local d = math.max(0.1, VDist2(x, z, q[1], q[3]))
                    x, z = x + (x - q[1]) / d * behind, z + (z - q[3]) / d * behind
                    if Hooks.Blocked and Hooks.Blocked(x, z) then x, z = f[1], f[3] end
                end
                if VDist2(p[1], p[3], x, z) > 3 then
                    IssueClearCommands({ self })
                    IssueMove({ self }, { x, GetSurfaceHeight(x, z), z })
                end
            end
        end
        WaitSeconds(2.5)
    end
end

-- 8. Weapons ---------------------------------------------------------------------------
-- Blueprint fields of ours: NPClip and NPRate (what it plays), NPHit (seconds until
-- it lands), NPClipTime.

local function strength(weapon)
    return (weapon.Blueprint.Damage + (weapon.DamageMod or 0)) * (weapon.unit.NPFury or 1)
end
Strength = strength

-- Claws, teeth and horns: no projectile, it lands when the clip gets there.
-- With a DamageRadius it hits everything around the target.
Strike = ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, bp = self.unit, self.Blueprint
        local target = self:GetCurrentTarget()
        if not target or unit.Dead or unit.NPBusy then return end
        if target.GetSource then target = target:GetSource() end
        if gone(target) then return end
        if bp.NPClip then unit:Act(bp.NPClip, bp.NPRate, bp.NPClipTime or 0.7) end
        unit:ForkThread(function()
            WaitSeconds(bp.NPHit or 0.25)
            if unit.Dead or gone(target) then return end
            if bp.Audio.Fire then self:PlaySound(bp.Audio.Fire) end
            self:Land(target, strength(self))
        end)
    end,

    Land = function(self, target, amount)
        local unit, bp = self.unit, self.Blueprint
        local p = target:GetPosition()
        if (bp.DamageRadius or 0) > 0 then
            DamageArea(unit, p, bp.DamageRadius, amount, bp.DamageType, false, false)
        else
            Damage(unit, unit:GetPosition(), target, amount, bp.DamageType)
        end
        CreateEmitterAtEntity(target, unit.Army, '/effects/emitters/destruction_explosion_sparks_02_emit.bp'):ScaleEmitter(bp.NPSparks or 0.35)
        if unit.OnStrike then unit:OnStrike(target, self) end
    end,
}

-- It does not let go of what it has jumped on: first that, and then what it was doing.
-- Unless it gets away, or is too much for it.
local BIG = categories.COMMAND + categories.EXPERIMENTAL + categories.STRUCTURE

function Stick(u, target)
    if u.NPWild or gone(target) or EntityCategoryContains(BIG, target) then return end
    local list = Orders(u)
    local first = list[1]
    if first and (not LOOSE[first.kind] or first.kind == ATTACK or first.kind == FORM_ATTACK) then return end
    IssueClearCommands({ u })
    IssueAttack({ u }, target)
    Resume(u, list)
    if u.NPSticking then KillThread(u.NPSticking) end
    u.NPSticking = u:ForkThread(function(u)
        while true do
            WaitTicks(8)
            local now = u:GetCommandQueue()[1]
            if gone(target) or not now or now.commandType ~= ATTACK or now.target ~= target then break end
            local p, q = u:GetPosition(), target:GetPosition()
            if VDist2(p[1], p[3], q[1], q[3]) > 6 then
                IssueClearCommands({ u })
                Resume(u, list)
                break
            end
        end
        u.NPSticking = nil
    end)
end

-- A leap onto something a few steps away, to close in: it lands biting. Never while it
-- is told to go somewhere else. Fields: NPHeight and NPTicks, how it flies.
Pounce = ClassWeapon(Strike) {
    OnFire = function(self)
        local unit, bp, target = self.unit, self.Blueprint, self:GetCurrentTarget()
        if not target or unit.Dead or unit.NPBusy or unit.BuildingUnit or unit:IsStunned() or not Free(unit) or unit:IsUnitState('Attached') then return end
        if target.GetSource then target = target:GetSource() end
        if gone(target) then return end
        local p, q = unit:GetPosition(), target:GetPosition()
        local d = VDist2(p[1], p[3], q[1], q[3])
        local near = ((target.Blueprint.SizeX or 1) + (unit.Blueprint.SizeZ or 1)) * 0.45
        if d < near + 0.5 then return end
        local x, z = p[1] + (q[1] - p[1]) * (d - near) / d, p[3] + (q[3] - p[3]) * (d - near) / d
        if not Open(x, z) then return end
        unit:SetOrientation(import('/lua/utilities.lua').QuatFromXZDirection(q[1] - p[1], q[3] - p[3]), true)
        Vault(unit, x, z, bp.NPHeight or 1.2, bp.NPTicks or 5, function(u)
            if gone(target) then return end
            local r = target:GetPosition()
            if VDist2(r[1], r[3], x, z) > near + 2.5 then return end        -- it got away
            u:Act(bp.NPClip, 1.4, bp.NPClipTime or 0.5)
            if bp.Audio.Fire then self:PlaySound(bp.Audio.Fire) end
            self:Land(target, strength(self))
            Stick(u, target)
        end)
    end,
}

-- Spits and shells. Works out the throw itself, so it needs no turret:
--   NPBones (one shot from each in turn), NPShots, NPGap, NPSpeed (over the ground),
--   NPDrop (gravity: how high it arches), NPSpread, NPHoming (degrees a second it turns
--   after its target: for aircraft), NPSides (two arms, in turns: Muzzle_L and Muzzle_R).
Lob = ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, bp = self.unit, self.Blueprint
        local target = self:GetCurrentTarget()
        local at = self:GetCurrentTargetPos()
        if unit.Dead or unit.NPBusy or not (target or at) then return end
        local bones, side = bp.NPBones, ''
        if bp.NPSides then             -- one arm and then the other: a clip for each
            self.Left = not self.Left
            side = self.Left and 'L' or 'R'
            bones = { 'Muzzle_' .. side }
        end
        if bp.NPClip then unit:Act(bp.NPClip .. side, bp.NPRate, bp.NPClipTime or 0.9) end
        unit:ForkThread(function()
            if bp.NPHit then WaitSeconds(bp.NPHit) end
            for k = 1, bp.NPShots or 1 do
                if unit.Dead then return end
                self:Throw(bones[math.mod(k - 1, getn(bones)) + 1], target, at)
                if bp.Audio.Fire then self:PlaySound(bp.Audio.Fire) end
                if k < (bp.NPShots or 1) then WaitSeconds(bp.NPGap) end
            end
        end)
    end,

    -- `exact`: right there, without spread
    Throw = function(self, bone, target, at, exact)
        local unit, bp = self.unit, self.Blueprint
        local from = unit:GetPosition(bone)
        local x, y, z = at and at[1] or from[1], at and at[2] or from[2], at and at[3] or from[3]
        local vx, vz = 0, 0
        if target and not target:BeenDestroyed() then
            local p = target:GetPosition()
            x, y, z = p[1], p[2] + (target.Blueprint.SizeY or 0.6) * 0.4, p[3]
            if target.GetVelocity then
                local a, _, c = target:GetVelocity()
                vx, vz = (a or 0) * 10, (c or 0) * 10       -- it moves per tick
            end
        end
        local t = math.max(0.15, VDist2(from[1], from[3], x, z) / bp.NPSpeed)
        x, z = x + vx * t * 0.85, z + vz * t * 0.85          -- where it will be
        local s = exact and 0 or bp.NPSpread or 0
        if s > 0 then
            local a, r = Random() * 6.28, s * math.sqrt(Random())
            x, z = x + math.cos(a) * r, z + math.sin(a) * r
        end
        local g = bp.NPDrop or 0
        local proj = self:CreateProjectileForWeapon(bone)
        if not proj or proj:BeenDestroyed() then return end
        if (unit.NPFury or 1) ~= 1 then proj.DamageData.DamageAmount = strength(self) end
        proj.NPOwner = unit
        if bp.NPHoming and target and not target:BeenDestroyed() then
            proj:SetNewTarget(target)
            proj:TrackTarget(true)
            proj:SetTurnRate(bp.NPHoming)
        end
        proj.NPTime, proj.NPGoal = t, { x, y, z }          -- how long it takes, and to where
        proj:SetBallisticAcceleration(-g)
        proj:SetVelocity((x - from[1]) / t, (y - from[2]) / t + 0.5 * g * t, (z - from[3]) / t)
        if bp.NPMuzzle then CreateAttachedEmitter(unit, bone, unit.Army, FX .. bp.NPMuzzle .. '_emit.bp'):ScaleEmitter(bp.NPMuzzleScale or 0.5) end
        return proj
    end,
}
