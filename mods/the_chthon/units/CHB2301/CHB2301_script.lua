local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

-- What its nails do when they hit: Nail, in lua/arsenal.lua.
CHB2301 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = {
        Nails = ClassWeapon(Chthon.Lob) {
            Throw = function(self, bone, target, at, exact)
                local proj = Chthon.Lob.Throw(self, bone, target, at, exact)
                if proj then self.unit:Kick() end
                return proj
            end,
        },
    },

    -- the nail leaves, the head goes back, and another one takes its place
    Kick = function(self)
        if not self.Recoil then
            self.Recoil = CreateSlider(self, 'Pitch', 0, 0, 0, 40)
            self.Next = CreateSlider(self, 'Nail', 0, 0, 0, 40)
            self.Trash:Add(self.Recoil)
            self.Trash:Add(self.Next)
        end
        self.Recoil:SetSpeed(40)
        self.Recoil:SetGoal(0, 0, -0.45)
        self:HideBone('Nail', true)
        self:ForkThread(function(self)
            WaitTicks(2)
            self.Recoil:SetSpeed(1.4)
            self.Recoil:SetGoal(0, 0, 0)
            self.Next:SetSpeed(60)
            self.Next:SetGoal(0, 0, -1.6)
            WaitTicks(5)
            self:ShowBone('Nail', true)
            self.Next:SetSpeed(2.6)
            self.Next:SetGoal(0, 0, 0)
        end)
    end,
}

TypeClass = CHB2301
