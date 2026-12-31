local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Diver = import('/mods/the_chthon/lua/sea.lua').Diver
local Entity = import('/lua/sim/entity.lua').Entity

-- Three seeds on its back, and a nest of worms in its belly. It has to come up to use them.
CHS0304 = ClassUnit(Diver) {
    GoreScale = 3,
    Weapons = { Spore = Arsenal.Silo, Worm = Arsenal.Silo },

    OnStopBeingBuilt = function(self, builder, layer)
        Diver.OnStopBeingBuilt(self, builder, layer)
        for k = 1, 3 do self:HideBone('Seed' .. k, true) end
        self:ForkThread(self.Ripen)
    end,

    -- as many seeds are seen as there are
    Ripen = function(self)
        local there = 0
        while not self.Dead do
            WaitSeconds(1)
            local now = math.min(3, self:GetNukeSiloAmmoCount())
            if now ~= there and not self.NPLaunching then
                there = now
                for k = 1, 3 do
                    if k <= now then self:ShowBone('Seed' .. k, true) else self:HideBone('Seed' .. k, true) end
                end
            end
        end
    end,

    Launch = function(self, weapon, target, at)
        if weapon.Blueprint.NukeWeapon then
            Arsenal.Germinate(self, weapon, target, at, 'Seed1', 'Seed1')
            return
        end
        if not at then at = table.copy(target:GetPosition()) end
        self.NPLaunching = true
        self:PlayUnitSound('Dive')
        local p, damage = self:GetPosition(), weapon:GetDamageTable()
        Chthon.Burst(self.Army, p, { 'splash', 'foam', 'gore' }, 1.6)
        self:ForkThread(function(self)
            WaitSeconds(1.6)
            self.NPLaunching = nil
        end)
        ForkThread(import('/mods/the_chthon/units/CHB2108/CHB2108_script.lua').Dig, Entity({ Owner = self }), self, self.Army, p[1], p[3], at[1], at[3], damage)
    end,
}

TypeClass = CHS0304
