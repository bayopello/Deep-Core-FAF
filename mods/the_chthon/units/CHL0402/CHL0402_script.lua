-- The Broodmother: a nursery on legs. From behind the others she throws sacs that hatch
-- where they fall, gives birth while there is somebody to fight, heals the hive around
-- her and eats the wrecks in front of her.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Creature = Hive.Hatched(Chthon.Creature)

local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL
local LAMPS = Data.Passive('chl0402', 'Lamps')
local MILL = Data.Passive('chl0402', 'Mill')
local NURSERY = Data.Passive('chl0402', 'Nursery')
local SACS = Data.Passive('chl0402', 'Sacs')
local PATIENTS = categories.MOBILE + categories.STRUCTURE - categories.WALL - categories.UNTARGETABLE

local Sacs = ClassWeapon(Chthon.Lob) {
    Throw = function(self, bone, target, at, exact)
        local proj = Chthon.Lob.Throw(self, bone, target, at, exact)
        local unit, army = self.unit, self.unit.Army
        if proj then
            proj.NPLanded = function(p)
                if unit.Dead or not Chthon.Open(p[1], p[3]) then return end
                for k = 1, SACS.young do
                    local a = Random() * 6.28
                    Chthon.Fleeting(Chthon.Hatch('chl0101', army, p[1] + math.cos(a) * 1.2, p[3] + math.sin(a) * 1.2, unit), SACS.life)
                end
            end
        end
        return proj
    end,
}

CHL0402 = ClassUnit(Creature) {
    GoreScale = 4,
    Weapons = {
        Sacs = Sacs,
        Bile = ClassWeapon(Chthon.Lob) {},
        Mill = ClassWeapon(Chthon.Strike) {},
    },

    Abilities = {
        GreatLitter = {
            Use = function(self, a)
                if self.NPBusy then return false end
                self:ForkThread(self.Bear, a.first, a.second)
            end,
            Auto = function(self, a)
                local p = self:GetPosition()
                if table.getn(Chthon.Around(self.Army, GROUND, p[1], p[3], a.near, 'Enemy')) >= a.crowd then return p[1], p[3] end
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self.Young, self.Turn = {}, 0
        self:ForkThread(self.Nurse)
        self:ForkThread(self.Mend)
        self:ForkThread(self.Grind)
        self:ForkThread(self.Walk)
    end,

    -- `n` of a creature and `m` of another, one after another
    Bear = function(self, first, second)
        self:Act('birth', 1, 1.6)
        WaitSeconds(0.6)
        for _, what in { first, second } do
            for k = 1, what[2] do
                if self.Dead then return end
                local p, h = self:GetPosition('Womb'), self:GetHeading() + 3.14 + (Random() - 0.5) * 1.6
                local child = Chthon.Hatch(what[1], self.Army, p[1] + math.sin(h) * 2, p[3] + math.cos(h) * 2, self)
                if child then
                    table.insert(self.Young, child)
                    self:PlayUnitSound('Birth')
                    if not self.NPWild then IssueGuard({ child }, self) end
                end
                WaitTicks(3)
            end
        end
    end,

    -- with enemies close by, a litter every so often
    Nurse = function(self)
        while not self.Dead do
            WaitSeconds(NURSERY.every)
            for k = table.getn(self.Young), 1, -1 do
                if Chthon.Gone(self.Young[k]) then table.remove(self.Young, k) end
            end
            local p = self:GetPosition()
            if table.getn(self.Young) < NURSERY.most and Chthon.Around(self.Army, GROUND, p[1], p[3], NURSERY.near, 'Enemy')[1] then
                self.Turn = self.Turn + 1
                if math.mod(self.Turn, 3) == 0 then self:Bear({ 'chl0201', 1 }, { 'chl0202', 1 }) else self:Bear({ 'chl0101', 3 }, { 'chl0103', 1 }) end
            end
        end
    end,

    Mend = function(self)
        while not self.Dead do
            WaitSeconds(1)
            local p, now = self:GetPosition(), GetGameTimeSeconds()
            for _, u in Chthon.Around(self.Army, PATIENTS, p[1], p[3], LAMPS.radius, 'Ally') do
                if not Chthon.Gone(u) and u ~= self and (u.NPMended or 0) < now - 0.9 and u:GetFractionComplete() == 1 then
                    local full = u:GetMaxHealth()
                    if u:GetHealth() < full * 0.998 then
                        u.NPMended = now
                        u:AdjustHealth(self, math.min(LAMPS.most, full * LAMPS.share / 100 + LAMPS.plus))
                        if Random(1, 3) == 1 then CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'mend_emit.bp') end
                    end
                end
            end
        end
    end,

    -- the mill: wrecks within reach go in, and she heals
    Grind = function(self)
        while not self.Dead do
            WaitSeconds(1)
            local p = self:GetPosition()
            local meal = self:GetHealth() < self:GetMaxHealth() and Chthon.Wreck(p[1], p[3], MILL.reach)
            if meal then
                local bite = math.min(MILL.bite, meal.MaxMassReclaim * meal.ReclaimLeft)
                Chthon.Burst(self.Army, meal:GetPosition(), { 'slag_drops', 'rock' }, 1)
                self:PlayUnitSound('Devour')
                meal:OnDamage(self, meal:GetMaxHealth() * bite / meal.MaxMassReclaim + 0.1, nil, 'Normal')
                self:AdjustHealth(self, bite * MILL.heals)
            end
        end
    end,

    Walk = function(self)
        while not self.Dead do
            WaitSeconds(0.6)
            if self:IsMoving() then
                self:PlayUnitSound('Step')
                self:ShakeCamera(20, 0.3, 0, 0.3)
            end
        end
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:ShakeCamera(60, 4, 0, 2.5)
        Creature.OnKilled(self, instigator, type, overkill)
        self:ForkThread(function(self)
            for _, bone in { 'Womb', 'Vent', 'Abdomen', 'Head' } do
                WaitSeconds(0.5)
                CreateEmitterAtBone(self, bone, self.Army, Chthon.FX .. 'gore_emit.bp'):ScaleEmitter(4)
                CreateEmitterAtBone(self, bone, self.Army, Chthon.FX .. 'gore_drops_emit.bp'):ScaleEmitter(4)
                CreateEmitterAtBone(self, bone, self.Army, Chthon.FX .. 'spores_emit.bp'):ScaleEmitter(1.5)
            end
        end)
    end,
}

TypeClass = CHL0402
