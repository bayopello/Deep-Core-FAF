local Data = import('/mods/the_chthon/lua/chdata.lua')
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local VizMarker = import('/lua/sim/vizmarker.lua').VizMarker
local SonarUnit = import('/lua/defaultunits.lua').SonarUnit
local Ear = Hive.Grown(SonarUnit)

local HEAR = Data.Passive('chb3102', 'Hear')
local LOUD = (categories.NAVAL + categories.STRUCTURE * categories.DEFENSE) - categories.WALL - categories.UNTARGETABLE

-- Whoever fights in the water within its reach is seen for a moment.
CHB3102 = ClassUnit(Ear) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Ear.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:ForkThread(self.Listen)
    end,

    Listen = function(self)
        while not self.Dead do
            WaitSeconds(HEAR.every)
            if not self.Deaf then
                local p, n = self:GetPosition(), 0
                for _, u in Chthon.Struck(self.Army, LOUD, p[1], p[3], HEAR.far) do
                    if n >= HEAR.most then break end
                    if Chthon.Fights(u) then
                        n = n + 1
                        local q = u:GetPosition()
                        VizMarker({ X = q[1], Z = q[3], Radius = HEAR.sees, LifeTime = HEAR.seconds, Army = self.Army, Omni = false, Radar = false, Vision = true, WaterVision = true })
                    end
                end
            end
        end
    end,

    OnIntelEnabled = function(self, intel)
        Ear.OnIntelEnabled(self, intel)
        self.Deaf = nil
        if self.Living then self.Living:SetRate(1) end
    end,

    OnIntelDisabled = function(self, intel)
        Ear.OnIntelDisabled(self, intel)
        self.Deaf = true
        if self.Living then self.Living:SetRate(0) end
    end,
}

TypeClass = CHB3102
