-- The Regent: the queen, and the commander of whoever plays the Chthon. She can shut herself
-- in a chrysalis and come out as one of three (lua/queen.lua).
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Mycelium = import('/mods/the_chthon/lua/mycelium.lua')
local Queen = import('/mods/the_chthon/lua/queen.lua').Queen

CHL0001 = ClassUnit(Queen) {
    OnStopBeingBuilt = function(self, builder, layer)
        Queen.OnStopBeingBuilt(self, builder, layer)
        self.NPReady.SporeRain = GetGameTimeSeconds() + 60
        self:ForkThread(self.GiveInitialResources)
    end,

    -- She does not arrive through a gate: she comes out of the ground.
    PlayCommanderWarpInEffect = function(self, bones)
        self:HideBone(0, true)
        self:SetUnSelectable(true)
        self:SetBusy(true)
        self:ForkThread(self.WarpInEffectThread, bones)
    end,

    WarpInEffectThread = function(self, bones)
        local p = self:GetPosition()
        Mycelium.Spread(self.Army, p[1], p[3], 7, { seconds = 60 })
        for k = 1, 4 do
            Chthon.Burst(self.Army, p, { 'hatch', 'gore' }, 0.8 + k * 0.4)
            WaitSeconds(0.45)
        end
        self:PlayUnitSound('CommanderArrival')
        Chthon.Burst(self.Army, p, { 'hatch', 'gore', 'gore_drops' }, 2.6)
        Chthon.Size(self, 0.2)
        self:ShowBone(0, true)
        self:Act('call', 1, 1.6)
        for k = 1, 12 do
            Chthon.Size(self, 0.2 + k * 0.8 / 12)
            WaitTicks(1)
        end
        self:SetUnSelectable(false)
        self:SetBusy(false)
        self:SetBlockCommandQueue(false)
    end,
}

TypeClass = CHL0001
