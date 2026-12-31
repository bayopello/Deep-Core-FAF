local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Weapon = import('/lua/sim/weapon.lua').Weapon
local Swimmer = import('/mods/the_chthon/lua/sea.lua').Swimmer

local PLANES = categories.AIR * categories.MOBILE - categories.UNTARGETABLE

-- A small bell: one discharge, one plane.
CHS0102 = ClassUnit(Swimmer) {
    Weapons = {
        Storm = ClassWeapon(Weapon) {
            OnFire = function(self)
                local unit, target = self.unit, self:GetCurrentTarget()
                if unit.Dead or not target then return end
                if target.GetSource then target = target:GetSource() end
                if Chthon.Gone(target) or not IsUnit(target) then return end
                unit:PlayUnitSound('Bolt')
                Arsenal.Lightning(unit, 'Muzzle', target, Chthon.Strength(self), PLANES, 0)
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Swimmer.OnStopBeingBuilt(self, builder, layer)
        self.Trash:Add(CreateAttachedEmitter(self, 'Muzzle', self.Army, Chthon.FX .. 'static_emit.bp'):ScaleEmitter(0.7))
    end,
}

TypeClass = CHS0102
