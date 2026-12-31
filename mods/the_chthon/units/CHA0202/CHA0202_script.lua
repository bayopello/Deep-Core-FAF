local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Weapon = import('/lua/sim/weapon.lua').Weapon
local Flyer = import('/mods/the_chthon/lua/sky.lua').Flyer

local RAKE = Data.Passive('cha0202', 'Rake')

-- It comes down to the ground, bites on its way past, and goes up again.
local Rake = ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, target = self.unit, self:GetCurrentTarget()
        if unit.Dead or unit.NPLow or not target then return end
        if target.GetSource then target = target:GetSource() end
        if Chthon.Gone(target) then return end
        unit.NPLow = true
        unit:SetElevation(2.5)
        unit:ForkThread(function(unit)
            local bitten
            for _ = 1, 45 do
                WaitTicks(1)
                if unit.Dead then return end
                if Chthon.Gone(target) then break end
                local p, q = unit:GetPosition(), target:GetPosition()
                if VDist2(p[1], p[3], q[1], q[3]) < 2 + math.max(target.Blueprint.SizeX or 1, target.Blueprint.SizeZ or 1) * 0.5 and p[2] - q[2] < 6.5 then
                    unit:Act('bite', 1.4, 0.4)
                    if self.Blueprint.Audio.Fire then self:PlaySound(self.Blueprint.Audio.Fire) end
                    Damage(unit, p, target, Chthon.Strength(self), 'Normal')
                    CreateEmitterAtEntity(target, unit.Army, Chthon.FX .. 'gore_drops_emit.bp'):ScaleEmitter(0.7)
                    unit:AdjustHealth(unit, RAKE.heal)
                    break
                end
            end
            unit:SetElevation(unit.Blueprint.Physics.Elevation)
            WaitSeconds(1)
            unit.NPLow = nil
        end)
    end,
}

CHA0202 = ClassUnit(Flyer) {
    Weapons = { Quills = ClassWeapon(Chthon.Lob) {}, Rake = Rake },
}

TypeClass = CHA0202
