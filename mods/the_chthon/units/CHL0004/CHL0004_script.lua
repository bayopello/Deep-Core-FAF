-- The Plague: two arms that are cannons. She does not kill you: she leaves you infected, and
-- the ground that she walks on becomes hers.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Mycelium = import('/mods/the_chthon/lua/mycelium.lua')
local Queens = import('/mods/the_chthon/lua/queen.lua')
local Form = Queens.Form

local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL
local TRAIL = Data.Passive('chl0004', 'Trail')

local Cannons = ClassWeapon(Queens.HandsFree(Chthon.Lob)) {
    Throw = function(self, bone, target, at, exact)
        local proj = Chthon.Lob.Throw(self, bone, target, at, exact)
        local e = self.unit.Virulent
        if proj and e then proj.NPHarsh, proj.NPLasts = e.NPHarsh, e.NPLasts end
        return proj
    end,
}

CHL0004 = ClassUnit(Form) {
    Weapons = {
        Cannons = Cannons,
        DeathWeapon = Queens.Queen.Weapons.DeathWeapon,
    },

    Abilities = {
        SporeRain = Queens.Queen.Abilities.SporeRain,
        Blight = {
            Use = function(self, a, x, z)
                if self.NPBusy or self.BuildingUnit or self.WorkItem then return false end
                self:Approach(a.range, function() return x, z end, function() self:Sow(a, x, z) end)
            end,
            Auto = function(self, a)
                local p = self:GetPosition()
                local seen = Chthon.Around(self.Army, GROUND, p[1], p[3], a.range, 'Enemy')
                for _, u in seen do
                    local q, n = u:GetPosition(), 0
                    for _, other in seen do
                        local r = other:GetPosition()
                        if VDist2Sq(q[1], q[3], r[1], r[3]) < 30 then n = n + 1 end
                    end
                    if n >= a.crowd then return q[1], q[3] end
                end
            end,
        },
    },

    Improve = {
        Elder = Form.Elder,
        Barrels = function(self, e) self:Sharpen('Cannons', e) end,
        Virulence = function(self, e) self.Virulent = e end,
        Miasma = function(self, e)
            CreateAttachedEmitter(self, 'Torso', self.Army, Chthon.FX .. 'spores_emit.bp'):ScaleEmitter(e.NPRadius / 3.4)
            CreateAttachedEmitter(self, 'Torso', self.Army, Chthon.FX .. 'motes_emit.bp'):ScaleEmitter(e.NPRadius / 3)
            self:ForkThread(self.Reek, e)
        end,
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Form.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(self.Creep)
    end,

    -- the ground grows wherever she goes
    Creep = function(self)
        local last
        while not self.Dead do
            local p = self:GetPosition()
            if not last or VDist2(last[1], last[2], p[1], p[3]) > TRAIL.radius * 0.8 then
                last = { p[1], p[3] }
                Mycelium.Spread(self.Army, p[1], p[3], TRAIL.radius, { seconds = TRAIL.seconds })
            end
            WaitSeconds(1)
        end
    end,

    -- a volley that falls all over the place
    Sow = function(self, a, x, z)
        self:Act('fire', 1, 1)
        self:ForkThread(function(self)
            local w = self:GetWeaponByLabel('Cannons')
            Mycelium.Spread(self.Army, x, z, a.radius, { seconds = a.seconds })
            for k = 1, a.shells do
                if self.Dead then return end
                local b, r = k * 2.4, a.radius * 0.8 * math.sqrt((k - 0.5) / a.shells)
                local proj = w:Throw(math.mod(k, 2) == 0 and 'Muzzle_L' or 'Muzzle_R', nil, { x + math.cos(b) * r, GetSurfaceHeight(x, z), z + math.sin(b) * r }, true)
                if proj then proj.NPSeed = { kind = 'fungus', radius = 3, seconds = a.seconds, damage = a.damage } end
                if w.Blueprint.Audio.Fire and math.mod(k, 2) == 0 then w:PlaySound(w.Blueprint.Audio.Fire) end
                WaitTicks(2)
            end
        end)
    end,

    Reek = function(self, e)
        while not self.Dead do
            WaitSeconds(1)
            local p = self:GetPosition()
            for _, u in Chthon.Struck(self.Army, GROUND, p[1], p[3], e.NPRadius) do
                Chthon.Infect(u, self.Army, e.NPInfect, self.Virulent and self.Virulent.NPHarsh, self.Virulent and self.Virulent.NPLasts)
                Damage(self, p, u, e.NPDamage, 'Normal')
            end
        end
    end,
}

TypeClass = CHL0004
