local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit
local Weapon = import('/lua/sim/weapon.lua').Weapon

local CATCH = Data.Passive('chb4201', 'Catch')

-- It is an arm: when a missile comes close enough it reaches out, and there is no missile.
local Lash = ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, missile = self.unit, self:GetCurrentTarget()
        if unit.Dead or not missile or missile:BeenDestroyed() or missile.NPCaught then return end
        missile.NPCaught = true
        unit:Reach()
        if self.Blueprint.Audio.Fire then self:PlaySound(self.Blueprint.Audio.Fire) end
        unit:ForkThread(function(unit)
            WaitTicks(3)
            if missile:BeenDestroyed() then return end
            local p = missile:GetPosition()
            Chthon.Burst(unit.Army, p, { 'slag_flash', 'slag_drops', 'gore_drops' }, 0.9)
            AttachBeamEntityToEntity(unit, 'Arm3', missile, -1, unit.Army, '/mods/the_chthon/effects/ch_tongue_beam.bp')
            WaitTicks(2)
            if not missile:BeenDestroyed() then missile:Destroy() end
            unit.Brain:GiveResource('MASS', CATCH.mass)
            Chthon.Burst(unit.Army, unit:GetPosition(), { 'slag_drops', 'hatch' }, 0.8)
        end)
    end,
}

CHB4201 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = { Lash = Lash },

    Reach = function(self)
        if self.Reaching then self.Reaching:Destroy() end
        self.Reaching = CreateAnimator(self)
        self.Reaching:SetPrecedence(20)
        self.Reaching:PlayAnim('/mods/the_chthon/units/CHB4201/CHB4201_alash.sca', false):SetRate(1.6)
        self.Trash:Add(self.Reaching)
    end,
}

TypeClass = CHB4201
