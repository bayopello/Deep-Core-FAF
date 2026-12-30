local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Creature, Strike = Chthon.Creature, Chthon.Strike

local AMBUSH = Data.Ability('chl0303', 'Ambush')
local PREY = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

local Scythes = ClassWeapon(Strike) {
    Land = function(self, target, amount)
        local unit = self.unit
        if unit.Fresh then
            unit.Fresh = nil
            amount = amount * AMBUSH.first
            Chthon.Shove(target, unit:GetPosition()[1], unit:GetPosition()[3], 3)
        end
        Strike.Land(self, target, amount)
    end,
}

CHL0303 = ClassUnit(Creature) {
    GoreScale = 1.3,
    Weapons = { Scythes = Scythes, Pounce = ClassWeapon(Chthon.Pounce) {} },

    Abilities = {
        Ambush = {
            Use = function(self, a)
                if self.Hidden then
                    local p = self:GetPosition()
                    self:Emerge((Chthon.Nearest(Chthon.Around(self.Army, PREY, p[1], p[3], a.leap, 'Enemy'), p[1], p[3])))
                else
                    IssueClearCommands({ self })
                    self:Fold()
                end
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(self.Lurk)
    end,

    -- On automatic it folds up under its cloak when there is nothing to do, and
    -- jumps out at whatever comes close. On manual it only comes out if it is
    -- told to, or sent somewhere.
    Lurk = function(self)
        local still = 0
        while not self.Dead do
            WaitTicks(self.Hidden and 2 or 5)
            local auto, p = self.NPAuto.Ambush, self:GetPosition()
            local prey = auto and Chthon.Nearest(Chthon.Around(self.Army, PREY, p[1], p[3], self.Hidden and AMBUSH.startle or AMBUSH.startle + 6, 'Enemy'), p[1], p[3])
            if self.Hidden then
                still = 0
                self:SetDoNotTarget(not Chthon.Found(self))
                if not prey and auto and self:GetHealth() < self.Folded.health - 1 then
                    prey = Chthon.Nearest(Chthon.Around(self.Army, PREY, p[1], p[3], AMBUSH.leap * 2, 'Enemy'), p[1], p[3])
                end
                if prey then
                    self:Emerge(prey)
                elseif self:IsMoving() and GetGameTimeSeconds() > self.Folded.at + 1 then
                    self:Emerge()
                end
            elseif not auto or prey or self:IsMoving() then
                still = 0
            else
                still = still + 0.5
                if still >= AMBUSH.patience then self:Fold() end
            end
        end
    end,

    Fold = function(self)
        self.Hidden, self.NPBusy, self.Folded = true, true, { at = GetGameTimeSeconds(), health = self:GetHealth() }
        self:PlayUnitSound('Hide')
        self:Act('hide', 1)
        self:SetDoNotTarget(true)
        self:InitIntel(self.Army, 'Cloak')
        self:InitIntel(self.Army, 'RadarStealth')
        self:EnableIntel('Cloak')
        self:EnableIntel('RadarStealth')
    end,

    Emerge = function(self, prey)
        self.Hidden, self.NPBusy = nil, false
        self:SetDoNotTarget(false)
        self:DisableIntel('Cloak')
        self:DisableIntel('RadarStealth')
        self:Calm()
        if prey then
            self.Fresh = true
            self.NPOwnWay = GetGameTimeSeconds() + 4
            self:PlayUnitSound('Emerge')
            Chthon.Burst(self.Army, self:GetPosition(), { 'hatch' }, 1.2)
            self:SetSpeedMult(1 + AMBUSH.speed / 100)
            IssueClearCommands({ self })
            IssueAttack({ self }, prey)
            self:ForkThread(function(self)
                WaitSeconds(2.5)
                self:SetSpeedMult(1)
                WaitSeconds(3)
                self.Fresh = nil
            end)
        end
    end,

    OnKilled = function(self, instigator, type, overkill)
        if self.Hidden then self:Emerge() end
        Creature.OnKilled(self, instigator, type, overkill)
    end,
}

TypeClass = CHL0303
