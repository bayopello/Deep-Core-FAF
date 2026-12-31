-- It hears: whoever shoots within its reach is seen for a moment.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local VizMarker = import('/lua/sim/vizmarker.lua').VizMarker
local RadarUnit = import('/lua/defaultunits.lua').RadarUnit
local Ear = Hive.Grown(RadarUnit)

local HEAR = Data.Passive('chb3201', 'Hear')
local LOUD = categories.MOBILE + categories.STRUCTURE * categories.DEFENSE - categories.WALL - categories.UNTARGETABLE

CHB3201 = ClassUnit(Ear) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Ear.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self.Turning = {}
        for bone, speed in { Dish = 12, EarL = -20, EarR = 24 } do
            local r = CreateRotator(self, bone, 'y', nil, 0, 8, speed)
            r:SetTargetSpeed(speed)
            r.Speed = speed
            table.insert(self.Turning, r)
            self.Trash:Add(r)
        end
        self:ForkThread(self.Listen)
    end,

    Listen = function(self)
        while not self.Dead do
            WaitSeconds(HEAR.every)
            if not self.Deaf then
                local p, n = self:GetPosition(), 0
                for _, u in Chthon.Struck(self.Army, LOUD, p[1], p[3], self.Blueprint.Intel.RadarRadius) do
                    if n >= HEAR.most then break end
                    local shot = false
                    for k = 1, u:GetWeaponCount() do
                        local w = u:GetWeapon(k)
                        if w and w:WeaponHasTarget() then shot = true break end
                    end
                    if shot then
                        n = n + 1
                        local q = u:GetPosition()
                        VizMarker({ X = q[1], Z = q[3], Radius = HEAR.sees, LifeTime = HEAR.seconds, Army = self.Army, Omni = false, Radar = false, Vision = true, WaterVision = false })
                    end
                end
            end
        end
    end,

    OnIntelEnabled = function(self, intel)
        Ear.OnIntelEnabled(self, intel)
        self.Deaf = nil
        for _, r in self.Turning or {} do r:SetTargetSpeed(r.Speed) end
    end,

    OnIntelDisabled = function(self, intel)
        Ear.OnIntelDisabled(self, intel)
        self.Deaf = true
        for _, r in self.Turning or {} do r:SetTargetSpeed(0) end
    end,
}

TypeClass = CHB3201
