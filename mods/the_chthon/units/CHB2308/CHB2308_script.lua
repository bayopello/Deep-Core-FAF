local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

local VOICES = { 'Muzzle1', 'Muzzle2', 'Muzzle3', 'Muzzle4', 'Muzzle5', 'Muzzle6' }

-- It sings, and the torpedoes go back to whoever threw them.
CHB2308 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = {
        Eels = ClassWeapon(Sea.Eels) {},
        Choir = Sea.Snapper(VOICES),
    },

    OnSnap = function(self, p)
        Arsenal.Clip(self, 'sing', 1)
    end,
}

TypeClass = CHB2308
