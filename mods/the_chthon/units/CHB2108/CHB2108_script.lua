-- A burrow. The worm goes in, travels under the ground, slowly and leaving a furrow that
-- everybody sees, and comes out beside its prey to fall on it. Only then can it be shot down.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Entity = import('/lua/sim/entity.lua').Entity
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

local TUNNEL = Data.Passive('chb2108', 'Tunnel')
local WORM = '/mods/the_chthon/projectiles/CHWorm/CHWorm_proj.bp'

CHB2108 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = { Worm = Arsenal.Silo },

    Launch = function(self, weapon, target, at)
        if not at then at = table.copy(target:GetPosition()) end
        self.NPLaunching = true
        Arsenal.Clip(self, 'fire', 1)
        self:PlayUnitSound('Dive')
        local p, damage = self:GetPosition(), weapon:GetDamageTable()
        local x, z = p[1], p[3]
        Chthon.Burst(self.Army, p, { 'rock', 'spit_dust', 'gore' }, 1.6)
        self:ForkThread(function(self)
            WaitSeconds(1.6)
            self.NPLaunching = nil
        end)
        local e = Entity({ Owner = self })
        ForkThread(Dig, e, self, self.Army, x, z, at[1], at[3], damage)
    end,
}

-- `e` is what is seen of it on the way. `mother` may be dead by the time it arrives.
function Dig(e, mother, army, x, z, gx, gz, damage)
    WaitSeconds(0.9)
    Warp(e, Vector(x, GetSurfaceHeight(x, z), z))
    for _, name in { 'furrow', 'furrow_dust' } do CreateEmitterAtEntity(e, army, Chthon.FX .. name .. '_emit.bp') end
    local dx, dz, beat = gx - x, gz - z, 0
    local d = math.sqrt(dx * dx + dz * dz)
    local ux, uz = dx / math.max(d, 0.1), dz / math.max(d, 0.1)
    local gone, last = 0, 0
    -- up to where it comes out, a few steps before
    while gone < d - TUNNEL.jump do
        gone = gone + TUNNEL.speed / 10
        local sway = math.sin(gone * 0.35) * 0.9
        local tx, tz = x + ux * gone - uz * sway, z + uz * gone + ux * sway
        Warp(e, Vector(tx, GetSurfaceHeight(tx, tz), tz))
        if gone - last > 1.5 then
            last = gone
            CreateDecal({ tx, GetSurfaceHeight(tx, tz), tz }, Random() * 6.28, '/mods/the_chthon/textures/ch_furrow.dds', '', 'Albedo', 3.4, 3.4, 220, 14, army, 0)
        end
        beat = beat + 1
        if math.mod(beat, 12) == 0 then
            Chthon.Cue(e, 'Worm_Dig')
            e:ShakeCamera(12, 0.35, 0, 0.5)
        end
        WaitTicks(1)
    end
    local ox, oz = gx - ux * math.min(d, TUNNEL.jump), gz - uz * math.min(d, TUNNEL.jump)
    local y = GetSurfaceHeight(ox, oz)
    Chthon.Burst(army, { ox, y, oz }, { 'rock', 'spit_dust', 'quake', 'gore' }, 2.4)
    Chthon.Cue(e, 'Worm_Dive')
    e:ShakeCamera(26, 1.2, 0, 0.5)
    local worm = e:CreateProjectile(WORM, 0, 0.6, 0, nil, nil, nil)
    if worm and not worm:BeenDestroyed() then
        local t, g = TUNNEL.air, 9
        worm.Launcher = not mother:BeenDestroyed() and mother or nil
        worm.NPOwner = worm.Launcher
        worm:PassMetaDamage(damage)
        worm:SetBallisticAcceleration(-g)
        worm:SetVelocity((gx - ox) / t, (GetSurfaceHeight(gx, gz) - y) / t + 0.5 * g * t, (gz - oz) / t)
    end
    WaitSeconds(3)
    e:Destroy()
end

TypeClass = CHB2108
