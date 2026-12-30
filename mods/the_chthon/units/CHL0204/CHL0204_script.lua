local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Creature = Chthon.Creature

-- Its flies go to where the plane is, and stay there: what crosses the cloud gets hurt.
CHL0204 = ClassUnit(Creature) {
    GoreScale = 1.2,
    Weapons = { Gnats = ClassWeapon(Chthon.Lob) {} },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self.Trash:Add(CreateAttachedEmitter(self, 'Swarm', self.Army, Chthon.FX .. 'gnats_home_emit.bp'))
    end,
}

TypeClass = CHL0204
