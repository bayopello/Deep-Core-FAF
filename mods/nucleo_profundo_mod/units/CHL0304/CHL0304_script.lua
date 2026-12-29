local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')

local CROWD = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

CHL0304 = ClassUnit(Chthon.Creature) {
    GoreScale = 1.5,
    Weapons = { Kilns = ClassWeapon(Chthon.Lob) {} },

    Abilities = {
        Seed = {
            Use = function(self, a, x, z)
                if self.NPBusy then return false end
                local p = self:GetPosition()
                if VDist2(p[1], p[3], x, z) > a.range then
                    self:Approach(a.range * 0.95, function() return x, z end, function() self:Use('Seed', x, z) end)
                    return false
                end
                self:ForkThread(self.Sow, a, x, z)
            end,
            -- where most of them stand around what it is shooting at
            Auto = function(self, a)
                if not Chthon.Free(self) then return end
                local target = self:GetWeaponByLabel('Kilns'):GetCurrentTarget()
                if not target or Chthon.Gone(target) or not target.GetPosition then return end
                local q = target:GetPosition()
                if table.getn(Chthon.Around(self.Army, CROWD, q[1], q[3], a.radius, 'Enemy')) >= a.crowd then return q[1], q[3], target end
            end,
        },
    },

    -- the three mortars at once: two shells to blind them and one that is all spores
    Sow = function(self, a, x, z)
        local kilns = self:GetWeaponByLabel('Kilns')
        self.NPBusy = true
        self:Act('fire', 1, 1.3)
        WaitSeconds(0.2)
        for k, bone in ipairs(kilns.Blueprint.NPBones) do
            if self.Dead then return end
            local shell = kilns:Throw(bone, nil, { x, GetSurfaceHeight(x, z), z }, k == 1)
            if shell then shell.NPSeed = k == 1 and { kind = 'fungus', radius = a.radius, seconds = a.seconds, damage = a.damage } or false end
            if kilns.Blueprint.Audio.Fire then kilns:PlaySound(kilns.Blueprint.Audio.Fire) end
            WaitSeconds(0.2)
        end
        WaitSeconds(0.6)
        self.NPBusy = false
    end,
}

TypeClass = CHL0304
