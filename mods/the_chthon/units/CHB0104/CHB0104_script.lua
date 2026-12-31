-- Three arms in the ground: they help what grows and what breeds near them, and all the
-- while they mend whoever is hurt. A building can't help another one by itself in the game: what
-- it gives is added to how fast the other one grows or breeds (Help, in lua/hive.lua).
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit
local Base = Hive.Grown(StructureUnit)

local MEND = Data.Passive('chb0104', 'Mend')
local GROWS = categories.CHTHON * (categories.STRUCTURE + categories.EXPERIMENTAL)
local BREEDS = categories.CHTHON * categories.STRUCTURE
local HURT = categories.CHTHON - categories.WALL - categories.UNTARGETABLE - categories.INSIGNIFICANTUNIT
local RECLAIM = 19

local function grows(u) return u:GetFractionComplete() < 1 end
local function breeds(u) return u:GetFractionComplete() == 1 and (u:IsUnitState('Building') or u:IsUnitState('Upgrading')) end

CHB0104 = ClassUnit(Base) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self.Beams = {}
        self:ForkThread(self.Mend)
        self:ForkThread(self.Tend)
    end,

    Reaches = function(self, u)
        local p, q = self:GetPosition(), u:GetPosition()
        return VDist2(p[1], p[3], q[1], q[3]) <= self.Blueprint.Economy.MaxBuildDistance + (u.Blueprint.Physics.SkirtSizeX or 1) / 2
    end,

    Near = function(self, what, test)
        local p = self:GetPosition()
        local best, dmin
        for _, u in Chthon.Around(self.Army, what, p[1], p[3], self.Blueprint.Economy.MaxBuildDistance + 5, 'Ally') do
            if not u.Dead and u ~= self and test(u) and self:Reaches(u) then
                local q = u:GetPosition()
                local d = VDist2Sq(p[1], p[3], q[1], q[3])
                if not dmin or d < dmin then best, dmin = u, d end
            end
        end
        return best
    end,

    -- Whom to help: the one it was told to, if there is something to do there, or the closest.
    Choose = function(self)
        if self.Resting then return end
        local told = Chthon.Orders(self)[1]
        if told and told.kind == RECLAIM then return end
        local u = told and told.target
        if u and IsUnit(u) and not Chthon.Gone(u) and EntityCategoryContains(GROWS, u) and self:Reaches(u) and (grows(u) or breeds(u)) then
            return u.Older or u
        end
        if self:GetFireState() == 1 then return end
        u = self:Near(GROWS, grows) or self:Near(BREEDS, breeds)
        return u and (u.Older or u)
    end,

    Tend = function(self)
        WaitSeconds(0.5 + Random())
        while not self.Dead do
            local u = self:Choose()
            if u ~= self.Helped then self:Give(u) end
            WaitTicks(6)
        end
    end,

    Give = function(self, u)
        local old, power = self.Helped, self.Blueprint.Economy.BuildRate
        self.Helped = u
        if old and not Chthon.Gone(old) then Hive.Help(old, -power) end
        for _, b in self.Beams or {} do b:Destroy() end
        self.Beams = {}
        if u then
            Hive.Help(u, power)
            for k = 1, 3 do
                local b = AttachBeamEntityToEntity(self, 'Tip' .. k, u, 0, self.Army, Chthon.FX .. 'feed_beam.bp')
                table.insert(self.Beams, b)
                self.Trash:Add(b)
            end
        end
        if not self.Dead and (u ~= nil) ~= (old ~= nil) then self:Works(u ~= nil) end
    end,

    Mend = function(self)
        while not self.Dead do
            WaitSeconds(1)
            local p, n, now = self:GetPosition(), 0, GetGameTimeSeconds()
            for _, u in Chthon.Around(self.Army, HURT, p[1], p[3], MEND.radius, 'Ally') do
                if n < MEND.most and not Chthon.Gone(u) and u ~= self and u:GetFractionComplete() == 1 and u:GetHealth() < u:GetMaxHealth() and (u.NPTended or 0) < now - 0.9 then
                    n = n + 1
                    u.NPTended = now
                    u:AdjustHealth(self, MEND.heal)
                    CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'mend_emit.bp')
                    if math.mod(math.floor(now), 2) == 0 then AttachBeamEntityToEntity(self, 'Tip' .. n, u, -1, self.Army, Chthon.FX .. 'mend_beam.bp') end
                end
            end
        end
    end,

    Works = function(self, on)
        if self.Living then self.Living:Destroy() end
        self.Living = CreateAnimator(self)
        self.Living:PlayAnim('/mods/the_chthon/units/CHB0104/CHB0104_a' .. (on and 'build' or 'idle') .. '.sca', true)
        self.Trash:Add(self.Living)
    end,

    OnPaused = function(self)
        Base.OnPaused(self)
        self.Resting = true
    end,

    OnUnpaused = function(self)
        Base.OnUnpaused(self)
        self.Resting = nil
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:Give(nil)
        Base.OnKilled(self, instigator, type, overkill)
    end,

    OnDestroy = function(self)
        if self.Helped then self:Give(nil) end
        Base.OnDestroy(self)
    end,
}

TypeClass = CHB0104
