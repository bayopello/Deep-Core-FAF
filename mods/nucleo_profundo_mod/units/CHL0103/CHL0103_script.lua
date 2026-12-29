local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')

CHL0103 = ClassUnit(Chthon.Creature) {
    GoreScale = 0.8,
    Weapons = { Slag = ClassWeapon(Chthon.Lob) {} },
}

TypeClass = CHL0103
