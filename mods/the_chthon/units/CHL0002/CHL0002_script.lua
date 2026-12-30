-- The Hunter: fast and hard, with four scythes. She falls on what she chooses.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Queens = import('/mods/the_chthon/lua/queen.lua')
local Form = Queens.Form

local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL
local PREY = GROUND - categories.STRUCTURE

CHL0002 = ClassUnit(Form) {
    Abilities = {
        SporeRain = Queens.Queen.Abilities.SporeRain,
        Pounce = {
            Use = function(self, a, x, z)
                local range = self.Range or a.range
                local p = self:GetPosition()
                if self.NPBusy or self.BuildingUnit or self.WorkItem then return false end
                local d = VDist2(p[1], p[3], x, z)
                if d > range then           -- as far as she can, in that direction
                    x, z = p[1] + (x - p[1]) * range / d, p[3] + (z - p[3]) * range / d
                end
                if d < 1 or not Chthon.Open(x, z) then return false end
                self:Fall(a, x, z, math.min(d, range))
            end,
            -- on whatever is worth the most, not too close
            Auto = function(self, a)
                if not Chthon.Free(self) or self.BuildingUnit or self.WorkItem then return end
                local p = self:GetPosition()
                local best, most
                for _, u in Chthon.Around(self.Army, PREY, p[1], p[3], (self.Range or a.range) - 2, 'Enemy') do
                    local q, m = u:GetPosition(), u.Blueprint.Economy.BuildCostMass or 0
                    if (not most or m > most) and VDist2(p[1], p[3], q[1], q[3]) > a.near and Chthon.Open(q[1], q[3]) then best, most = q, m end
                end
                if best then return best[1], best[3] end
            end,
        },
    },

    Improve = {
        Elder = Form.Elder,
        Blades = function(self, e) self:Sharpen('Scythes', e) end,
        Bloodlust = function(self, e) self.Lust = e end,
        Tendons = function(self, e) self.Range, self.Force = e.NPRange, e.NPDamage end,
    },

    -- with better tendons she is ready sooner
    Use = function(self, id, x, z, target)
        local done = Form.Use(self, id, x, z, target)
        if done and id == 'Pounce' and self.Range then
            self.NPReady.Pounce = GetGameTimeSeconds() + self.Blueprint.Enhancements.Tendons.NPCooldown
            self:Tell()
        end
        return done
    end,

    Fall = function(self, a, x, z, d)
        local before = Chthon.Orders(self)
        IssueClearCommands({ self })
        local p = self:GetPosition()
        self:SetOrientation(import('/lua/utilities.lua').QuatFromXZDirection(x - p[1], z - p[3]), true)
        self:Act('leap', 1.2)
        self:PlayUnitSound('Leap')
        self.NPBusy = true
        self:SetImmobile(true)
        self:ForkThread(function(self)
            WaitTicks(5)
            if self.Dead then return end
            Chthon.Burst(self.Army, p, { 'hatch', 'quake' }, 1.2)
            Chthon.Vault(self, x, z, 3 + d * 0.22, math.floor(5 + d * 0.28), function(u)
                u:Act('slash', 1.3, 0.8)
                u:PlayUnitSound('Impact')
                u:ShakeCamera(26, 1.4, 0, 0.5)
                Chthon.Burst(u.Army, u:GetPosition(), { 'quake', 'rock', 'gore_drops', 'slag_ring' }, 1.6)
                for _, foe in Chthon.Struck(u.Army, GROUND, x, z, a.radius) do
                    Damage(u, u:GetPosition(), foe, a.damage * (u.Force or 1) * u.NPFury, 'Normal')
                    if not Chthon.Gone(foe) then Chthon.Shove(foe, x, z, 2.5, 0.8) end
                end
                if before[1] then Chthon.Resume(u, before) else IssueAggressiveMove({ u }, { x, GetSurfaceHeight(x, z), z }) end
            end)
        end)
    end,

    -- Bloodlust: what she kills feeds her.
    OnKilledUnit = function(self, victim, experience)
        Form.OnKilledUnit(self, victim, experience)
        local e = self.Lust
        if not e or self.Dead or EntityCategoryContains(categories.WALL, victim) then return end
        self:AdjustHealth(self, self:GetMaxHealth() * e.NPHeal / 100)
        CreateEmitterAtEntity(self, self.Army, Chthon.FX .. 'mend_emit.bp'):ScaleEmitter(1.4)
        if self.Feasting then KillThread(self.Feasting) else self.NPFury = self.NPFury * (1 + e.NPSpeed / 100) end
        self:SetSpeedMult(1 + e.NPSpeed / 100)
        self.Feasting = self:ForkThread(function(self)
            WaitSeconds(e.NPSeconds)
            self.NPFury = self.NPFury / (1 + e.NPSpeed / 100)
            self:SetSpeedMult(1)
            self.Feasting = nil
        end)
    end,
}

TypeClass = CHL0002
