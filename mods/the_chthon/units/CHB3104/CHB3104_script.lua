-- The eye that does not close. Besides feeling everything around it, it can look at any place.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local VizMarker = import('/lua/sim/vizmarker.lua').VizMarker
local Entity = import('/lua/sim/entity.lua').Entity
local RadarUnit = import('/lua/defaultunits.lua').RadarUnit
local Eye = Chthon.Skilled(Hive.Grown(RadarUnit))

CHB3104 = ClassUnit(Eye) {
    Abilities = {
        Gaze = {
            Use = function(self, a, x, z)
                if self.Blind or self.Brain:GetEconomyStored('ENERGY') < a.energy then return false end
                self.Brain:TakeResource('ENERGY', a.energy)
                self:PlayUnitSound('Open')
                Chthon.Burst(self.Army, self:GetPosition('Eye'), { 'mend_ring', 'spark' }, 1.4)
                VizMarker({ X = x, Z = z, Radius = a.radius, LifeTime = a.seconds, Army = self.Army, Omni = false, Radar = false, Vision = true, WaterVision = true })
                -- everybody there can see that somebody is looking
                local eye = Entity()
                eye.Army = self.Army
                eye:SetMesh('/mods/the_chthon/units/chb9102/chb9102_mesh', false)
                eye:SetDrawScale(0.9)
                Warp(eye, Vector(x, GetSurfaceHeight(x, z), z))
                ForkThread(function() WaitSeconds(a.seconds) eye:Destroy() end)
            end,
        },
    },

    OnIntelEnabled = function(self, intel)
        Eye.OnIntelEnabled(self, intel)
        self.Blind = nil
        if self.Living then self.Living:SetRate(1) end
    end,

    OnIntelDisabled = function(self, intel)
        Eye.OnIntelDisabled(self, intel)
        self.Blind = true
        if self.Living then self.Living:SetRate(0) end
    end,
}

TypeClass = CHB3104
