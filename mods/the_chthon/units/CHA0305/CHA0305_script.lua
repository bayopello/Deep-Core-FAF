local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Flyer = import('/mods/the_chthon/lua/sky.lua').Flyer

local PREY = categories.MOBILE * categories.LAND - categories.EXPERIMENTAL - categories.COMMAND - categories.UNTARGETABLE
local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

CHA0305 = ClassUnit(Flyer) {
    Weapons = { Spit = ClassWeapon(Chthon.Lob) {} },

    Abilities = {
        Snatch = {
            Use = function(self, a, x, z, target)
                if self.NPPrey or Chthon.Gone(target) or target.NPShoved or target.NPHeld or not EntityCategoryContains(PREY, target) then return false end
                local p, q = self:GetPosition(), target:GetPosition()
                if VDist2(p[1], p[3], q[1], q[3]) > a.range then
                    self:Approach(a.range * 0.9, function()
                        if Chthon.Gone(target) then return end
                        local q = target:GetPosition()
                        return q[1], q[3]
                    end, function() self:Use('Snatch', x, z, target) end)
                    return false
                end
                self:ForkThread(self.Lift, a, target)
            end,
            -- the one that is worth most
            Auto = function(self, a)
                if self.NPPrey or not Chthon.Free(self) then return end
                local p, best, most = self:GetPosition(), nil, 40
                for _, u in Chthon.Around(self.Army, PREY, p[1], p[3], a.range, 'Enemy') do
                    local worth = not Chthon.Gone(u) and not u.NPHeld and not u.NPShoved and u.Blueprint.Economy.BuildCostMass or 0
                    if worth > most then best, most = u, worth end
                end
                if best then
                    local q = best:GetPosition()
                    return q[1], q[3], best
                end
            end,
        },
    },

    -- Up it goes, held by the talons, and it is let go over whoever there is.
    Lift = function(self, a, prey)
        self.NPPrey, prey.NPHeld = prey, true
        self:Act('grab', 1.2)
        self:PlayUnitSound('Snatch')
        prey:SetStunned(a.seconds + 2)
        prey:SetImmobile(true)
        local from, tall = table.copy(prey:GetPosition()), prey.Blueprint.SizeY or 0.8
        local held, over = 0, nil
        while not self.Dead and not Chthon.Gone(prey) and held < a.seconds * 10 do
            held = held + 1
            local g, t = self:GetPosition('Grip'), math.min(1, held / 9)
            prey:SetPosition({ from[1] + (g[1] - from[1]) * t, from[2] + (g[2] - tall * 0.7 - from[2]) * t, from[3] + (g[3] - from[3]) * t }, true)
            if held == 10 then self:Act('hold', 1, nil, true) end
            if held > 14 and math.mod(held, 3) == 0 then
                -- somebody to throw it at
                over = nil
                for _, u in Chthon.Struck(self.Army, GROUND, g[1], g[3], a.throw) do
                    if u ~= prey then over = u break end
                end
                if over then break end
            end
            WaitTicks(1)
        end
        if not self.Dead then self:Calm() end
        self.NPPrey = nil
        if Chthon.Gone(prey) then return end
        local p, x, z = table.copy(prey:GetPosition()), nil, nil
        if over and not Chthon.Gone(over) then
            local q = over:GetPosition()
            x, z = q[1], q[3]
        else
            x, z = p[1], p[3]
        end
        local army, me = self.Army, self
        Chthon.Fall(prey, p, x, z, 8, function(prey)
            prey.NPHeld = nil
            local q = table.copy(prey:GetPosition())
            Chthon.Burst(army, q, { 'gore', 'gore_drops', 'rock', 'spit_dust', 'quake' }, 1.4)
            if not me:BeenDestroyed() then me:PlayUnitSound('Impact') end
            DamageArea(not me.Dead and me or nil, q, a.radius, a.damage, 'Normal', false, false)
        end)
    end,

    OnKilled = function(self, instigator, type, overkill)
        Flyer.OnKilled(self, instigator, type, overkill)
        local prey = self.NPPrey
        if not Chthon.Gone(prey) then
            self.NPPrey = nil
            local p = table.copy(prey:GetPosition())
            Chthon.Fall(prey, p, p[1], p[3], 8, function(u) u.NPHeld = nil end)
        end
    end,
}

TypeClass = CHA0305
