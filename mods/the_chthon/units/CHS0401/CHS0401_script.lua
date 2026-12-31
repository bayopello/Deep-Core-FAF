local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')
local Game = import('/lua/game.lua')
local Base = Hive.Hatched(Sea.Diver)

local ARMS = Data.Passive('chs0401', 'Arms')
local WET = categories.ALLUNITS - categories.AIR - categories.WALL - categories.UNTARGETABLE

-- It does not come up. Its arms do, one by one, each beside a different ship.
CHS0401 = ClassUnit(Base) {
    GoreScale = 6,
    Weapons = { Eels = ClassWeapon(Sea.Eels) {}, Snap = Sea.Snapper() },

    Abilities = {
        Maw = {
            Use = function(self, a)
                self:PlayUnitSound('Roar')
                Sea.Whirl(self.Army, self, self:GetPosition()[1], self:GetPosition()[3], a)
            end,
            Auto = function(self, a)
                if self:GetFireState() == 1 then return end
                local p = self:GetPosition()
                if table.getn(Chthon.Struck(self.Army, Sea.NAVY, p[1], p[3], a.radius)) >= a.crowd then return p[1], p[3] end
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Base.OnStopBeingBuilt(self, builder, layer)
        self.Arms, self.Rest = {}, {}
        for k = 1, ARMS.most do self.Rest[k] = 0 end
        self:ForkThread(self.Reach)
        IssueDive({ self })
    end,

    -- once it has gone down, nobody makes it come up
    OnMotionVertEventChange = function(self, new, old)
        Base.OnMotionVertEventChange(self, new, old)
        if new == 'Bottom' then
            self:RemoveCommandCap('RULEUCC_Dive')
            self:RequestRefreshUI()
        end
    end,

    Reach = function(self)
        while not self.Dead do
            WaitSeconds(0.7)
            local now, p = GetGameTimeSeconds(), self:GetPosition()
            local free
            for k = 1, ARMS.most do
                local arm = self.Arms[k]
                if arm and Chthon.Gone(arm) then
                    self.Arms[k], arm = nil, nil
                    self.Rest[k] = math.max(self.Rest[k], now + ARMS.rest)        -- cut off: it takes a while
                end
                if arm then
                    local q = arm:GetPosition()
                    if VDist2(p[1], p[3], q[1], q[3]) > ARMS.reach + 14 then arm:Withdraw() self.Arms[k], self.Rest[k] = nil, now + 1 end
                elseif now >= self.Rest[k] and not free then
                    free = k
                end
            end
            if free and self:GetFireState() ~= 1 and not self:IsStunned() then
                local prey = self:Choose(p)
                if prey then self:Raise(free, prey) end
            end
        end
    end,

    -- the one worth most that has fewer arms on it than it deserves
    Choose = function(self, p)
        local best, most
        for _, u in Chthon.Around(self.Army, WET, p[1], p[3], ARMS.reach, 'Enemy') do
            if not Chthon.Gone(u) then
                local q = u:GetPosition()
                if GetSurfaceHeight(q[1], q[3]) > GetTerrainHeight(q[1], q[3]) + 0.8 then
                    local n = 0
                    for _, arm in self.Arms do if arm.Prey == u then n = n + 1 end end
                    local mass = u.Blueprint.Economy.BuildCostMass or 1
                    if n < (mass > 6000 and 3 or mass > 1500 and 2 or 1) then
                        local s = mass / (1 + n * 2)
                        if not most or s > most then best, most = u, s end
                    end
                end
            end
        end
        return best
    end,

    Raise = function(self, k, prey)
        local p, q, bp = self:GetPosition(), prey:GetPosition(), prey.Blueprint
        local a = Random() * 6.28
        for try = 0, 5 do
            local b = a + try * 1.05
            local r = 1.6 + math.min(bp.SizeX or 1, bp.SizeZ or 1) * 0.5
            local x, z = q[1] + math.sin(b) * r, q[3] + math.cos(b) * r
            if GetSurfaceHeight(x, z) > GetTerrainHeight(x, z) + 0.8 then
                Game.IgnoreRestrictions(true)
                local arm = CreateUnitHPR('chs9001', self.Army, x, GetSurfaceHeight(x, z), z, 0, math.atan2(q[1] - x, q[3] - z), 0)
                Game.IgnoreRestrictions(false)
                if arm and not arm:BeenDestroyed() then
                    arm.Kraken, arm.Prey = self, prey
                    self.Arms[k] = arm
                    arm:ForkThread(arm.Live)
                end
                return
            end
        end
    end,

    OnKilled = function(self, instigator, type, overkill)
        for _, arm in self.Arms or {} do if not Chthon.Gone(arm) then arm:Kill() end end
        Base.OnKilled(self, instigator, type, overkill)
    end,

    OnDestroy = function(self)
        for _, arm in self.Arms or {} do if not Chthon.Gone(arm) then arm:Destroy() end end
        Base.OnDestroy(self)
    end,
}

TypeClass = CHS0401
