-- The Borers of every rank. They plant what grows by itself, and turn wrecks into more
-- creatures: what each one eats and gives birth to is in lua/chdata.lua (Devour).
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Creature = import('/mods/the_chthon/lua/hive.lua').Planter(Chthon.Creature)

Borer = ClassUnit(Creature) {
    GoreScale = 0.9,
    Working = 'bite',
    Tends = 16,
    Weapons = { Maw = ClassWeapon(Chthon.Strike) {} },

    Abilities = {
        Devour = {
            Use = function(self, a, x, z, wreck)
                self.Meal = wreck
                self.Told = true
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self.Belly, self.Births = 0, 0
        self.Diet = self:Skill('Devour')
        self:ForkThread(self.Graze)
    end,

    -- What it was told to eat; on automatic, whatever is in front of it, and
    -- with nothing better to do it goes and looks for more.
    NextMeal = function(self)
        local p, meal = self:GetPosition(), self.Meal
        if meal and not meal:BeenDestroyed() then
            if self.Told or Chthon.Idle(self) then
                local q = meal:GetPosition()
                return meal, VDist2(p[1], p[3], q[1], q[3])
            end
        end
        self.Meal = nil
        if not self.NPAuto.Devour then return end
        return Chthon.Wreck(p[1], p[3], Chthon.Idle(self) and self.Diet.sight or self.Diet.range)
    end,

    Graze = function(self)
        local chewing
        while not self.Dead do
            WaitSeconds(1)
            local meal, d
            if not self:IsUnitState('Building') and not self:IsUnitState('Reclaiming') and not self:IsUnitState('Repairing') then meal, d = self:NextMeal() end
            if meal then self.NPOwnWay = GetGameTimeSeconds() + 3 end      -- the pack leaves it alone
            if meal and d > self.Diet.range then
                if self.Meal ~= meal or self.Told then
                    self.Meal, self.Told = meal, nil
                    local q = meal:GetPosition()
                    Chthon.Go(self, q[1], q[3])
                end
            elseif meal then
                if self.Meal and Chthon.Idle(self) or self.Told then
                    self.Told = nil
                    IssueClearCommands({ self })
                end
                self:Act('bite', 1, 0.9)
                chewing = not chewing
                if chewing then self:PlayUnitSound('Devour') end
                CreateEmitterAtBone(self, 'Drill', self.Army, '/effects/emitters/destruction_explosion_sparks_02_emit.bp'):ScaleEmitter(0.4)
                local bite = math.min(self.Diet.bite, meal.MaxMassReclaim * meal.ReclaimLeft)
                self.Belly = self.Belly + bite
                meal:OnDamage(self, meal:GetMaxHealth() * bite / meal.MaxMassReclaim + 0.1, nil, 'Normal')
                self:Bear()
            end
        end
    end,

    Bear = function(self)
        local young = self.Diet.young[math.mod(self.Births, table.getn(self.Diet.young)) + 1]
        if self.Belly < young[2] then return end
        local p, h = self:GetPosition(), self:GetHeading()
        if Chthon.Hatch(young[1], self.Army, p[1] - math.sin(h) * self.Diet.behind, p[3] - math.cos(h) * self.Diet.behind, self) then
            self.Belly = self.Belly - young[2]
            self.Births = self.Births + 1
        else
            self.Belly = young[2]       -- full: it waits
        end
    end,
}

