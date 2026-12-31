local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Marrow = import('/mods/the_chthon/lua/arsenal.lua').Marrow
local Creature = Chthon.Creature

local COLLAR = Data.Passive('chl0306', 'Collar')

-- The bones that go through: Pike, in lua/arsenal.lua.
CHL0306 = ClassUnit(Creature) {
    GoreScale = 1.6,
    Weapons = { Bones = Marrow },

    OnDamage = function(self, instigator, amount, vector, damageType)
        if Chthon.InFront(self, instigator, vector, damageType) then amount = amount * (1 - COLLAR.share / 100) end
        Creature.OnDamage(self, instigator, amount, vector, damageType)
    end,
}

TypeClass = CHL0306
