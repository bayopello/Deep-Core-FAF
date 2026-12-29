local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')
local Data = import('/mods/nucleo_profundo_mod/lua/chdata.lua')
local Creature = Chthon.Creature

local BURST = Data.Ability('chl0203', 'Burst')
local SHOT = Data.Passive('chl0203', 'Shot').share / 100

-- Its only weapon is itself.
local Fuse = ClassWeapon(Chthon.Strike) {
    OnFire = function(self)
        if self.unit.NPAuto.Burst then self.unit:Light() end
    end,
}

CHL0203 = ClassUnit(Creature) {
    Weapons = { Fuse = Fuse },

    Abilities = {
        Burst = {
            Use = function(self) self:Light() end,
        },
    },

    Light = function(self)
        if self.Lit or self.Dead then return end
        self.Lit = true
        self:PlayUnitSound('Fuse')
        self:Act('burst', 1)
        self:SetSpeedMult(1.5)
        self:ForkThread(function(self)
            WaitSeconds(BURST.fuse)
            self.Primed = true
            self:Kill()
        end)
    end,

    OnKilled = function(self, instigator, type, overkill)
        if not self.Burst and self:GetFractionComplete() == 1 then
            self.Burst = true
            self.PlayDeathAnimation = false
            self:HideBone(0, true)
            local w = self.Blueprint.Weapon[1]
            local p, army, share = self:GetPosition(), self.Army, self.Primed and 1 or SHOT
            self:PlayUnitSound('Burst')
            if self.Primed then            -- what it kills, it keeps
                for _, u in Chthon.Struck(army, categories.ALLUNITS, p[1], p[3], w.DamageRadius) do Chthon.Infect(u, army, BURST.infect) end
            end
            DamageArea(self, p, w.DamageRadius, w.Damage * share * self.NPFury, 'Normal', false, false)
            Chthon.Burst(army, p, { 'slag_flash', 'slag_splash', 'slag_drops', 'slag_ring', 'acid_splash', 'acid_drops' }, 1.3)
            Chthon.Ground('fungus', p, army, 3.6, self.Primed and BURST.fungus or 7, 14)
        end
        Creature.OnKilled(self, instigator, type, overkill)
    end,

    -- nothing is left of it
    CreateWreckage = function(self, overkill) end,
}

TypeClass = CHL0203
