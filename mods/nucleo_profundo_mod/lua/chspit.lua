-- What the creatures throw. The projectile's blueprint says what it leaves:
--   NPFx = { trail = { ... }, impact = { ... }, scale = 1 }, NPGround = { kind, radius, seconds, damage },
--   NPInfect = seconds, NPPetrify = doses, NPReach = radius of both.

local EmitterProjectile = import('/lua/sim/defaultprojectiles.lua').EmitterProjectile
local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')

local STRUCK = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

Spit = ClassProjectile(EmitterProjectile) {
    FxTrails = {},
    FxImpactUnit = {}, FxImpactLand = {}, FxImpactProp = {}, FxImpactShield = {}, FxImpactWater = {}, FxImpactUnderWater = {}, FxImpactAirUnit = {}, FxImpactProjectile = {},

    OnCreate = function(self)
        EmitterProjectile.OnCreate(self)
        local fx = self.Blueprint.NPFx
        for _, name in fx.trail do
            CreateEmitterOnEntity(self, self.Army, Chthon.FX .. name .. '_emit.bp'):ScaleEmitter(fx.scale or 1)
        end
        if fx.tail then CreateTrail(self, -1, self.Army, Chthon.FX .. fx.tail .. '_trail.bp') end
    end,

    OnImpact = function(self, kind, target)
        local bp, army, p = self.Blueprint, self.Army, self:GetPosition()
        local fx = bp.NPFx
        Chthon.Burst(army, p, fx.impact, fx.scale or 1)
        if bp.Audio.Impact then self:PlaySound(bp.Audio.Impact) end
        if kind ~= 'Shield' then
            local g = self.NPSeed
            if g == nil then g = bp.NPGround end      -- (false: this one leaves nothing)
            if g and Random() < (g.chance or 1) then Chthon.Ground(g.kind, p, army, g.radius, g.seconds, g.damage, self.NPOwner) end
            if bp.NPInfect or bp.NPPetrify then
                for _, u in Chthon.Struck(army, STRUCK, p[1], p[3], bp.NPReach or 1.5) do
                    if bp.NPInfect then Chthon.Infect(u, army, bp.NPInfect) end
                    for _ = 1, bp.NPPetrify or 0 do Chthon.Petrify(u, army) end
                end
            end
        end
        EmitterProjectile.OnImpact(self, kind, target)
    end,
}
