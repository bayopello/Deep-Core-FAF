local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Creature = Chthon.Creature

local EYES = Data.Passive('chl0102', 'Eyes')

-- Where it passes it leaves small eyes that go on seeing for a moment.
CHL0102 = ClassUnit(Creature) {
    GoreScale = 0.5,

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(self.Watch)
    end,

    Watch = function(self)
        local last = table.copy(self:GetPosition())
        while not self.Dead do
            WaitTicks(3)
            local p = self:GetPosition()
            if VDist2(p[1], p[3], last[1], last[3]) >= EYES.step then
                Chthon.Eye(self.Army, last[1], last[3], EYES.radius, EYES.seconds)
                last = { p[1], p[2], p[3] }
            end
        end
    end,
}

TypeClass = CHL0102
