local Chthon = import('/mods/the_chthon/lua/chthon.lua')

CHL0103 = ClassUnit(Chthon.Creature) {
    GoreScale = 0.8,
    Weapons = { Slag = ClassWeapon(Chthon.Lob) {} },
}

TypeClass = CHL0103
