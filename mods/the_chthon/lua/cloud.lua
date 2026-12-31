-- The cloud of the Spore Canopy, of what it grows into, and of the one that walks. It is not a bubble: shots go in and hit, but what they
-- would do to whoever is underneath, the cloud pays. When it has nothing left it wilts,
-- and grows back after a while. Whoever shoots from inside is not stopped by it.

local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

local GUESTS = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

-- What is left of a blow for the one that got it.
function Absorb(unit, instigator, amount, damageType)
    local c = unit.NPCloud
    local canopy, now = c.canopy, GetGameTimeSeconds()
    if now > c.till or canopy.Dead or (canopy.Cloud or 0) <= 0 then
        unit.NPCloud = nil
        return amount
    end
    if amount <= 0 or not instigator or damageType == 'Reclaimed' or not instigator.Army or not IsEnemy(instigator.Army, unit.Army) then return amount end
    if IsUnit(instigator) and not instigator.Dead then
        local p, q = canopy:GetPosition(), instigator:GetPosition()
        if VDist2(p[1], p[3], q[1], q[3]) < canopy.Cover.radius then return amount end
    end
    local paid = math.min(amount, canopy.Cloud)
    canopy.Cloud = canopy.Cloud - paid
    canopy.Struck = now
    if (unit.NPPuff or 0) < now then
        unit.NPPuff = now + 0.4
        CreateEmitterAtEntity(unit, unit.Army, Chthon.FX .. 'hatch_emit.bp'):ScaleEmitter(0.7)
    end
    if canopy.Cloud <= 0 then canopy:Wilt() end
    return amount - paid
end

-- `Base`: a building or a creature. What its cloud is like is in lua/chdata.lua (Cloud).
function Cloudy(Base) return ClassUnit(Base) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self.Cover = Data.Passive(self.UnitId, 'Cloud')
        self.Cloud, self.Struck, self.Fed = 0, 0, true
        self:SetMaintenanceConsumptionActive()
        self:ForkThread(self.Breathe)
    end,

    Puff = function(self, on)
        if on == (self.Puffs ~= nil) then return end
        if on then
            self.Puffs = {}
            local size = self.Cover.radius / 13
            for _, name in { 'canopy', 'canopy_edge', 'motes' } do
                local e = CreateAttachedEmitter(self, 0, self.Army, Chthon.FX .. name .. '_emit.bp')
                e:ScaleEmitter(name == 'motes' and 2.5 * size or size)
                table.insert(self.Puffs, e)
                self.Trash:Add(e)
            end
        else
            for _, e in self.Puffs do e:Destroy() end
            self.Puffs = nil
        end
    end,

    Wilt = function(self)
        self.Cloud = 0
        self.Withered = GetGameTimeSeconds() + self.Cover.rest
        self:Puff(false)
        self:PlayUnitSound('Wilt')
        Chthon.Burst(self.Army, self:GetPosition(), { 'spores', 'hatch', 'acid_ring' }, self.Cover.radius / 3.3)
        if self.Living then self.Living:SetRate(0.25) end
    end,

    -- Twice a second: it grows, and says who is under it.
    Breathe = function(self)
        local COVER = self.Cover
        self.Withered = 0
        self.Cloud = COVER.cloud * 0.3
        while not self.Dead do
            WaitTicks(5)
            local now, fed = GetGameTimeSeconds(), self:GetResourceConsumed() >= 0.9
            if self.Cloud <= 0 and now >= self.Withered and fed then
                self.Cloud = COVER.cloud * 0.4
                self:PlayUnitSound('Puff')
                if self.Living then self.Living:SetRate(1) end
            elseif self.Cloud > 0 and fed and now > self.Struck + 2 then
                self.Cloud = math.min(COVER.cloud, self.Cloud + COVER.grows * 0.5)
            end
            local on = self.Cloud > 0 and fed
            self:Puff(on)
            self:SetShieldRatio(self.Cloud / COVER.cloud)
            if on then
                local p = self:GetPosition()
                for _, u in Chthon.Around(self.Army, GUESTS, p[1], p[3], COVER.radius, 'Ally') do
                    if not Chthon.Gone(u) then
                        local c = u.NPCloud
                        -- with two of them, the fullest
                        if not c or c.canopy == self or now > c.till or c.canopy.Dead or (c.canopy.Cloud or 0) < self.Cloud then
                            u.NPCloud = { canopy = self, till = now + 0.8 }
                        end
                    end
                end
            end
        end
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:Puff(false)
        self:SetShieldRatio(0)
        Base.OnKilled(self, instigator, type, overkill)
    end,
} end

Canopy = Cloudy(Hive.Grown(StructureUnit))
