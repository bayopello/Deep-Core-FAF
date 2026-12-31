-- The Broodhurler: it breeds like a pit, but nobody walks out of it. Every litter goes into
-- a pod, and the pod to the other end of the map.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Mycelium = import('/mods/the_chthon/lua/mycelium.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local LandFactoryUnit = import('/lua/defaultunits.lua').LandFactoryUnit
local Base = Chthon.Skilled(Hive.Pit(LandFactoryUnit))

local VOLLEY = Data.Ability('chb2401', 'Volley')
local POD = '/mods/the_chthon/projectiles/CHBrood/CHBrood_proj.bp'

CHB2401 = ClassUnit(Base) {
    Abilities = {
        Volley = {
            Use = function(self, a, x, z)
                self.Goal = { x, z }
                if self.Loads[1] and not self.Hurling then self:ForkThread(self.Empty) end
            end,
        },
    },

    OnCreate = function(self)
        Base.OnCreate(self)
        self.Loads = {}
    end,

    -- Out of the belly and into the horn. On automatic it leaves at once, to the place it was
    -- given or to the rally point; if not, it waits with the others.
    Birth = function(self, eggs)
        local what, orders = eggs.Blueprint.NPLitter, Chthon.Orders(eggs)
        eggs:Destroy()
        self:PlayUnitSound('Load')
        while table.getn(self.Loads) >= VOLLEY.most and not self.Dead do WaitSeconds(1) end
        if self.Dead then return end
        table.insert(self.Loads, { bp = what.bp, count = what.count, orders = orders })
        self:Count()
        if self.NPAuto.Volley and not self.Hurling then self:Empty() end
    end,

    -- how many are waiting: the bar under its health
    Count = function(self)
        self:SetShieldRatio(table.getn(self.Loads) / VOLLEY.most)
    end,

    Empty = function(self)
        self.Hurling = true
        while self.Loads[1] and not self.Dead do
            local load = table.remove(self.Loads, 1)
            self:Count()
            local goal, p = self.Goal, self:GetPosition()
            if not goal then            -- the last thing they were told: the first ones are how to walk out
                for _, q in ipairs(load.orders) do if q.x then goal = { q.x, q.z } end end
            end
            if not goal then goal = { p[1], p[3] + 16 } end
            self:Hurl(load, goal[1] + (Random() - 0.5) * VOLLEY.spread, goal[2] + (Random() - 0.5) * VOLLEY.spread)
        end
        self.Hurling = nil
    end,

    Hurl = function(self, load, x, z)
        Arsenal.Face(self, 'Yaw', x, z, 40)
        if self.Dead then return end
        Arsenal.Clip(self, 'fire', 1)
        WaitSeconds(0.62)
        if self.Dead then return end
        local army, p = self.Army, self:GetPosition('Muzzle')
        local t = math.max(4, math.min(15, VDist2(p[1], p[3], x, z) / 40))
        local g, y = 11, GetSurfaceHeight(x, z)
        local pod = self:CreateProjectileAtBone(POD, 'Muzzle')
        pod.NPOwner = self
        pod:SetBallisticAcceleration(-g)
        pod:SetVelocity((x - p[1]) / t, (y - p[2]) / t + 0.5 * g * t, (z - p[3]) / t)
        self:PlayUnitSound('Birth')
        self:ShakeCamera(70, 3, 0, 0.7)
        Chthon.Burst(army, p, { 'kiln', 'spores', 'slag_flash' }, 5)
        Chthon.Burst(army, self:GetPosition(), { 'quake', 'spit_dust' }, 7)
        pod.NPOpens = function(at, shield) Open(self, army, load, at, shield) end
        WaitSeconds(0.9)
    end,
}

-- A place where they can stand, the closest to where it fell.
local function dry(x, z)
    if Chthon.Open(x, z) then return x, z end
    for r = 3, 33, 3 do
        for k = 0, 11 do
            local a = k * 0.5236
            local tx, tz = x + math.sin(a) * r, z + math.cos(a) * r
            if Chthon.Open(tx, tz) then return tx, tz end
        end
    end
end

-- `mother` may be dead by now. A shield breaks the pod before time, and they come out hurt.
function Open(mother, army, load, at, shield)
    if mother:BeenDestroyed() then mother = nil end
    local x, z = dry(at[1], at[3])
    if not shield then
        for _, u in Chthon.Struck(army, categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE, at[1], at[3], VOLLEY.blast) do Damage(mother, at, u, VOLLEY.damage, 'Normal') end
        if x then Mycelium.Spread(army, x, z, 6, { seconds = 60 }) end
    end
    if not x then return end
    local turn = Random() * 6.28
    for k = 1, load.count do
        local child = Chthon.Hatch(load.bp, army, x, z, mother)
        if child then
            if shield then child:SetHealth(child, child:GetMaxHealth() * 0.5) end
            local a = turn + k * 6.28 / load.count
            local tx, tz = x + math.sin(a) * 2.6, z + math.cos(a) * 2.6
            if not Chthon.Open(tx, tz) then tx, tz = x, z end
            Chthon.Vault(child, tx, tz, 1.4, 6)
        end
    end
end

TypeClass = CHB2401
