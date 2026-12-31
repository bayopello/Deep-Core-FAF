local Sky = import('/mods/the_chthon/lua/sky.lua')

CHA0304 = ClassUnit(Sky.Flyer) {
    Weapons = { Bomb = ClassWeapon(Sky.Bombs) {} },
}

TypeClass = CHA0304
