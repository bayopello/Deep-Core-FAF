-- The Slinger: it throws a beast at every nuclear missile that comes near, and the beast eats it.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit
local Base = Hive.Grown(StructureUnit)

CHB4302 = ClassUnit(Base) {
    Weapons = { Biter = Arsenal.Silo },

    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:HideBone('Biter', true)
        self:ForkThread(self.Load)
    end,

    -- with one ready, it is there, in the sling
    Load = function(self)
        local there = false
        while not self.Dead do
            WaitTicks(5)
            local now = self:GetTacticalSiloAmmoCount() > 0 and not self.NPLaunching
            if now ~= there then
                there = now
                if now then self:ShowBone('Biter', true) else self:HideBone('Biter', true) end
            end
        end
    end,

    Launch = function(self, weapon, missile)
        local now = GetGameTimeSeconds()
        if not missile or missile:BeenDestroyed() or (missile.NPHunted or 0) > now then return false end
        missile.NPHunted = now + 7            -- one is enough
        self.NPLaunching = true
        self:ShowBone('Biter', true)
        Arsenal.Clip(self, 'fire', 1.3)
        self:ForkThread(function(self)
            WaitSeconds(0.28)
            if self.Dead then return end
            self:HideBone('Biter', true)
            self:PlayUnitSound('Throw')
            Chthon.Burst(self.Army, self:GetPosition('Muzzle'), { 'spit_dust', 'hatch' }, 1.4)
            local beast = weapon:CreateProjectileForWeapon('Muzzle')
            if beast and not beast:BeenDestroyed() then
                beast.NPOwner = self
                beast.OriginalTarget = missile
                if not missile:BeenDestroyed() then beast:SetNewTarget(missile) end
                beast:TrackTarget(true)
                local p, q = beast:GetPosition(), missile:BeenDestroyed() and beast:GetPosition() or missile:GetPosition()
                local d = math.max(1, VDist2(p[1], p[3], q[1], q[3]))
                beast:SetVelocity((q[1] - p[1]) / d * 9, 16, (q[3] - p[3]) / d * 9)
            end
            WaitSeconds(0.9)
            self.NPLaunching = nil
        end)
    end,
}

TypeClass = CHB4302
