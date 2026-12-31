local Sky = import('/mods/the_chthon/lua/sky.lua')

-- What it does when it gets there: Plunge and the Fly… of each one, in lua/sky.lua.
CHA0306 = ClassUnit(Sky.Diving(Sky.Flyer)) {
    Weapons = { Dive = Sky.Dive },
}

TypeClass = CHA0306
