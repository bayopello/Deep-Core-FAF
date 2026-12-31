local Data = import('/mods/the_chthon/lua/chdata.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')

local SHOAL = Data.Passive('chs0104', 'Shoal')

-- The more of them there are together, the faster they shoot.
CHS0104 = ClassUnit(Sea.Diver) {
    GoreScale = 0.6,
    Weapons = { Eels = ClassWeapon(Sea.Eels) {} },

    OnStopBeingBuilt = function(self, builder, layer)
        Sea.Diver.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(self.Gather)
    end,

    Gather = function(self)
        local w, had = self:GetWeaponByLabel('Eels'), 0
        WaitSeconds(Random())
        while not self.Dead do
            local n = math.min(SHOAL.most, Sea.Shoal(self, SHOAL.radius))
            if n ~= had then
                had = n
                w:ChangeRateOfFire(w.Blueprint.RateOfFire * (1 + n * SHOAL.share / 100))
            end
            WaitSeconds(2)
        end
    end,
}

TypeClass = CHS0104
