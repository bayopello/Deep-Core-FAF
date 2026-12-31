-- What swims: reefs that float, and are alive. Torpedoes are eels, depth charges are eggs, and
-- the great ones do not shoot at a ship: they hold it.

local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Spit = import('/mods/the_chthon/lua/chspit.lua').Spit
local Units = import('/lua/defaultunits.lua')
local Weapon = import('/lua/sim/weapon.lua').Weapon
local Entity = import('/lua/sim/entity.lua').Entity

local FX = Chthon.FX
local gone = Chthon.Gone
local getn, insert, remove = table.getn, table.insert, table.remove

NAVY = categories.NAVAL * categories.MOBILE - categories.UNTARGETABLE
AFLOAT = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

-- 1. The body ------------------------------------------------------------------------------
-- It never stops moving what hangs from it.

function Swims(Hull)
    local Base = Chthon.Body(Hull)
    return ClassUnit(Base) {
        OnMotionHorzEventChange = function(self, new, old)
            Hull.OnMotionHorzEventChange(self, new, old)
        end,
    }
end
Swimmer = Swims(Units.SeaUnit)
Diver = Swims(Units.SubUnit)

-- 2. Eels: torpedoes that are alive ------------------------------------------------------------
-- Weapon fields: NPBones (one from each in turn), NPShots, NPGap.

Eels = ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, bp, target = self.unit, self.Blueprint, self:GetCurrentTarget()
        if unit.Dead or unit.NPBusy or not target then return end
        if target.GetSource then target = target:GetSource() end
        unit:ForkThread(function(unit)
            local n = self.Mouths or bp.NPShots or 1
            for k = 1, n do
                if unit.Dead or gone(target) then return end
                local bone = bp.NPBones[math.mod(k - 1, getn(bp.NPBones)) + 1]
                local eel = self:CreateProjectileForWeapon(bone)
                if eel and not eel:BeenDestroyed() then
                    if (unit.NPFury or 1) ~= 1 then eel.DamageData.DamageAmount = Chthon.Strength(self) end
                    eel.NPOwner = unit
                    Loose(eel, unit:GetPosition(bone), unit:GetPosition(), target)
                end
                if bp.Audio.Fire then self:PlaySound(bp.Audio.Fire) end
                if k < n then WaitSeconds(bp.NPGap or 0.2) end
            end
        end)
    end,
}

-- An eel leaves a mouth, away from the body, and then looks for its prey.
function Loose(eel, from, body, target)
    local q = target:GetPosition()
    local dx, dz = q[1] - body[1], q[3] - body[3]
    local d = math.max(0.1, math.sqrt(dx * dx + dz * dz))
    local sx, sz = from[1] - body[1], from[3] - body[3]
    eel:SetNewTarget(target)
    eel:SetVelocity(dx / d * 5 + sx, from[2] > GetSurfaceHeight(from[1], from[3]) and 1.5 or 0, dz / d * 5 + sz)
end

Eel = ClassProjectile(Spit) {
    OnCreate = function(self, inWater)
        Spit.OnCreate(self, inWater)
        self:SetCollisionShape('Sphere', 0, 0, 0, 0.8)
        local p = self:GetPosition()
        if inWater or p[2] < GetSurfaceHeight(p[1], p[3]) - 0.05 then
            self:Swim()
        else
            self:SetBallisticAcceleration(-20)
            self:TrackTarget(false)
            self:SetTurnRate(0)
        end
    end,

    Swim = function(self)
        if self.NPWet then return end
        self.NPWet = true
        self:SetBallisticAcceleration(0)
        self:TrackTarget(true)
        self:SetTurnRate(self.Blueprint.Physics.TurnRate)
        CreateEmitterOnEntity(self, self.Army, '/effects/emitters/torpedo_underwater_wake_02_emit.bp')
        self:ForkThread(self.Hunt)
    end,

    OnEnterWater = function(self)
        Spit.OnEnterWater(self)
        self:SetVelocity(6)
        self:SetAcceleration(6)
        self:Swim()
    end,

    -- dead prey: the next one
    Hunt = function(self)
        while not self:BeenDestroyed() do
            WaitTicks(3)
            if self:BeenDestroyed() then return end
            local t = self:GetTrackingTarget()
            if not t or gone(t) then
                local p = self:GetPosition()
                local new = Chthon.Nearest(Chthon.Struck(self.Army, NAVY, p[1], p[3], 14), p[1], p[3])
                if new then self:SetNewTarget(new) else WaitSeconds(1) end
            end
        end
    end,
}

-- 3. Roe: it sinks, and it bursts when it is beside somebody. It is an egg: there is nothing in
-- it that an anti-torpedo turret understands.

Roe = ClassProjectile(Spit) {
    OnEnterWater = function(self)
        Spit.OnEnterWater(self)
        local vx, _, vz = self:GetVelocity()
        local p = self:GetPosition()
        Chthon.Burst(self.Army, { p[1], GetSurfaceHeight(p[1], p[3]), p[3] }, { 'splash' }, 0.6)
        self:SetBallisticAcceleration(0)
        self:SetVelocity(vx * 1.5, -3.4, vz * 1.5)
        self:ForkThread(self.Sink)
    end,

    Sink = function(self)
        local prey = self.NPPrey
        for k = 1, 60 do
            WaitTicks(1)
            if self:BeenDestroyed() or self.NPBurst then return end
            local p = self:GetPosition()
            -- it leans towards who is close
            if k == 1 or math.mod(k, 5) == 0 then
                if not prey or gone(prey) then prey = Chthon.Nearest(Chthon.Struck(self.Army, AFLOAT, p[1], p[3], 6), p[1], p[3]) end
                if prey and not gone(prey) then
                    local q = prey:GetPosition()
                    local d = VDist2(p[1], p[3], q[1], q[3])
                    local v = math.min(2.4, d) / math.max(d, 0.1)
                    self:SetVelocity((q[1] - p[1]) * v, -3.4, (q[3] - p[3]) * v)
                elseif k > 1 then
                    self:SetVelocity(0, -3.4, 0)
                end
            end
            if prey and not gone(prey) then
                local q, bp = prey:GetPosition(), prey.Blueprint
                if VDist2(p[1], p[3], q[1], q[3]) < 1 + math.max(bp.SizeX or 1, bp.SizeZ or 1) * 0.5 and p[2] <= q[2] + 0.6 then break end
            end
            if p[2] < GetTerrainHeight(p[1], p[3]) + 0.5 then break end
        end
        if not self:BeenDestroyed() then self:OnImpact('Underwater') end
    end,

    OnImpact = function(self, kind, target)
        if self.NPBurst then return end
        if kind == 'Water' then return end          -- it goes on, down
        self.NPBurst = true
        local p = self:GetPosition()
        local y = GetSurfaceHeight(p[1], p[3])
        if y > p[2] and y - p[2] < 9 then Chthon.Burst(self.Army, { p[1], y, p[3] }, { 'splash', 'foam' }, 1.1) end
        Spit.OnImpact(self, kind, target)
    end,
}

-- The weapon that throws them: like any other throw, but it remembers for whom.
Roes = ClassWeapon(Chthon.Lob) {
    Throw = function(self, bone, target, at, exact)
        local egg = Chthon.Lob.Throw(self, bone, target, at, exact)
        if egg then egg.NPPrey = target end
        return egg
    end,

    -- a ring of them around the one that lays them
    Ring = function(self, bone, n, near, far)
        local unit = self.unit
        local p = unit:GetPosition()
        for k = 1, n do
            local a, r = k * 6.28 / n * 2.4, near + (far - near) * math.mod(k, 3) / 2
            local x, z = p[1] + math.cos(a) * r, p[3] + math.sin(a) * r
            if GetSurfaceHeight(x, z) > GetTerrainHeight(x, z) + 0.3 then Chthon.Lob.Throw(self, bone, nil, { x, GetSurfaceHeight(x, z), z }, true) end
            if math.mod(k, 3) == 0 then WaitTicks(1) end
        end
    end,
}

-- 4. The whirlpool of the Maelstrom ------------------------------------------------------------------

local pools = {}

-- `w`: radius, seconds, pull (steps a second at the edge), damage (a second in the middle).
function Whirl(army, owner, x, z, w)
    for _, o in pools do            -- one inside another: it only lasts longer
        if o.army == army and VDist2(o.x, o.z, x, z) < w.radius * 0.6 then o.till = GetGameTimeSeconds() + w.seconds return end
    end
    local o = { army = army, x = x, z = z, till = GetGameTimeSeconds() + w.seconds }
    insert(pools, o)
    local y = GetSurfaceHeight(x, z)
    local e = Entity()
    e.Army = army
    Warp(e, Vector(x, y, z))
    for _, name in { 'whirl', 'whirl_foam', 'foam' } do CreateEmitterAtEntity(e, army, FX .. name .. '_emit.bp'):ScaleEmitter(w.radius / 10) end
    Chthon.Cue(e, 'Whirl')
    ForkThread(function()
        local beat = 0
        while GetGameTimeSeconds() < o.till do
            WaitTicks(1)
            beat = beat + 1
            for _, u in Chthon.Struck(army, AFLOAT, x, z, w.radius) do
                if not gone(u) and u.Layer ~= 'Land' then
                    local p = u:GetPosition()
                    local dx, dz = x - p[1], z - p[3]
                    local d = math.sqrt(dx * dx + dz * dz)
                    local mobile = EntityCategoryContains(categories.MOBILE, u)
                    if mobile and d > 1.2 and not u.NPHeld and not u.NPShoved then
                        -- in and around; what is heavy, less
                        local heavy = EntityCategoryContains(categories.EXPERIMENTAL, u) and 0.15 or EntityCategoryContains(categories.TECH3, u) and 0.45 or 1
                        local v = w.pull / 10 * heavy * math.min(1, 0.35 + 0.65 * (1 - d / (w.radius + 2)))
                        local nx, nz = p[1] + (dx * 0.8 - dz * 0.6) / d * v, p[3] + (dz * 0.8 + dx * 0.6) / d * v
                        if Chthon.Deep(nx, nz) then u:SetPosition({ nx, p[2], nz }, true) end
                    end
                    if math.mod(beat, 10) == 0 then Damage(gone(owner) and e or owner, p, u, w.damage * math.max(0.3, 1 - d / (w.radius + 1)), 'Normal') end
                end
            end
        end
        for k = getn(pools), 1, -1 do if pools[k] == o then remove(pools, k) end end
        e:Destroy()
    end)
end

-- The breath of the Maelstrom: on the water it opens it; on land it is only a very bad blow.
Breath = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        local p, army, owner = table.copy(self:GetPosition()), self.Army, self.NPOwner
        Spit.OnImpact(self, kind, target)
        if kind == 'Shield' then return end
        if GetSurfaceHeight(p[1], p[3]) > GetTerrainHeight(p[1], p[3]) + 0.6 then
            Whirl(army, owner, p[1], p[3], Data.Passive('chs0302', 'Whirl'))
        else
            Chthon.Ground('mire', p, army, 5, 8, 70, owner)
        end
    end,
}

-- 5. Against torpedoes ------------------------------------------------------------------------------------
-- It takes one out of the water. `back`: the bones it comes out of again, on its way to whoever
-- threw it.

function Snapper(back) return ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, prey = self.unit, self:GetCurrentTarget()
        if unit.Dead or unit:GetFractionComplete() < 1 or not prey or prey:BeenDestroyed() or prey.NPCaught or IsUnit(prey) then return end
        prey.NPCaught = true
        local p, d, from = table.copy(prey:GetPosition()), prey.DamageData or {}, prey.GetLauncher and prey:GetLauncher()
        local damage = { DamageAmount = d.DamageAmount or 200, DamageRadius = d.DamageRadius or 0, DamageType = d.DamageType or 'Normal', DamageFriendly = false }
        Chthon.Burst(unit.Army, p, { 'foam', 'spark' }, 0.7)
        if self.Blueprint.Audio.Fire then self:PlaySound(self.Blueprint.Audio.Fire) end
        prey:Destroy()
        if unit.OnSnap then unit:OnSnap(p) end
        if not back or gone(from) then return end
        unit:ForkThread(function(unit)
            WaitSeconds(0.6)
            if unit.Dead or gone(from) then return end
            local q, best, dmin = from:GetPosition(), nil, nil
            for _, bone in back do
                local b = unit:GetPosition(bone)
                local d = VDist3(b, q)
                if not dmin or d < dmin then best, dmin = bone, d end
            end
            local eel = unit:CreateProjectileAtBone('/mods/the_chthon/projectiles/CHEel/CHEel_proj.bp', best)
            if not eel or eel:BeenDestroyed() then return end
            eel.NPOwner = unit
            eel.DamageData = damage
            Loose(eel, unit:GetPosition(best), unit:GetPosition(), from)
        end)
    end,
} end

-- 6. To the bottom, alone: what comes near those that are together ---------------------------------------------

-- How many of its own kind there are around it.
function Shoal(u, radius)
    local p, n = u:GetPosition(), 0
    for _, other in Chthon.Around(u.Army, categories.CHTHON * categories.NAVAL * categories.MOBILE, p[1], p[3], radius, 'Ally') do
        if other ~= u and not gone(other) and other.UnitId == u.UnitId then n = n + 1 end
    end
    return n
end
