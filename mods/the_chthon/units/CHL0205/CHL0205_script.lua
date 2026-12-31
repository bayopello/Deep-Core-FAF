local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Creature = Chthon.Creature

local HEAT = Data.Passive('chl0205', 'Heat')

-- Every shot leaves the furnace hotter, and the next one comes sooner.
local Furnace = ClassWeapon(Chthon.Lob) {
    OnFire = function(self)
        Chthon.Lob.OnFire(self)
        local unit, now = self.unit, GetGameTimeSeconds()
        unit.LastShot = now
        if unit.Heat < HEAT.most then unit:Warm(unit.Heat + 1) end
    end,
}

CHL0205 = ClassUnit(Creature) {
    GoreScale = 1.2,
    Weapons = { Furnace = Furnace },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self.Heat, self.LastShot = 0, 0
        self:ForkThread(self.Cool)
    end,

    Warm = function(self, heat)
        self.Heat = heat
        local w = self:GetWeaponByLabel('Furnace')
        w:ChangeRateOfFire(w.Blueprint.RateOfFire * (1 + HEAT.share / 100 * heat))
        if (heat >= HEAT.most) == (self.Smoke ~= nil) then return end
        if self.Smoke then
            self.Smoke:Destroy()
            self.Smoke = nil
        else
            self.Smoke = CreateAttachedEmitter(self, 'Pitch', self.Army, Chthon.FX .. 'heat_emit.bp')
            self.Trash:Add(self.Smoke)
        end
    end,

    Cool = function(self)
        while not self.Dead do
            WaitTicks(5)
            if self.Heat > 0 and GetGameTimeSeconds() > self.LastShot + HEAT.cool then self:Warm(self.Heat - 1) end
        end
    end,
}

TypeClass = CHL0205
