-- The Usurper: it calls the units of the enemy, one at a time, and they come over. They fight
-- for the hive while the fungus eats them, and when they fall something hatches from them.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit
local Base = Chthon.Skilled(Hive.Grown(StructureUnit))

local PUPPETS = Data.Passive('chb2402', 'Puppets')
local PREY = categories.MOBILE * categories.LAND + categories.STRUCTURE + categories.MOBILE * categories.NAVAL
    - categories.EXPERIMENTAL - categories.COMMAND - categories.WALL - categories.UNTARGETABLE - categories.INSIGNIFICANTUNIT

local function good(u, army)
    return not Chthon.Gone(u) and IsUnit(u) and not u.NPCalled and IsEnemy(army, u.Army) and u:GetFractionComplete() == 1 and EntityCategoryContains(PREY, u)
        and (u.Blueprint.Economy.BuildCostMass or 0) <= PUPPETS.mass and not u:IsUnitState('Attached')
end

CHB2402 = ClassUnit(Base) {
    Abilities = {
        Usurp = {
            Use = function(self, a, x, z, target)
                if self.Calling or self.Quiet or not good(target, self.Army) or self:GetResourceConsumed() < 0.9 or self:Mine() >= PUPPETS.most then return false end
                local p, q = self:GetPosition(), target:GetPosition()
                if VDist2(p[1], p[3], q[1], q[3]) > a.range then return false end
                self:ForkThread(self.Call, a, target)
            end,
            -- the one that is worth most: mobile ones first
            Auto = function(self, a)
                if self.Calling or self.Quiet then return end
                local p, best, most = self:GetPosition(), nil, 0
                for _, u in Chthon.Around(self.Army, PREY, p[1], p[3], a.range, 'Enemy') do
                    if good(u, self.Army) then
                        local worth = (u.Blueprint.Economy.BuildCostMass or 0) * u:GetHealthPercent() * (EntityCategoryContains(categories.STRUCTURE, u) and 0.35 or 1)
                        if worth > most then best, most = u, worth end
                    end
                end
                if best then
                    local q = best:GetPosition()
                    return q[1], q[3], best
                end
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self.Puppets = {}
        self:SetMaintenanceConsumptionActive()
        for name, k in { spores = 1.4, motes = 2.5 } do self.Trash:Add(CreateAttachedEmitter(self, 'Stalk', self.Army, Chthon.FX .. name .. '_emit.bp'):ScaleEmitter(k)) end
    end,

    -- how many of them are still standing
    Mine = function(self)
        for k = table.getn(self.Puppets), 1, -1 do
            if Chthon.Gone(self.Puppets[k]) then table.remove(self.Puppets, k) end
        end
        return table.getn(self.Puppets)
    end,

    Call = function(self, a, target)
        self.Calling = true
        target.NPCalled = true
        Arsenal.Clip(self, 'fire', 1)
        self:PlayUnitSound('Call')
        local beats = math.floor(a.seconds * 10 / 3)
        for k = 1, beats do
            if Chthon.Gone(target) then break end
            AttachBeamEntityToEntity(self, 'Muzzle', target, -1, self.Army, Chthon.FX .. 'call_beam.bp')
            if math.mod(k, 3) == 1 then CreateEmitterAtEntity(target, self.Army, Chthon.FX .. 'infected_emit.bp') end
            WaitTicks(3)
        end
        self.Calling = nil
        if Chthon.Gone(target) then return end
        target.NPCalled = nil
        local taken = import('/lua/SimUtils.lua').TransferUnitsOwnership({ target }, self.Army, false, true)
        local u = taken and taken[1]
        if not u or Chthon.Gone(u) then return end
        self:PlayUnitSound('Take')
        Chthon.Burst(self.Army, u:GetPosition(), { 'hatch', 'acid_ring', 'spores', 'mend' }, 2)
        table.insert(self.Puppets, u)
        Chthon.Puppet(u, self.Army, PUPPETS.share, PUPPETS.life)
    end,

    OnScriptBitSet = function(self, bit)
        if bit == 4 then
            self.Quiet = true
            self:SetMaintenanceConsumptionInactive()
        else
            Base.OnScriptBitSet(self, bit)
        end
    end,

    OnScriptBitClear = function(self, bit)
        if bit == 4 then
            self.Quiet = nil
            self:SetMaintenanceConsumptionActive()
        else
            Base.OnScriptBitClear(self, bit)
        end
    end,

    -- Without the voice there is nothing to hold them up, and nothing comes out of them.
    OnKilled = function(self, instigator, type, overkill)
        for _, u in self.Puppets or {} do
            if not Chthon.Gone(u) then
                u.NPInfection = nil
                u:ForkThread(function(u) WaitSeconds(0.5 + Random() * 3) u:Kill() end)
            end
        end
        Base.OnKilled(self, instigator, type, overkill)
    end,
}

TypeClass = CHB2402
