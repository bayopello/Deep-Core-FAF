local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Weapon = import('/lua/sim/weapon.lua').Weapon
local Creature = Chthon.Creature

-- It has no gun: it is the shell. A litter shares out the prey: once enough of them are
-- in the air for one, the others look for something else.
local Leap = ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, target = self.unit, self:GetCurrentTarget()
        if not target or unit.Dead or unit.NPBusy or unit:IsStunned() or unit:IsUnitState('Attached') then return end
        if target.GetSource then target = target:GetSource() end
        if Chthon.Gone(target) then return end
        local damage = Chthon.Strength(self)
        if (target.NPDoom or 0) >= target:GetHealth() then
            self:ResetTarget()
            return
        end
        target.NPDoom = (target.NPDoom or 0) + damage
        unit.NPBusy = true
        unit:ForkThread(unit.Jump, target, damage)
    end,
}

CHL0104 = ClassUnit(Creature) {
    Weapons = { Leap = Leap },

    Jump = function(self, prey, damage)
        self.Doomed, self.Bite = prey, damage
        local p = self:GetPosition()
        local x, y, z = p[1], p[2], p[3]
        local q = prey:GetPosition()
        self:SetImmobile(true)
        self:SetOrientation(import('/lua/utilities.lua').QuatFromXZDirection(q[1] - x, q[3] - z), true)
        self:Act('leap', 1.1)
        WaitTicks(5)
        self:PlayUnitSound('Leap')
        Chthon.Burst(self.Army, p, { 'hatch' }, 0.4)
        local bx, by, bz = x, y, z
        -- up: straight at it, wherever it goes
        for k = 1, 10 do
            if self.Dead then return end
            if not Chthon.Gone(prey) then
                q = prey:GetPosition()
                bx, by, bz = q[1], q[2] - 0.4, q[3]
            end
            local t = k / 10
            t = t * (1.6 - 0.6 * t)
            self:SetPosition({ x + (bx - x) * t, y + (by - y) * t, z + (bz - z) * t }, true)
            WaitTicks(1)
        end
        if self.Dead then return end
        self:Forget()
        if not Chthon.Gone(prey) and VDist2(bx, bz, x, z) < 44 then
            -- it bites with all it has, and that is the end of it
            self:PlayUnitSound('Bite')
            CreateEmitterAtEntity(prey, self.Army, '/effects/emitters/destruction_explosion_sparks_02_emit.bp'):ScaleEmitter(1.2)
            Chthon.Burst(self.Army, { bx, by, bz }, { 'gore', 'gore_drops', 'acid_flash' }, 0.9)
            Damage(self, self:GetPosition(), prey, damage, 'Normal')
            self.Spent = true
            self:Kill()
            return
        end
        -- somebody else got it first: down again, and it hurts
        for k = 1, 11 do
            if self.Dead then return end
            local t = k / 11
            self:SetPosition({ bx + (x - bx) * t, by + (y - by) * t * t, bz + (z - bz) * t }, true)
            WaitTicks(1)
        end
        if self.Dead then return end
        self:SetPosition({ x, GetSurfaceHeight(x, z), z }, true)
        self:Calm()
        self:SetImmobile(false)
        self.NPBusy = false
    end,

    -- it is no longer on its way to anything
    Forget = function(self)
        local prey = self.Doomed
        self.Doomed = nil
        if prey and not Chthon.Gone(prey) then prey.NPDoom = math.max(0, (prey.NPDoom or 0) - self.Bite) end
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:Forget()
        if self.Spent then self.PlayDeathAnimation = false self:HideBone(0, true) end
        Creature.OnKilled(self, instigator, type, overkill)
    end,

    CreateWreckage = function(self, overkill)
        if not self.Spent then Creature.CreateWreckage(self, overkill) end
    end,
}

TypeClass = CHL0104
