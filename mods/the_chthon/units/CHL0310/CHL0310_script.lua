local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Creature = import('/mods/the_chthon/lua/cloud.lua').Cloudy(Chthon.Creature)

CHL0310 = ClassUnit(Creature) {
    GoreScale = 1.2,

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(Chthon.Shadow, 6)
    end,
}

TypeClass = CHL0310
