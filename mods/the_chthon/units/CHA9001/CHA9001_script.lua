local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Sky = import('/mods/the_chthon/lua/sky.lua')

local PREY = categories.ALLUNITS - categories.UNTARGETABLE - categories.WALL

-- A wasp of the Vespiary: it goes where the nest says.
CHA9001 = ClassUnit(Sky.Flyer) {
    GoreScale = 0.4,
    Weapons = { Sting = ClassWeapon(Chthon.Lob) {}, Dive = Sky.Dive },

    OnStopBeingBuilt = function(self, builder, layer)
        Sky.Flyer.OnStopBeingBuilt(self, builder, layer)
        self:GetWeaponByLabel('Dive'):SetEnabled(false)
    end,

    -- the nest is dead: for some seconds, each one is a missile
    Madden = function(self, wrath)
        self:GetWeaponByLabel('Dive'):SetEnabled(true)
        self:SetSpeedMult(1.5)
        for k = 1, wrath.seconds do
            local p = self:GetPosition()
            local prey = Chthon.Nearest(Chthon.Around(self.Army, PREY, p[1], p[3], 60, 'Enemy'), p[1], p[3])
            if prey and prey ~= self.NPSting then
                self.NPSting = prey
                IssueClearCommands({ self })
                IssueAttack({ self }, prey)
            end
            WaitSeconds(1)
            if self.Dead then return end
        end
        self:Kill()
    end,
}

TypeClass = CHA9001
