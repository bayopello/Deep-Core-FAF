local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Weapon = import('/lua/sim/weapon.lua').Weapon
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Swimmer = import('/mods/the_chthon/lua/sea.lua').Swimmer

local STORM = Data.Passive('chs0202', 'Storm')
local PLANES = categories.AIR * categories.MOBILE - categories.UNTARGETABLE
local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

local function lightning(prey, jumps)
    return ClassWeapon(Weapon) {
        OnFire = function(self)
            local unit, target = self.unit, self:GetCurrentTarget()
            if unit.Dead or unit.NPBusy or not target then return end
            if target.GetSource then target = target:GetSource() end
            if Chthon.Gone(target) or not IsUnit(target) then return end
            unit:PlayUnitSound('Bolt')
            Arsenal.Lightning(unit, 'Muzzle', target, Chthon.Strength(self), prey, jumps)
        end,
    }
end

CHS0202 = ClassUnit(Swimmer) {
    GoreScale = 2,
    Weapons = {
        Storm = lightning(PLANES, STORM.jumps),
        Arc = lightning(GROUND, 1),
        -- it burns missiles in the air
        Zap = ClassWeapon(Weapon) {
            OnFire = function(self)
                local unit, prey = self.unit, self:GetCurrentTarget()
                if unit.Dead or not prey or prey:BeenDestroyed() or IsUnit(prey) or prey.NPCaught then return end
                prey.NPCaught = true
                local p = table.copy(prey:GetPosition())
                AttachBeamEntityToEntity(unit, 'Muzzle', prey, -1, unit.Army, Chthon.FX .. 'bolt_beam.bp')
                unit:PlayUnitSound('Bolt')
                Chthon.Burst(unit.Army, p, { 'spark', 'slag_flash' }, 1)
                ForkThread(function()
                    WaitTicks(2)
                    if not prey:BeenDestroyed() then prey:Destroy() end
                end)
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Swimmer.OnStopBeingBuilt(self, builder, layer)
        self.Trash:Add(CreateAttachedEmitter(self, 'Muzzle', self.Army, Chthon.FX .. 'static_emit.bp'):ScaleEmitter(1.6))
    end,
}

TypeClass = CHS0202
