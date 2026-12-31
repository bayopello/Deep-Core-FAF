local Sky = import('/mods/the_chthon/lua/sky.lua')

CHA0103 = ClassUnit(Sky.Flyer) {
    Weapons = { Smear = ClassWeapon(Sky.Bombs) {} },
}

TypeClass = CHA0103
