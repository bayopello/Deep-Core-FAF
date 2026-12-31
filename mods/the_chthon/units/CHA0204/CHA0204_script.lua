local Sky = import('/mods/the_chthon/lua/sky.lua')

CHA0204 = ClassUnit(Sky.Flyer) {
    Weapons = { Eels = ClassWeapon(Sky.Bombs) {} },
}

TypeClass = CHA0204
