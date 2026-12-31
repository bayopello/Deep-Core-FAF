-- Its mist hides the hive from radar. Whoever comes into it from outside hardly sees.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local RadarJammerUnit = import('/lua/defaultunits.lua').RadarJammerUnit
local Base = Hive.Grown(RadarJammerUnit)

local MIST = Data.Passive('chb4203', 'Mist')
local LOST = categories.MOBILE * categories.LAND - categories.EXPERIMENTAL - categories.UNTARGETABLE

CHB4203 = ClassUnit(Base) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:SetMaintenanceConsumptionActive()
        self:Haze(true)
        self:ForkThread(self.Blind)
    end,

    Haze = function(self, on)
        if on == (self.Mist ~= nil) then return end
        if on then
            self.Mist = {}
            for name, k in { haze = 1, veil = 1.4, motes = 2 } do
                local e = CreateAttachedEmitter(self, 'Grove', self.Army, Chthon.FX .. name .. '_emit.bp'):ScaleEmitter(k)
                table.insert(self.Mist, e)
                self.Trash:Add(e)
            end
        else
            for _, e in self.Mist do e:Destroy() end
            self.Mist = nil
        end
    end,

    Blind = function(self)
        while not self.Dead do
            WaitTicks(5)
            if self.Mist then
                local p, now = self:GetPosition(), GetGameTimeSeconds()
                for _, u in Chthon.Struck(self.Army, LOST, p[1], p[3], self.Blueprint.Intel.RadarStealthFieldRadius) do
                    if not u.NPLost then
                        local sees = u:GetIntelRadius('Vision') or 0
                        u.NPLostTill = now + 1
                        if sees > MIST.sees then
                            u.NPLost = sees
                            u:SetIntelRadius('Vision', MIST.sees)
                            u:ForkThread(function(u)
                                while u.NPLostTill > GetGameTimeSeconds() do WaitTicks(5) end
                                u:SetIntelRadius('Vision', u.NPLost)
                                u.NPLost = nil
                            end)
                        end
                    else
                        u.NPLostTill = now + 1
                    end
                end
            end
        end
    end,

    OnIntelEnabled = function(self, intel)
        Base.OnIntelEnabled(self, intel)
        if self:GetFractionComplete() == 1 then self:Haze(true) end
    end,

    OnIntelDisabled = function(self, intel)
        Base.OnIntelDisabled(self, intel)
        self:Haze(false)
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:Haze(false)
        Base.OnKilled(self, instigator, type, overkill)
    end,
}

TypeClass = CHB4203
