local Sky = import('/mods/the_chthon/lua/sky.lua')

CHA0205 = ClassUnit(Sky.Flyer) {
    Weapons = { Larvae = ClassWeapon(Sky.Bombs) {} },
}

TypeClass = CHA0205
