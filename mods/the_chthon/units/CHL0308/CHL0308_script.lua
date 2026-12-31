local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Weapon = import('/lua/sim/weapon.lua').Weapon
local Creature = Chthon.Creature

local STORM = Data.Passive('chl0308', 'Storm')
local PLANES = categories.AIR * categories.MOBILE - categories.UNTARGETABLE
local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

local function lightning(prey, jumps)
    return ClassWeapon(Weapon) {
        OnFire = function(self)
            local unit, target = self.unit, self:GetCurrentTarget()
            if unit.Dead or unit.NPBusy or not target then return end
            if target.GetSource then target = target:GetSource() end
            if Chthon.Gone(target) or not IsUnit(target) then return end
            unit:Act('fire', 1.2, 0.5)
            unit:PlayUnitSound('Bolt')
            Arsenal.Lightning(unit, 'Muzzle', target, Chthon.Strength(self), prey, jumps)
        end,
    }
end

CHL0308 = ClassUnit(Creature) {
    GoreScale = 1.2,
    Weapons = {
        Rods = ClassWeapon(Chthon.Lob) {},
        Storm = lightning(PLANES, STORM.jumps),
        Arc = lightning(GROUND, 2),
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self.Trash:Add(CreateAttachedEmitter(self, 'Muzzle', self.Army, Chthon.FX .. 'static_emit.bp'))
    end,
}

TypeClass = CHL0308
