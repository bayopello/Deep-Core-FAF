-- The Siegemaw: a mortar on legs. Its great shells only come out when it has dug its claws
-- in, and then it is harder and does not move.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Creature = import('/mods/the_chthon/lua/hive.lua').Hatched(Chthon.Creature)

local PLANT = Data.Ability('chl0403', 'Plant')
local HARD = 1 - Data.Passive('chl0403', 'Bulwark').share / 100
local MOVE, ATTACK, FORM_ATTACK, GUARD = 2, 10, 11, 15
local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

local Mortar = ClassWeapon(Chthon.Lob) {
    OnFire = function(self)
        local unit = self.unit
        if unit.Dead or unit.NPBusy then return end
        if unit.Planted then
            unit.LastShot = GetGameTimeSeconds()
            unit:ForkThread(unit.Shoot, self, self:GetCurrentTarget(), self:GetCurrentTargetPos())
        elseif unit.NPAuto.Plant and unit:MayPlant() then
            unit:ForkThread(unit.Dig)
        end
    end,
}

-- With its claws in the ground the head goes on spitting, without the clip that would get it up.
local Spit = ClassWeapon(Chthon.Lob) {
    OnFire = function(self)
        local unit = self.unit
        if not unit.Planted then return Chthon.Lob.OnFire(self) end
        if unit.Dead or unit.NPBusy then return end
        self:Throw('Mouth', self:GetCurrentTarget(), self:GetCurrentTargetPos())
        if self.Blueprint.Audio.Fire then self:PlaySound(self.Blueprint.Audio.Fire) end
    end,
}

CHL0403 = ClassUnit(Creature) {
    GoreScale = 4,
    Weapons = { Mortar = Mortar, Spit = Spit },

    Abilities = {
        Plant = {
            Use = function(self, a)
                if self.NPBusy then return false end
                if self.Planted then self:ForkThread(self.Lift) else
                    IssueClearCommands({ self })
                    self.Told = true
                    self:ForkThread(self.Dig)
                end
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self.LastShot = 0
        self:ForkThread(self.Watch)
        self:ForkThread(self.Walk)
    end,

    -- Not while it is told to go somewhere else.
    MayPlant = function(self)
        local q = self:GetCommandQueue()[1]
        return not q or q.commandType ~= MOVE and q.commandType ~= GUARD or self.NPWild
    end,

    Dig = function(self)
        self.NPBusy = true
        self:SetImmobile(true)
        self:PlayUnitSound('Plant')
        self:Act('plant', 70 / 30 / PLANT.seconds)
        WaitSeconds(PLANT.seconds * 0.45)
        if self.Dead then return end
        self:ShakeCamera(40, 1.6, 0, 0.6)
        Chthon.Burst(self.Army, self:GetPosition(), { 'quake', 'rock', 'spit_dust' }, 5)
        WaitSeconds(PLANT.seconds * 0.55)
        if self.Dead then return end
        self.Planted, self.NPBusy, self.LastShot = true, false, GetGameTimeSeconds()
        self:Act('planted', 1, nil, true)
        self:Tell()
    end,

    Lift = function(self)
        self.NPBusy, self.Planted, self.Told = true, nil, nil
        if self.Loading then KillThread(self.Loading) self.Loading = nil end
        self:PlayUnitSound('Plant')
        self:Act('lift', 1)
        WaitSeconds(1.7)
        if self.Dead then return end
        self:Calm()
        self:SetImmobile(false)
        self.NPBusy = false
        self:Tell()
    end,

    Shoot = function(self, gun, target, at)
        local bp = gun.Blueprint
        for k = 1, bp.NPShots do
            if self.Dead or not self.Planted then return end
            self:Act('fire', 1.2)
            gun:Throw('Muzzle', target, at)
            gun:PlaySound(bp.Audio.Fire)
            self:ShakeCamera(34, 1.1, 0, 0.35)
            Chthon.Burst(self.Army, self:GetPosition(), { 'spit_dust', 'quake' }, 2.5)
            WaitSeconds(bp.NPGap)
        end
        WaitSeconds(0.4)
        if not self.Dead and self.Planted then self:Act('planted', 1, nil, true) end
    end,

    -- When to get up: it is told to go, or there is nothing left to shoot at from here.
    Watch = function(self)
        while not self.Dead do
            WaitTicks(5)
            if self.Planted and not self.NPBusy then
                local q, now = self:GetCommandQueue()[1], GetGameTimeSeconds()
                local kind = q and q.commandType
                local go = kind == MOVE or kind == GUARD
                if not go and kind and now > self.LastShot + 7 then
                    go = true
                    if (kind == ATTACK or kind == FORM_ATTACK) and q.x then
                        local p = self:GetPosition()
                        local d = VDist2(p[1], p[3], q.x, q.z)
                        local gun = self:GetWeaponByLabel('Mortar').Blueprint
                        go = d > gun.MaxRadius or d < gun.MinRadius
                    end
                elseif not kind and not self.Told and self.NPAuto.Plant and now > self.LastShot + PLANT.patience then
                    go = true
                end
                if go then self:Lift() end
            end
        end
    end,

    OnDamage = function(self, instigator, amount, vector, damageType)
        if self.Planted then amount = amount * HARD end
        Creature.OnDamage(self, instigator, amount, vector, damageType)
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
            for _, bone in { 'Mortar', 'Body', 'Head', 'Mortar' } do
                WaitSeconds(0.5)
                CreateEmitterAtBone(self, bone, self.Army, Chthon.FX .. 'kiln_emit.bp'):ScaleEmitter(4)
                CreateEmitterAtBone(self, bone, self.Army, Chthon.FX .. 'gore_emit.bp'):ScaleEmitter(4)
                CreateEmitterAtBone(self, bone, self.Army, Chthon.FX .. 'slag_drops_emit.bp'):ScaleEmitter(3)
            end
        end)
    end,
}

TypeClass = CHL0403
