-- What flies. Creatures like the others, with wings: they do not burn fuel, they do not
-- make turns like a plane, and some of them are the bomb.

local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Spit = import('/mods/the_chthon/lua/chspit.lua').Spit
local Units = import('/lua/defaultunits.lua')
local Weapon = import('/lua/sim/weapon.lua').Weapon

local FX = Chthon.FX
local gone = Chthon.Gone
local getn, insert = table.getn, table.insert

PLANES = categories.AIR * categories.MOBILE - categories.UNTARGETABLE
GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

-- 1. The body -----------------------------------------------------------------------------
-- The same as that of the ones that walk, but it never stops moving its wings, and when it
-- dies it bursts in the air and what is left falls.

function Wings(Flyer)
    local Base = Chthon.Body(Flyer)
    return ClassUnit(Base) {
        ContrailEffects = {},
        BeamExhaustCruise = false,
        BeamExhaustIdle = false,

        OnMotionHorzEventChange = function(self, new, old)
            Flyer.OnMotionHorzEventChange(self, new, old)
        end,

        -- faster when it is in a hurry
        OnMotionVertEventChange = function(self, new, old)
            Flyer.OnMotionVertEventChange(self, new, old)
            if self.Resting then self.Resting:SetRate((new == 'Bottom' or new == 'Down') and 0.35 or 1) end
        end,

        CreateUnitAirDestructionEffects = function(self, scale)
            local bp = self.Blueprint
            Chthon.Burst(self.Army, self:GetPosition(), { 'gore', 'gore_drops', 'hatch' }, 0.6 + (bp.SizeX or 1) * 0.25)
        end,
    }
end
Flyer = Wings(Units.AirUnit)
Carrier = Wings(Units.AirTransport)

-- Whether it has been told to fight: by an order to attack, to patrol or to go with others.
function Told(u)
    return u.NPWild or u:IsUnitState('Attacking') or u:IsUnitState('Patrolling') or u:IsUnitState('Guarding')
end

-- 2. What throws itself -----------------------------------------------------------------------
-- It has one shot, and it is the shot. It only does it when it is told to fight, or by
-- itself if the ability Dive is on automatic. In the air it is a projectile with its face.

Dive = ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, bp = self.unit, self.Blueprint
        local target, at = self:GetCurrentTarget(), self:GetCurrentTargetPos()
        if unit.Dead or unit.NPSpent or unit:IsUnitState('Attached') or not (target or at) then return end
        if target and target.GetSource then target = target:GetSource() end
        unit.NPSpent = true
        local p, turn, army = table.copy(unit:GetPosition()), unit:GetOrientation(), unit.Army
        local proj = self:CreateProjectileForWeapon(0)
        if not proj or proj:BeenDestroyed() then unit.NPSpent = nil return end
        Warp(proj, Vector(p[1], p[2], p[3]))
        proj:SetOrientation(turn, true)
        proj:SetDrawScale(unit.Blueprint.Display.UniformScale)
        proj.NPTurn = bp.NPHoming or 160
        proj:Aim(target, at)
        if bp.Audio.Fire then proj:PlaySound(bp.Audio.Fire) end
        CreateEmitterAtEntity(proj, army, FX .. 'gore_drops_emit.bp'):ScaleEmitter(0.4)
        unit:Destroy()
    end,
}

function Diving(Base) return ClassUnit(Base) {
    Abilities = {
        Dive = {
            Use = function(self, a, x, z, target)
                if gone(target) then return false end
                IssueClearCommands({ self })
                IssueAttack({ self }, target)
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Base.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(self.Nerve)
    end,

    Nerve = function(self)
        local w = self:GetWeaponByLabel('Dive')
        while not self.Dead do
            w:SetEnabled((self.NPAuto.Dive and self:GetFireState() ~= 1 and Chthon.Free(self) or Told(self)) and true or false)
            WaitTicks(4)
        end
    end,
} end

-- On its way. If what it was going for is dead, it goes for the next one.
Plunge = ClassProjectile(Spit) {
    Prey = GROUND,
    Fuse = 0,           -- bursts this close to its prey, without touching it

    Aim = function(self, target, at)
        self.NPPrey, self.NPAt = target, at and table.copy(at)
        self:Chase()
        self:ForkThread(self.Follow)
    end,

    Chase = function(self)
        local t = self.NPPrey
        if t and not gone(t) then
            self:SetNewTarget(t)
        elseif self.NPAt then
            self:SetNewTargetGround(Vector(self.NPAt[1], self.NPAt[2], self.NPAt[3]))
        end
        self:TrackTarget(true)
        self:SetTurnRate(self.NPTurn)
    end,

    Follow = function(self)
        while not self:BeenDestroyed() do
            WaitTicks(1)
            if self:BeenDestroyed() or self.NPBurst then return end
            local t, p = self.NPPrey, self:GetPosition()
            if t and gone(t) then
                local near = {}
                for _, u in Chthon.Struck(self.Army, self.Prey, p[1], p[3], 16) do insert(near, u) end
                self.NPPrey = Chthon.Nearest(near, p[1], p[3])
                if self.NPPrey then
                    self:Chase()
                else
                    self:TrackTarget(false)
                    self:SetBallisticAcceleration(-14)
                    return
                end
            elseif t then
                self.NPAt = table.copy(t:GetPosition())
                if self.Fuse > 0 and VDist3(p, self.NPAt) < self.Fuse + (t.Blueprint.SizeX or 1) * 0.5 then
                    self:OnImpact('Air')
                    return
                end
            end
        end
    end,

    OnImpact = function(self, kind, target)
        if self.NPBurst then return end
        self.NPBurst = true
        self:Bang(kind, target, table.copy(self:GetPosition()))
        Spit.OnImpact(self, kind, target)
    end,

    Bang = function(self, kind, target, p) end,
}

-- each creature that is a bomb, as it is in the air: CHFly…, in projectiles
FlyCinder = ClassProjectile(Plunge) {}
FlyMartyr = ClassProjectile(Plunge) {}
FlyVespid = ClassProjectile(Plunge) { Prey = categories.ALLUNITS - categories.UNTARGETABLE - categories.WALL }

FlyPuffer = ClassProjectile(Plunge) {
    Prey = PLANES,
    Fuse = 1.6,
    Bang = function(self, kind, target, p)
        local d = Data.Passive('cha0207', 'Dust')
        for _, u in Chthon.Struck(self.Army, PLANES, p[1], p[3], d.radius) do
            if math.abs(u:GetPosition()[2] - p[2]) < d.radius + 1 then Arsenal.Choke(u, self.Army, nil, d.seconds) end
        end
    end,
}

-- What comes out of the wreck of a Womb.
FlyWomb = ClassProjectile(Plunge) {
    Bang = function(self, kind, target, p)
        if kind == 'Shield' then return end
        local what, army = Data.Passive('cha0306', 'Litter'), self.Army
        ForkThread(function()
            WaitTicks(6)
            for k, id in ipairs(Chthon.Deep(p[1], p[3]) and what.wet or what.young) do
                local a = k * 6.28 / getn(what.young)
                local x, z = p[1] + math.sin(a) * 1.4, p[3] + math.cos(a) * 1.4
                local u = Chthon.Hatch(id, army, x, z)
                if u then
                    Chthon.Fleeting(u, what.life)
                    IssueAggressiveMove({ u }, { x + math.sin(a) * 5, p[2], z + math.cos(a) * 5 })
                end
                WaitTicks(2)
            end
        end)
    end,
}

-- 3. What drops things -----------------------------------------------------------------------------
-- The engine says when (NeedToComputeBombDrop) and this works out the fall. Fields: NPShots,
-- NPGap, NPDrop (gravity), NPRow (steps between one and the next, along its way), NPSpread.

Bombs = ClassWeapon(Chthon.Lob) {
    OnFire = function(self)
        local unit = self.unit
        if unit.Dead then return end
        self.Way, self.Count = unit:GetHeading(), 0
        Chthon.Lob.OnFire(self)
    end,

    Throw = function(self, bone, target, at)
        local unit, bp = self.unit, self.Blueprint
        self.Count = self.Count + 1
        local p, goal = unit:GetPosition(bone), at
        if target and not target:BeenDestroyed() then
            goal = target:GetPosition()
            self.Goal = table.copy(goal)
        end
        goal = goal or self.Goal or p
        local g, k = bp.NPDrop or 20, (self.Count - ((bp.NPShots or 1) + 1) / 2) * (bp.NPRow or 0)
        local x, z = goal[1] + math.sin(self.Way) * k, goal[3] + math.cos(self.Way) * k
        local s = bp.NPSpread or 0
        if s > 0 then
            local a, r = Random() * 6.28, s * math.sqrt(Random())
            x, z = x + math.cos(a) * r, z + math.sin(a) * r
        end
        local t = math.sqrt(2 * math.max(1, p[2] - GetSurfaceHeight(x, z)) / g)
        if target and not target:BeenDestroyed() and target.GetVelocity then
            local a, _, c = target:GetVelocity()
            x, z = x + (a or 0) * 10 * t * 0.8, z + (c or 0) * 10 * t * 0.8
        end
        local proj = self:CreateProjectileForWeapon(bone)
        if not proj or proj:BeenDestroyed() then return end
        proj.NPOwner = unit
        if (unit.NPFury or 1) ~= 1 then proj.DamageData.DamageAmount = Chthon.Strength(self) end
        -- no faster than something that falls: if it is late, it falls short
        local vx, vz = (x - p[1]) / t, (z - p[3]) / t
        local v = math.sqrt(vx * vx + vz * vz)
        local most = (unit.Blueprint.Air.MaxAirspeed or 12) * 1.6
        if v > most then vx, vz = vx * most / v, vz * most / v end
        proj:SetBallisticAcceleration(-g)
        proj:SetVelocity(vx, 0, vz)
        return proj
    end,
}

-- A larva: it looks for something to bite where it falls.
Larva = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        local d, army, p = Data.Passive('cha0205', 'Larvae'), self.Army, table.copy(self:GetPosition())
        if kind ~= 'Shield' and kind ~= 'Water' then
            local victim = kind == 'Unit' and target
            if not victim or gone(victim) or not IsEnemy(army, victim.Army) then
                victim = Chthon.Nearest(Chthon.Struck(army, GROUND, p[1], p[3], d.reach), p[1], p[3])
            end
            if victim then
                Arsenal.Cling(army, self.NPOwner, victim, { mesh = '/mods/the_chthon/units/CHX0010/CHX0010_mesh', scale = 0.30, bites = d.bites, gap = 7, damage = d.damage, reach = d.reach, slow = d.slow / 100, prey = GROUND })
            end
        end
        Spit.OnImpact(self, kind, target)
    end,
}

-- 4. The egg that a transport drops when it dies -------------------------------------------------------

-- What was inside comes down each one in its pod, and gets out with what health it had.
function Pods(carrier, list, share)
    local p, army = table.copy(carrier:GetPosition()), carrier.Army
    for k, u in list do
        if not gone(u) then
            local a, r = k * 2.4, 1 + 0.8 * math.sqrt(k)
            local x, z = p[1] + math.cos(a) * r, p[3] + math.sin(a) * r
            u:DetachFrom(true)
            u.killedInTransport = nil
            local e = CreateAttachedEmitter(u, 0, army, FX .. 'gore_drops_emit.bp')
            Chthon.Fall(u, { p[1] + (x - p[1]) * 0.4, p[2], p[3] + (z - p[3]) * 0.4 }, x, z, 9 + math.floor((p[2] - GetSurfaceHeight(x, z)) * 0.6), function(u)
                e:Destroy()
                Chthon.Burst(army, u:GetPosition(), { 'gore', 'gore_drops', 'hatch', 'spit_dust' }, 1)
                Chthon.Cue(u, 'Hatch')
                u:SetStunned(0.6)
                if share > 0 then Damage(nil, u:GetPosition(), u, u:GetHealth() * share / 100, 'Normal') end
            end)
        end
    end
end

Bearer = ClassUnit(Carrier) {
    KillCargo = function(self, instigator, damageType, recursive)
        if self.Dead then return 0 end
        local list = {}
        for _, u in self:GetCargo() do
            if not gone(u) and not EntityCategoryContains(categories.TRANSPORTATION, u) then insert(list, u) end
        end
        if damageType == 'TransportDamage' or self:GetFractionComplete() < 1 or getn(list) == 0 then return Carrier.KillCargo(self, instigator, damageType, recursive) end
        Pods(self, list, Data.Passive(self.UnitId, 'Pods').hurt)
        return 0
    end,
}
