local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')

local ARMS = Data.Passive('chs0401', 'Arms')
local WET = categories.ALLUNITS - categories.AIR - categories.WALL - categories.UNTARGETABLE

-- One arm of the Kraken. It comes up, and hits what it has beside it until it is dead, it
-- goes away, or somebody cuts it off.
CHS9001 = ClassUnit(Sea.Swimmer) {
    GoreScale = 2.4,

    Live = function(self)
        self:SetImmobile(true)
        local p = self:GetPosition()
        Chthon.Burst(self.Army, p, { 'splash', 'foam' }, 2)
        self:PlayUnitSound('Rise')
        self:Act('rise', 1)
        WaitSeconds(1)
        while not self.Dead do
            local prey = self:Beside()
            if not prey then break end
            self:Hold(prey)
            local q = prey:GetPosition()
            self:SetOrientation(import('/lua/utilities.lua').QuatFromXZDirection(q[1] - p[1], q[3] - p[3]), true)
            self:Act('slam', 1, 1.3)
            WaitSeconds(0.75)
            if self.Dead then return end
            if not Chthon.Gone(prey) then q = prey:GetPosition() end
            Chthon.Burst(self.Army, { q[1], GetSurfaceHeight(q[1], q[3]), q[3] }, { 'splash', 'foam', 'gore_drops' }, 1.8)
            self:PlayUnitSound('Slam')
            local owner = not Chthon.Gone(self.Kraken) and self.Kraken or self
            for _, u in Chthon.Struck(self.Army, WET, q[1], q[3], ARMS.radius) do Damage(owner, p, u, ARMS.damage * (u == prey and 1 or 0.5), 'Normal') end
            WaitSeconds(ARMS.every - 0.75)
        end
        if not self.Dead then self:Withdraw() end
    end,

    -- its own, or whoever has come close
    Beside = function(self)
        local p, u = self:GetPosition(), self.Prey
        if u and not Chthon.Gone(u) then
            local q = u:GetPosition()
            if VDist2(p[1], p[3], q[1], q[3]) < 5 + (u.Blueprint.SizeZ or 1) * 0.5 then return u end
        end
        self.Prey = Chthon.Nearest(Chthon.Struck(self.Army, WET, p[1], p[3], 6), p[1], p[3])
        return self.Prey
    end,

    Hold = function(self, prey)
        if self.Held == prey then return end
        self:Free()
        if EntityCategoryContains(categories.MOBILE, prey) then
            self.Held = prey
            Arsenal.Drag(prey, ARMS.slow / 100)
        end
    end,

    Free = function(self)
        if self.Held and not Chthon.Gone(self.Held) then Arsenal.Drag(self.Held, -ARMS.slow / 100) end
        self.Held = nil
    end,

    Withdraw = function(self)
        if self.Dead or self.Leaving then return end
        self.Leaving = true
        self:Free()
        self:ForkThread(function(self)
            self:Act('rise', -1.4):SetAnimationFraction(1)
            Chthon.Burst(self.Army, self:GetPosition(), { 'foam' }, 1.6)
            WaitSeconds(0.8)
            self:Destroy()
        end)
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:Free()
        Sea.Swimmer.OnKilled(self, instigator, type, overkill)
    end,
}

TypeClass = CHS9001
