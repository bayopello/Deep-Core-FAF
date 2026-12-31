local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Creature = Chthon.Creature

local HIDE = Data.Passive('chl0307', 'Low')
local PREY = categories.MOBILE - categories.AIR - categories.UNTARGETABLE

-- What the needle does when it hits: Needle, in lua/arsenal.lua.
local Rifle = ClassWeapon(Chthon.Lob) {
    OnFire = function(self)
        local unit = self.unit
        if unit.NPBusy or unit.Dead then return end
        if not unit.Low then return Chthon.Lob.OnFire(self) end
        -- lying down it shoots without getting up
        unit:Reveal()
        self:Throw('Muzzle', self:GetCurrentTarget(), self:GetCurrentTargetPos())
        if self.Blueprint.Audio.Fire then self:PlaySound(self.Blueprint.Audio.Fire) end
    end,
}

CHL0307 = ClassUnit(Creature) {
    GoreScale = 0.8,
    Weapons = { Needle = Rifle },

    Abilities = {
        Dart = {
            Use = function(self, a, x, z, target)
                if self.NPBusy or Chthon.Gone(target) or not EntityCategoryContains(PREY, target) then return false end
                local p, q = self:GetPosition(), target:GetPosition()
                if VDist2(p[1], p[3], q[1], q[3]) > a.range then
                    self:Approach(a.range * 0.96, function()
                        if Chthon.Gone(target) then return end
                        local q = target:GetPosition()
                        return q[1], q[3]
                    end, function() self:Use('Dart', x, z, target) end)
                    return false
                end
                self:ForkThread(self.Aim, a, target)
            end,
            -- the one that is worth most, of those that can be seen
            Auto = function(self, a)
                if not Chthon.Free(self) then return end
                local p, best, most = self:GetPosition(), nil, a.worth
                for _, u in Chthon.Around(self.Army, PREY, p[1], p[3], a.range, 'Enemy') do
                    local blip = not Chthon.Gone(u) and u:GetBlip(self.Army)
                    local worth = blip and blip:IsSeenNow(self.Army) and u.Blueprint.Economy.BuildCostMass or 0
                    if worth > most then best, most = u, worth end
                end
                if best then
                    local q = best:GetPosition()
                    return q[1], q[3], best
                end
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self:InitIntel(self.Army, 'Cloak')
        self:DisableIntel('Cloak')
        self:ForkThread(self.Lie)
    end,

    -- It takes aim, holding still, and what it hits cannot move for a while.
    Aim = function(self, a, target)
        self.NPBusy = true
        self:SetImmobile(true)
        local p, q = self:GetPosition(), target:GetPosition()
        self:SetOrientation(import('/lua/utilities.lua').QuatFromXZDirection(q[1] - p[1], q[3] - p[3]), true)
        for k = 1, 4 do
            if self.Dead then return end
            if Chthon.Gone(target) then break end
            AttachBeamEntityToEntity(self, 'Muzzle', target, -1, self.Army, Chthon.FX .. 'aim_beam.bp')
            WaitTicks(3)
        end
        if not self.Dead and not Chthon.Gone(target) then
            self:Reveal()
            if not self.Low then self:Act('fire', 1, 0.85) end
            local gun = self:GetWeaponByLabel('Needle')
            local dart = gun:Throw('Muzzle', target, nil, true)
            if dart then
                dart.DamageData.DamageAmount = a.damage * self.NPFury
                dart.NPPin = a.seconds
                dart:SetDrawScale(0.24)
            end
            if gun.Blueprint.Audio.Fire then gun:PlaySound(gun.Blueprint.Audio.Fire) end
        end
        WaitSeconds(0.6)
        self:SetImmobile(false)
        self.NPBusy = false
    end,

    -- Standing still for a while it lies down: it reaches further, and nobody sees it but
    -- for a moment after each shot.
    Lie = function(self)
        local still, gun = 0, self:GetWeaponByLabel('Needle')
        while not self.Dead do
            WaitTicks(5)
            if self:IsMoving() or self:IsStunned() then
                still = 0
                if self.Low then
                    self.Low = nil
                    gun:ChangeMaxRadius(gun.Blueprint.MaxRadius)
                    self:Vanish(false)
                    self:Calm()
                end
            elseif not self.Low and not self.NPBusy then
                still = still + 0.5
                if still >= HIDE.patience then
                    self.Low, self.Seen = true, 0
                    gun:ChangeMaxRadius(gun.Blueprint.MaxRadius + HIDE.more)
                    self:PlayUnitSound('Hide')
                    self:Act('hide', 1)
                end
            end
            if self.Low then self:Vanish(GetGameTimeSeconds() > self.Seen) end
        end
    end,

    Reveal = function(self)
        self.Seen = GetGameTimeSeconds() + HIDE.seconds
        self:Vanish(false)
    end,

    Vanish = function(self, on)
        if on == (self.Unseen or false) then return end
        self.Unseen = on
        if on then self:EnableIntel('Cloak') else self:DisableIntel('Cloak') end
    end,
}

TypeClass = CHL0307
