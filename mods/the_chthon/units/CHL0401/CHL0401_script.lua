local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Creature = import('/mods/the_chthon/lua/hive.lua').Hatched(Chthon.Creature)

local CALL = Data.Ability('chl0401', 'Roar')
local MORE = 1 + CALL.share / 100
local PLATES = Data.Passive('chl0401', 'Shell')
local NEAR = categories.MOBILE - categories.AIR - categories.EXPERIMENTAL

CHL0401 = ClassUnit(Creature) {
    GoreScale = 4,
    Weapons = {
        Drills = ClassWeapon(Chthon.Strike) {},
        Furnace = ClassWeapon(Chthon.Lob) {},
        Meteor = ClassWeapon(Chthon.Lob) {},
    },

    Abilities = {
        Roar = {
            Use = function(self)
                if self.NPBusy then return false end
                self:ForkThread(self.Roar)
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        for _, side in { 'L', 'R' } do
            local spin = CreateRotator(self, 'Drill_' .. side, 'z', nil, 0, 60, 0)
            spin:SetTargetSpeed(side == 'L' and 260 or -260)
            self.Trash:Add(spin)
        end
        self.Roars = 3          -- at 75, 50 and 25 % of its health
        self:ForkThread(self.Watch)
        self:ForkThread(self.Walk)
    end,

    Watch = function(self)
        while not self.Dead do
            WaitSeconds(1)
            if self.Roars > 0 and self:GetHealth() < self:GetMaxHealth() * self.Roars * 0.25 then
                self.Roars = self.Roars - 1
                if self.NPAuto.Roar and not self.NPBusy then self:Roar() end
            end
        end
    end,

    -- The hive answers: faster and stronger for a while. Whatever is close to it
    -- can't move.
    Roar = function(self)
        self.NPBusy = true
        self:PlayUnitSound('Roar')
        self:Act('roar', 1, 1.5)
        self:ShakeCamera(50, 3, 0, 1.6)
        WaitSeconds(0.4)
        local p = self:GetPosition()
        Chthon.Burst(self.Army, p, { 'slag_ring', 'acid_ring', 'slag_flash' }, 4)
        for k = 1, 4 do
            CreateEmitterAtBone(self, 'Seg' .. k, self.Army, Chthon.FX .. 'kiln_emit.bp'):ScaleEmitter(2)
        end
        for _, u in Chthon.Struck(self.Army, NEAR, p[1], p[3], CALL.stagger) do
            if not Chthon.Gone(u) then
                if EntityCategoryContains(categories.COMMAND, u) then u:SetStunned(0.4) else u:SetStunned(1.6) end
            end
        end
        for _, u in Chthon.Around(self.Army, Chthon.BROOD, p[1], p[3], CALL.radius, 'Ally') do
            if not Chthon.Gone(u) and u ~= self and not u.Feasting and not u.Called then
                u.Called = true
                u.NPFury = (u.NPFury or 1) * MORE
                u:SetSpeedMult(MORE)
                CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'slag_drops_emit.bp'):ScaleEmitter(0.6)
                u:ForkThread(function(u)
                    WaitSeconds(CALL.seconds)
                    u.Called = nil
                    u.NPFury = u.NPFury / MORE
                    u:SetSpeedMult(1)
                end)
            end
        end
        WaitSeconds(1.1)
        self.NPBusy = false
    end,

    -- the shell is thickest in front
    OnDamage = function(self, instigator, amount, vector, damageType)
        if vector and instigator and instigator ~= self and vector[1] and damageType ~= 'Reclaimed' then
            local h = self:GetHeading()
            local l = math.sqrt(vector[1] * vector[1] + vector[3] * vector[3])
            if l > 0.01 and (vector[1] * math.sin(h) + vector[3] * math.cos(h)) / l < -0.5 then amount = amount * (1 - PLATES.share / 100) end
        end
        Creature.OnDamage(self, instigator, amount, vector, damageType)
    end,

    -- the ground feels every step
    Walk = function(self)
        while not self.Dead do
            WaitSeconds(0.55)
            if self:IsMoving() then
                self:PlayUnitSound('Step')
                self:ShakeCamera(22, 0.35, 0, 0.3)
            end
        end
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:ShakeCamera(70, 5, 0, 3)
        Creature.OnKilled(self, instigator, type, overkill)
        self:ForkThread(function(self)
            for k = 5, 1, -1 do
                WaitSeconds(0.45)
                CreateEmitterAtBone(self, 'Seg' .. k, self.Army, Chthon.FX .. 'kiln_emit.bp'):ScaleEmitter(3)
                CreateEmitterAtBone(self, 'Seg' .. k, self.Army, Chthon.FX .. 'gore_emit.bp'):ScaleEmitter(3)
                CreateEmitterAtBone(self, 'Seg' .. k, self.Army, Chthon.FX .. 'slag_drops_emit.bp'):ScaleEmitter(2.5)
            end
        end)
    end,
}

TypeClass = CHL0401
