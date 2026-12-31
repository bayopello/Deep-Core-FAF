local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')

-- A shell that is a horn. What its breath does where it falls: Breath and Whirl, in lua/sea.lua.
CHS0302 = ClassUnit(Sea.Swimmer) {
    GoreScale = 3.5,
    Weapons = {
        Breath = ClassWeapon(Chthon.Lob) {
            Throw = function(self, bone, target, at, exact)
                local unit = self.unit
                Chthon.Burst(unit.Army, unit:GetPosition('Muzzle'), { 'splash', 'foam', 'spit_dust' }, 2)
                unit:ShakeCamera(20, 0.8, 0, 0.4)
                return Chthon.Lob.Throw(self, bone, target, at, exact)
            end,
        },
        Eels = ClassWeapon(Sea.Eels) {},
        Snap = Sea.Snapper(),
    },
}

TypeClass = CHS0302
