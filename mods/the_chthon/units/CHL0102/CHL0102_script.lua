local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Entity = import('/lua/sim/entity.lua').Entity
local VizMarker = import('/lua/sim/vizmarker.lua').VizMarker
local Creature = Chthon.Creature

local EYES = Data.Passive('chl0102', 'Eyes')
local MESH = '/mods/the_chthon/units/chb9102/chb9102_mesh'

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
                self:Leave(last[1], last[3])
                last = { p[1], p[2], p[3] }
            end
        end
    end,

    Leave = function(self, x, z)
        VizMarker({ X = x, Z = z, Radius = EYES.radius, LifeTime = EYES.seconds, Army = self.Army, Omni = false, Radar = false, Vision = true, WaterVision = false })
        local eye = Entity()
        eye.Army = self.Army
        eye:SetMesh(MESH, false)
        eye:SetDrawScale(0.05)
        Warp(eye, Vector(x, GetSurfaceHeight(x, z), z))
        ForkThread(function()
            for k = 1, 5 do
                eye:SetDrawScale(0.05 + 0.19 * k / 5)
                WaitTicks(1)
            end
            WaitSeconds(EYES.seconds - 1)
            for k = 4, 0, -1 do
                eye:SetDrawScale(0.05 + 0.19 * k / 5)
                WaitTicks(1)
            end
            eye:Destroy()
        end)
    end,
}

TypeClass = CHL0102
