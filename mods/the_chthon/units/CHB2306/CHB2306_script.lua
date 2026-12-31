-- The Gullet: four tongues that go out for whatever comes near, bring it to the mouth and
-- keep it there until there is nothing left. What it does not reach, it spits at.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Clip = import('/mods/the_chthon/lua/arsenal.lua').Clip
local Weapon = import('/lua/sim/weapon.lua').Weapon
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit
local Base = Hive.Grown(StructureUnit)

local T = Data.Passive('chb2306', 'Tongues')
local PREY = categories.MOBILE * categories.LAND - categories.EXPERIMENTAL - categories.COMMAND - categories.UNTARGETABLE
local BEAM = Chthon.FX .. 'gullet_beam.bp'

local function good(self, u)
    if Chthon.Gone(u) or u.NPHeld or u.NPBusy or not IsUnit(u) or not EntityCategoryContains(PREY, u) or u:IsUnitState('Attached') then return false end
    local p, q = self:GetPosition(), u:GetPosition()
    return VDist2(p[1], p[3], q[1], q[3]) <= T.radius
end

CHB2306 = ClassUnit(Base) {
    Weapons = {
        Horns = ClassWeapon(Chthon.Lob) {},
        Tongues = ClassWeapon(Weapon) {
            OnFire = function(self)
                local unit, target = self.unit, self:GetCurrentTarget()
                if unit.Dead or unit:GetFractionComplete() < 1 then return end
                if target and target.GetSource then target = target:GetSource() end
                unit:Reach(target)
            end,
        },
    },

    OnCreate = function(self)
        Base.OnCreate(self)
        self.Held = {}
    end,

    Reach = function(self, target)
        local k
        for i = 1, T.count do if not self.Held[i] then k = i break end end
        if not k then return end
        if not target or not good(self, target) then
            local p, seen = self:GetPosition(), {}
            for _, u in Chthon.Around(self.Army, PREY, p[1], p[3], T.radius, 'Enemy') do if good(self, u) then table.insert(seen, u) end end
            target = Chthon.Nearest(seen, p[1], p[3])
        end
        if not target then return end
        self.Held[k] = target
        target.NPHeld = self
        self:ForkThread(self.Drag, k, target)
    end,

    Drag = function(self, k, prey)
        local bone, mouth = 'Claw' .. k, self:GetPosition('Mouth')
        local mx, my, mz = mouth[1], mouth[2] + 0.5, mouth[3]
        local function pull() AttachBeamEntityToEntity(self, bone, prey, -1, self.Army, BEAM) end
        self:PlayUnitSound('Lash')
        pull()
        WaitTicks(2)
        if Chthon.Gone(prey) then self:Forget(k) return end
        prey:SetImmobile(true)
        local p = prey:GetPosition()
        local x, y, z = p[1], p[2], p[3]
        local ticks = math.max(6, math.floor(VDist2(x, z, mx, mz) / T.speed * 10))
        for t = 1, ticks do
            if Chthon.Gone(prey) then self:Forget(k) return end
            local f = t / ticks
            prey:SetPosition({ x + (mx - x) * f, y + (my - y) * f + 9 * f * (1 - f), z + (mz - z) * f }, true)
            if math.mod(t, 3) == 1 then
                prey:SetStunned(0.7)
                pull()
            end
            WaitTicks(1)
        end
        -- and there it stays
        local till, beat = GetGameTimeSeconds() + T.most, 0
        prey.CreateWreckage = function() end
        while GetGameTimeSeconds() < till and not Chthon.Gone(prey) do
            prey:SetPosition({ mx + (Random() - 0.5) * 0.7, my - 0.2 * Random(), mz + (Random() - 0.5) * 0.7 }, true)
            prey:SetStunned(0.7)
            pull()
            if math.mod(beat, 2) == 0 then
                Clip(self, 'chew', 1)
                self:PlayUnitSound('Chew')
            end
            beat = beat + 1
            Chthon.Burst(self.Army, { mx, my, mz }, { 'gore', 'gore_drops', 'slag_drops' }, 1)
            Damage(self, mouth, prey, T.chew * 0.4, 'Normal')
            WaitTicks(4)
        end
        if Chthon.Gone(prey) then
            local bp = prey.Blueprint
            if not prey:BeenDestroyed() then prey:HideBone(0, true) end
            self:AdjustHealth(self, bp.Defense.MaxHealth * T.heals / 100)
            self.Brain:GiveResource('MASS', (bp.Economy.BuildCostMass or 0) * T.mass / 100)
            self.Held[k] = nil
        else
            self:Release(k)       -- too much for it
        end
    end,

    Forget = function(self, k)
        local prey = self.Held[k]
        self.Held[k] = nil
        if prey and not Chthon.Gone(prey) then prey.NPHeld = nil end
    end,

    -- out it goes, some steps away
    Release = function(self, k)
        local prey = self.Held[k]
        self.Held[k] = nil
        if not prey or Chthon.Gone(prey) then return end
        prey.CreateWreckage = nil
        local p, a = self:GetPosition(), Random() * 6.28
        for try = 0, 11 do
            local b = a + try * 0.52
            local x, z = p[1] + math.sin(b) * 5, p[3] + math.cos(b) * 5
            if Chthon.Open(x, z) or try == 11 then
                Chthon.Vault(prey, x, z, 2.5, 8, function(u) u.NPHeld = nil end)
                return
            end
        end
    end,

    OnKilled = function(self, instigator, type, overkill)
        for k = 1, T.count do self:Release(k) end
        Base.OnKilled(self, instigator, type, overkill)
    end,

    OnDestroy = function(self)
        for k = 1, T.count do self:Release(k) end
        Base.OnDestroy(self)
    end,
}

TypeClass = CHB2306
