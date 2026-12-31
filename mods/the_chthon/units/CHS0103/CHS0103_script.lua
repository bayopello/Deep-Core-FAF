local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Swimmer = import('/mods/the_chthon/lua/sea.lua').Swimmer

local COLONY = Data.Passive('chs0103', 'Colony')
local KIN = categories.CHTHON * categories.NAVAL * categories.MOBILE

-- Reef mends reef: those that swim close to one of these get well.
CHS0103 = ClassUnit(Swimmer) {
    GoreScale = 1.2,
    Weapons = { Spit = ClassWeapon(Chthon.Lob) {} },

    OnStopBeingBuilt = function(self, builder, layer)
        Swimmer.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(self.Mend)
    end,

    Mend = function(self)
        while not self.Dead do
            WaitSeconds(2)
            local p, now = self:GetPosition(), GetGameTimeSeconds()
            for _, u in Chthon.Around(self.Army, KIN, p[1], p[3], COLONY.radius, 'Ally') do
                if u ~= self and not Chthon.Gone(u) and u:GetHealth() < u:GetMaxHealth() and (u.NPMended or 0) < now - 1.9 then
                    u.NPMended = now        -- two of them do not add up
                    u:AdjustHealth(self, math.min(COLONY.most, u:GetMaxHealth() * COLONY.share / 100) * 2)
                    CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'mend_emit.bp'):ScaleEmitter(0.5)
                end
            end
        end
    end,
}

TypeClass = CHS0103
