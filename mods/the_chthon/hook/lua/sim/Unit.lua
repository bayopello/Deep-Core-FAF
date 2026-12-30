
-- The cloud of a Spore Canopy takes the blows meant for what is under it (lua/cloud.lua).
do
    local ChthonOnDamage = Unit.OnDamage

    Unit.OnDamage = function(self, instigator, amount, vector, damageType)
        if self.NPCloud then
            amount = import('/mods/the_chthon/lua/cloud.lua').Absorb(self, instigator, amount, damageType)
            if amount <= 0 then return end
        end
        ChthonOnDamage(self, instigator, amount, vector, damageType)
    end
end
