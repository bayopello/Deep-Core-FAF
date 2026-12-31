local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')
local Swimmer = Sea.Swimmer

local HULL = categories.NAVAL * categories.MOBILE - categories.EXPERIMENTAL - categories.UNTARGETABLE

-- It wants to be close: it takes hold of a ship, chews it, and lays its eggs around.
CHS0305 = ClassUnit(Swimmer) {
    GoreScale = 3.5,
    Weapons = {
        Roe = ClassWeapon(Sea.Roes) {},
        Eels = ClassWeapon(Sea.Eels) {},
        Snap = Sea.Snapper(),
    },

    Abilities = {
        Grip = {
            Use = function(self, a, x, z, target)
                if self.NPPrey or Chthon.Gone(target) or target.NPHeld or not EntityCategoryContains(HULL, target) then return false end
                local p, q = self:GetPosition(), target:GetPosition()
                if VDist2(p[1], p[3], q[1], q[3]) > a.range + (target.Blueprint.SizeZ or 2) * 0.4 then
                    self:Approach(a.range, function()
                        if Chthon.Gone(target) then return end
                        local q = target:GetPosition()
                        return q[1], q[3]
                    end, function() self:Use('Grip', x, z, target) end)
                    return false
                end
                self:ForkThread(self.Squeeze, a, target)
            end,
            Auto = function(self, a)
                if self.NPPrey or not Chthon.Free(self) then return end
                local p, best, most = self:GetPosition(), nil, 200
                for _, u in Chthon.Around(self.Army, HULL, p[1], p[3], a.range + 3, 'Enemy') do
                    local worth = not Chthon.Gone(u) and not u.NPHeld and u.Blueprint.Economy.BuildCostMass or 0
                    if worth > most then best, most = u, worth end
                end
                if best then
                    local q = best:GetPosition()
                    return q[1], q[3], best
                end
            end,
        },
        Spawn = {
            Use = function(self, a)
                self:PlayUnitSound('Spawn')
                self:ForkThread(function(self) self:GetWeaponByLabel('Roe'):Ring('Muzzle', a.eggs, a.near, a.far) end)
            end,
            Auto = function(self, a)
                if self:GetFireState() == 1 then return end
                local p = self:GetPosition()
                if Chthon.Struck(self.Army, HULL + categories.NAVAL * categories.EXPERIMENTAL, p[1], p[3], a.far + 1)[1] then return p[1], p[3] end
            end,
        },
    },

    Squeeze = function(self, a, prey)
        self.NPPrey, prey.NPHeld = prey, self
        self:Act('grab', 1, nil, true)
        self:PlayUnitSound('Grip')
        Arsenal.Drag(prey, 0.5)
        prey:SetImmobile(true)
        local till, beat = GetGameTimeSeconds() + a.seconds, 0
        while not self.Dead and not Chthon.Gone(prey) and GetGameTimeSeconds() < till do
            beat = beat + 1
            -- to the mouth, little by little
            local p, q, h = self:GetPosition(), prey:GetPosition(), self:GetHeading()
            local gx, gz = p[1] + math.sin(h) * a.mouth, p[3] + math.cos(h) * a.mouth
            local d = VDist2(q[1], q[3], gx, gz)
            if d > a.range + 8 then break end
            if d > 0.3 then
                local v = math.min(d, 0.45) / d
                local nx, nz = q[1] + (gx - q[1]) * v, q[3] + (gz - q[3]) * v
                if Chthon.Deep(nx, nz) then prey:SetPosition({ nx, q[2], nz }, true) end
            end
            if math.mod(beat, 5) == 0 then
                Damage(self, p, prey, a.chew * 0.5, 'Normal')
                if math.mod(beat, 10) == 0 then
                    prey:SetStunned(1.2)
                    self:PlayUnitSound('Chew')
                    Chthon.Burst(self.Army, q, { 'gore', 'gore_drops', 'foam', 'slag_drops' }, 1.4)
                end
            end
            WaitTicks(1)
        end
        self.NPPrey = nil
        if not self.Dead then self:Calm() end
        self:LetGo(prey)
    end,

    LetGo = function(self, prey)
        if Chthon.Gone(prey) or not prey.NPHeld then return end
        prey.NPHeld = nil
        prey:SetImmobile(false)
        Arsenal.Drag(prey, -0.5)
    end,

    OnKilled = function(self, instigator, type, overkill)
        if self.NPPrey then self:LetGo(self.NPPrey) end
        Swimmer.OnKilled(self, instigator, type, overkill)
    end,
}

TypeClass = CHS0305
