-- What the creatures throw. The projectile's blueprint says what it leaves:
--   NPFx = { trail = { ... }, impact = { ... }, scale = 1 }, NPGround = { kind, radius, seconds, damage },
--   NPInfect = seconds, NPPetrify = doses, NPReach = radius of both, NPShake = { radius, force, seconds },
--   NPCloud = { radius, seconds, damage } of gnats, NPPush = true (moves light units).

local EmitterProjectile = import('/lua/sim/defaultprojectiles.lua').EmitterProjectile
local Chthon = import('/mods/the_chthon/lua/chthon.lua')

local STRUCK = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

Spit = ClassProjectile(EmitterProjectile) {
    FxTrails = {},
    FxImpactUnit = {}, FxImpactLand = {}, FxImpactProp = {}, FxImpactShield = {}, FxImpactWater = {}, FxImpactUnderWater = {}, FxImpactAirUnit = {}, FxImpactProjectile = {},

    OnCreate = function(self, inWater)
        EmitterProjectile.OnCreate(self, inWater)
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
        if self.NPLanded then self.NPLanded(p) end
        local shake = bp.NPShake
        if shake and not self:BeenDestroyed() then self:ShakeCamera(shake[1], shake[2], 0, shake[3]) end
        if bp.NPCloud then Chthon.Gnats(army, p, bp.NPCloud, self.NPOwner) end
        if self.NPPower and target and IsUnit(target) and EntityCategoryContains(categories.TECH1, target) then
            local from = self.NPFrom
            Chthon.Shove(target, from[1], from[3], self.NPPower, 0.2)
        end
        if kind ~= 'Shield' then
            local g = self.NPSeed
            if g == nil then g = bp.NPGround end      -- (false: this one leaves nothing)
            if g and Random() < (g.chance or 1) then Chthon.Ground(g.kind, p, army, g.radius, g.seconds, g.damage, self.NPOwner, g.grow, g.most) end
            if bp.NPInfect or bp.NPPetrify then
                for _, u in Chthon.Struck(army, STRUCK, p[1], p[3], bp.NPReach or 1.5) do
                    if bp.NPInfect then Chthon.Infect(u, army, bp.NPInfect, self.NPHarsh, self.NPLasts) end
                    for _ = 1, bp.NPPetrify or 0 do Chthon.Petrify(u, army) end
                end
            end
        end
        EmitterProjectile.OnImpact(self, kind, target)
    end,
}
