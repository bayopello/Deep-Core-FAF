local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

-- One thorn at a time, and heavy: it grows with the plant, and from the second stage on
-- it throws light units back.
local Thorns = ClassWeapon(Chthon.Lob) {
    Throw = function(self, bone, target, at, exact)
        local unit = self.unit
        local proj = Chthon.Lob.Throw(self, bone, target, at, exact)
        if not proj then return end
        local n = unit.Stage or 1
        proj:SetDrawScale(0.28 + 0.12 * n)
        if n > 1 then proj.NPPower, proj.NPFrom = 0.4 * n - 0.3, table.copy(unit:GetPosition()) end
        unit:Kick()
        return proj
    end,
}

CHB2101 = ClassUnit(Hive.Hungry(Hive.Grown(StructureUnit))) {
    Weapons = { Thorns = Thorns },

    -- the head goes back with every shot
    Kick = function(self)
        if not self.Recoil then
            self.Recoil = CreateSlider(self, 'Pitch', 0, 0, 0, 40)
            self.Trash:Add(self.Recoil)
        end
        self.Recoil:SetSpeed(40)
        self.Recoil:SetGoal(0, 0, -0.55)
        self:ForkThread(function(self)
            WaitTicks(2)
            self.Recoil:SetSpeed(1.6)
            self.Recoil:SetGoal(0, 0, 0)
        end)
    end,
}

TypeClass = CHB2101
