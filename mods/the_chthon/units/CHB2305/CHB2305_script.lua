-- The Great Spore: its leaves open and the seed goes. What it does where it lands is in
-- lua/greatspore.lua.
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit
local Base = Hive.Grown(StructureUnit)

CHB2305 = ClassUnit(Base) {
    Weapons = { Spore = Arsenal.Silo },

    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:HideBone('Seed', true)
        self:ForkThread(self.Ripen)
    end,

    -- the seed is there when there is one
    Ripen = function(self)
        local there = false
        while not self.Dead do
            WaitSeconds(1)
            local now = self:GetNukeSiloAmmoCount() > 0 and not self.NPLaunching
            if now ~= there then
                there = now
                if now then self:ShowBone('Seed', true) else self:HideBone('Seed', true) end
            end
        end
    end,

    Launch = function(self, weapon, target, at)
        Arsenal.Germinate(self, weapon, target, at, 'Muzzle', 'Seed', function(self) Arsenal.Clip(self, 'fire', 1) end)
    end,
}

TypeClass = CHB2305
