-- The nuclear missile of the Chthon. It does less than the others when it lands, and then it
-- stays: the land under it is infected and theirs for minutes, and creatures come out of it.
-- What belongs to whoever threw it is not hurt.

local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Mycelium = import('/mods/the_chthon/lua/mycelium.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local NukeProjectile = import('/lua/sim/defaultprojectiles.lua').NukeProjectile
local NullShell = import('/lua/sim/projectiles/nullprojectile.lua').NullShell
local Entity = import('/lua/sim/entity.lua').Entity

local FX = Chthon.FX
local PLAGUE = Data.Passive('chb2305', 'Plague')
local HOST = categories.ALLUNITS - categories.UNTARGETABLE - categories.WALL

Spore = ClassProjectile(NukeProjectile) {
    InitialEffects = { FX .. 'spore_puff_emit.bp' },
    LaunchEffects = { FX .. 'spore_tail_emit.bp' },
    ThrustEffects = { FX .. 'spore_tail_emit.bp', FX .. 'motes_emit.bp' },
    FxImpactUnit = {}, FxImpactLand = {}, FxImpactProp = {}, FxImpactShield = {}, FxImpactWater = {}, FxImpactUnderWater = {}, FxImpactProjectile = {},

    OnCreate = function(self)
        NukeProjectile.OnCreate(self)
        self:LauncherCallbacks()
    end,

    OnImpact = function(self, kind, target)
        local biter = target and target.Blueprint and target.Blueprint.CategoriesHash and target.Blueprint.CategoriesHash['ANTIMISSILE']
        local p, army, owner = table.copy(self:GetPosition()), self.Army, self.Launcher
        self.InnerRing, self.OuterRing = nil, nil          -- (what the game would do to everybody)
        if not biter and not self.NPDone then
            self.NPDone = true
            if owner and owner:BeenDestroyed() then owner = nil end
            Bloom(p, army, owner)
        end
        NullShell.OnImpact(self, kind, target)
    end,
}

function Bloom(p, army, owner)
    local x, z = p[1], p[3]
    local y = GetSurfaceHeight(x, z)
    p = Vector(x, y, z)
    local e = Entity()
    e.Army = army
    Warp(e, p)
    for name, k in { spore_dome = 1, spore_wave = 1, spore_column = 1, spore_rain = 1 } do CreateEmitterAtEntity(e, army, FX .. name .. '_emit.bp'):ScaleEmitter(k) end
    Chthon.Burst(army, p, { 'acid_flash', 'slag_flash', 'quake', 'acid_ring' }, 12)
    e:ShakeCamera(120, 8, 0, 4)
    CreateLightParticle(e, -1, army, 60, 14, 'glow_02', 'ramp_ser_08')
    Chthon.Cue(e, 'Spore_Hit')
    -- the blow
    DamageArea(owner or e, p, PLAGUE.radius, PLAGUE.damage, 'Nuke', false, false)
    DamageArea(owner or e, p, PLAGUE.radius + 8, PLAGUE.edge, 'Nuke', false, false)
    -- whatever is alive falls ill, and badly
    for _, u in Chthon.Struck(army, HOST, x, z, PLAGUE.radius + 8) do Chthon.Infect(u, army, PLAGUE.infect, PLAGUE.harsh, PLAGUE.lasts) end
    -- the land is theirs
    Mycelium.Spread(army, x, z, PLAGUE.radius + 6, { seconds = PLAGUE.seconds + 60 })
    ForkThread(function()
        local turn = Random() * 6.28
        for k = 0, 6 do
            local a, r = turn + k * 1.047, k == 0 and 0 or PLAGUE.radius * 0.62
            Chthon.Ground('blight', { x + math.cos(a) * r, y, z + math.sin(a) * r }, army, 13, PLAGUE.seconds, PLAGUE.burn, owner)
            WaitTicks(3)
        end
        WaitSeconds(3)
        for k, what in ipairs(PLAGUE.young) do
            local a, r = turn + k * 2.4, 4 + 2.2 * k
            local hx, hz = x + math.cos(a) * r, z + math.sin(a) * r
            if Chthon.Open(hx, hz) then Chthon.Fleeting(Chthon.Hatch(what, army, hx, hz), PLAGUE.life) end
            WaitTicks(4)
        end
        WaitSeconds(10)
        e:Destroy()
    end)
end
