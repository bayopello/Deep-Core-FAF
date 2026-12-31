local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Flyer = import('/mods/the_chthon/lua/sky.lua').Flyer

-- Six mouths that look everywhere: each spine leaves from the one that is turned to its prey.
local Spines = ClassWeapon(Chthon.Lob) {
    Throw = function(self, bone, target, at, exact)
        local unit, q = self.unit, target and not target:BeenDestroyed() and target:GetPosition() or at
        local best, dmin
        for k = 1, 6 do
            local d = VDist3(unit:GetPosition('Muzzle' .. k), q)
            if k ~= unit.Last and (not dmin or d < dmin) then best, dmin = k, d end
        end
        unit.Last = best
        return Chthon.Lob.Throw(self, 'Muzzle' .. best, target, at, exact)
    end,
}

CHA0303 = ClassUnit(Flyer) {
    Weapons = { Spines = Spines, Drip = ClassWeapon(Spines) {} },

    OnStopBeingBuilt = function(self, builder, layer)
        Flyer.OnStopBeingBuilt(self, builder, layer)
        self.Spin = CreateRotator(self, 'Spines', 'y', nil, 14, 10, 14)
        self.Trash:Add(self.Spin)
    end,
}

TypeClass = CHA0303
