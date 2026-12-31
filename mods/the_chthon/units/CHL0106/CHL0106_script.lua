local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Creature = Chthon.Creature

local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL

CHL0106 = ClassUnit(Creature) {
    GoreScale = 0.8,
    Weapons = { Quills = ClassWeapon(Chthon.Lob) {} },

    Abilities = {
        Bristle = {
            Use = function(self, a)
                if self.NPBusy then return false end
                self:ForkThread(self.Bristle, a)
            end,
            Auto = function(self, a)
                local p = self:GetPosition()
                if table.getn(Chthon.Around(self.Army, GROUND, p[1], p[3], a.radius * 0.8, 'Enemy')) >= a.crowd then return p[1], p[3] end
            end,
        },
    },

    -- all of them at once, in every direction
    Bristle = function(self, a)
        self.NPBusy = true
        self:Act('bristle', 1.1, 0.7)
        WaitSeconds(0.22)
        if self.Dead then return end
        self:PlayUnitSound('Burst')
        local gun, p = self:GetWeaponByLabel('Quills'), self:GetPosition()
        for k = 1, 14 do
            local quill, t = gun:CreateProjectileForWeapon('Muzzle'), k * 0.449
            if quill and not quill:BeenDestroyed() then
                quill.DamageData.DamageAmount = 0
                quill:SetBallisticAcceleration(-14)
                quill:SetVelocity(math.sin(t) * 13, 1.5, math.cos(t) * 13)
            end
        end
        for _, u in Chthon.Struck(self.Army, GROUND, p[1], p[3], a.radius) do Damage(self, p, u, a.damage * self.NPFury, 'Normal') end
        WaitSeconds(0.4)
        self.NPBusy = false
    end,
}

TypeClass = CHL0106
