local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Flyer = import('/mods/the_chthon/lua/sky.lua').Flyer

-- Its eye goes on seeing where it falls.
CHA0302 = ClassUnit(Flyer) {
    OnImpact = function(self, with)
        if not self.GroundImpacted then
            local eye, p = Data.Passive(self.UnitId, 'Eye'), self:GetPosition()
            Chthon.Eye(self.Army, p[1], p[3], eye.radius, eye.seconds)
        end
        Flyer.OnImpact(self, with)
    end,
}

TypeClass = CHA0302
