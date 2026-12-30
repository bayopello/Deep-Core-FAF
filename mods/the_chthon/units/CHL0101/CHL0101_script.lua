local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Creature, Strike = Chthon.Creature, Chthon.Strike

local PACK = categories.chl0101
local BONUS = Data.Passive('chl0101', 'Pack')

-- Alone it is nothing. The more of them bite, the harder each one does.
local Jaws = ClassWeapon(Strike) {
    Land = function(self, target, amount)
        local p = self.unit:GetPosition()
        local others = table.getn(Chthon.Around(self.unit.Army, PACK, p[1], p[3], BONUS.radius, 'Ally')) - 1
        Strike.Land(self, target, amount * (1 + BONUS.share / 100 * math.max(0, math.min(BONUS.most, others))))
    end,
}

CHL0101 = ClassUnit(Creature) {
    GoreScale = 0.7,
    Weapons = { Jaws = Jaws, Pounce = ClassWeapon(Chthon.Pounce) {} },
}

TypeClass = CHL0101
