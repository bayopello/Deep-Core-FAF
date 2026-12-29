local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')
local Data = import('/mods/nucleo_profundo_mod/lua/chdata.lua')
local Creature = Chthon.Creature

local CHARGE = Data.Ability('chl0202', 'Charge')
local PLATES = Data.Passive('chl0202', 'Plates')
local PREY = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL
local ROCK_HARD = categories.STRUCTURE + categories.EXPERIMENTAL + categories.COMMAND

CHL0202 = ClassUnit(Creature) {
    GoreScale = 1.4,
    Weapons = {
        Horns = ClassWeapon(Chthon.Strike) {},
        Vents = ClassWeapon(Chthon.Lob) {},
    },

    Abilities = {
        Charge = {
            Use = function(self, a, x, z)
                if self.NPBusy then return false end
                self:ForkThread(self.Charge, x, z, not self.NPByItself)
                self.NPByItself = nil
            end,
            Auto = function(self, a)
                if not Chthon.Free(self) then return end
                local p = self:GetPosition()
                local prey, d = Chthon.Nearest(Chthon.Around(self.Army, PREY, p[1], p[3], a.range, 'Enemy'), p[1], p[3])
                if not prey or d <= a.near then return end
                local q = prey:GetPosition()
                if not self:Clear(p, q, d) then return end
                self.NPByItself = true
                return q[1], q[3], prey
            end,
        },
    },

    -- the plates are thickest in front
    OnDamage = function(self, instigator, amount, vector, damageType)
        if vector and instigator and instigator ~= self and vector[1] and damageType ~= 'Reclaimed' then
            local h = self:GetHeading()
            local l = math.sqrt(vector[1] * vector[1] + vector[3] * vector[3])
            if l > 0.01 and (vector[1] * math.sin(h) + vector[3] * math.cos(h)) / l < -0.6 then amount = amount * (1 - PLATES.share / 100) end
        end
        Creature.OnDamage(self, instigator, amount, vector, damageType)
    end,

    -- a straight run with no rock in the way
    Clear = function(self, p, q, d)
        if not Chthon.Hooks.Blocked then return true end
        for k = 2, d - 1, 2 do
            if Chthon.Hooks.Blocked(p[1] + (q[1] - p[1]) * k / d, p[3] + (q[3] - p[3]) * k / d) then return false end
        end
        return true
    end,

    -- It runs in a straight line and nothing makes it turn, so it doesn't use the
    -- game's own movement: that one slows down for corners and for other units.
    -- `told`: the player asked for it, so it stops there afterwards.
    Charge = function(self, gx, gz, told)
        local p = self:GetPosition()
        local d = math.max(1, VDist2(p[1], p[3], gx, gz))
        local dx, dz = (gx - p[1]) / d, (gz - p[3]) / d
        local before = not told and Chthon.Orders(self)
        d = math.min(d, CHARGE.range)
        local from, to = self:GetHeading(), math.atan2(dx, dz)
        local turn = math.mod(to - from + 9.42478, 6.28319) - 3.14159
        self.NPBusy = true
        self.NPOwnWay = GetGameTimeSeconds() + CHARGE.longest + 1
        self:PlayUnitSound('Charge')
        self:Act('gore', 0.7)                -- it paws the ground first
        IssueClearCommands({ self })
        for k = 1, 6 do
            WaitTicks(1)
            if self.Dead then return end
            local h = (from + turn * k / 6) / 2
            self:SetOrientation({ 0, math.sin(h), 0, math.cos(h) }, true)
        end
        self:Act('charge', 1.5, nil, true)
        local hit, stopped, speed, run = {}, false, 0.25, 0
        local x, z = p[1], p[3]
        while run < d + CHARGE.past and not stopped do
            speed = math.min(CHARGE.speed, speed + 0.13)
            local nx, nz = x + dx * speed, z + dz * speed
            if Chthon.Hooks.Blocked and Chthon.Hooks.Blocked(nx + dx * 1.6, nz + dz * 1.6) then break end
            x, z, run = nx, nz, run + speed
            self:SetPosition({ x, GetSurfaceHeight(x, z), z }, true)
            WaitTicks(1)
            if self.Dead then return end
            for _, u in Chthon.Struck(self.Army, PREY, x + dx * 1.4, z + dz * 1.4, 1.5) do
                if not Chthon.Gone(u) and not hit[u.EntityId] then
                    hit[u.EntityId] = true
                    if EntityCategoryContains(ROCK_HARD, u) then stopped = true else Chthon.Shove(u, x - dx, z - dz, CHARGE.throw) end
                    self:PlayUnitSound('Impact')
                    Chthon.Burst(self.Army, u:GetPosition(), { 'slag_drops' }, 0.8)
                    Damage(self, self:GetPosition(), u, CHARGE.damage * self.NPFury * (EntityCategoryContains(categories.STRUCTURE, u) and CHARGE.wall or 1), 'Normal')
                end
            end
        end
        self:Calm()
        self.NPBusy = false
        self.NPOwnWay = nil
        if stopped then self:SetStunned(0.5) end
        if before and before[1] then
            Chthon.Resume(self, before)
        elseif not told then
            IssueAggressiveMove({ self }, { x, GetSurfaceHeight(x, z), z })
        end
    end,
}

TypeClass = CHL0202
