local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')
local Data = import('/mods/nucleo_profundo_mod/lua/chdata.lua')
local Creature = Chthon.Creature

local FIELD = Data.Passive('chl0206', 'Field')
local PATIENTS = categories.MOBILE + categories.STRUCTURE - categories.WALL - categories.UNTARGETABLE

CHL0206 = ClassUnit(Creature) {
    Abilities = {
        Bloom = {
            Use = function(self, a)
                local p = self:GetPosition()
                self:Act('mend', 1, 1)
                self:PlayUnitSound('Mend')
                Chthon.Burst(self.Army, p, { 'mend_ring', 'spores', 'hatch' }, 2)
                for _, u in Chthon.Around(self.Army, PATIENTS, p[1], p[3], a.radius, 'Ally') do
                    if not Chthon.Gone(u) and u:GetFractionComplete() == 1 then
                        Chthon.Cure(u)
                        u:AdjustHealth(self, u:GetMaxHealth() * a.heal / 100)
                        CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'mend_emit.bp'):ScaleEmitter(1.6)
                    end
                end
            end,
            Auto = function(self, a)
                local p, n = self:GetPosition(), 0
                for _, u in Chthon.Around(self.Army, PATIENTS, p[1], p[3], a.radius, 'Ally') do
                    if not Chthon.Gone(u) and u:GetFractionComplete() == 1 and u:GetHealth() < u:GetMaxHealth() * 0.5 then n = n + 1 end
                end
                if n >= a.hurt then return p[1], p[3] end
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(self.Mend)
        self:ForkThread(Chthon.Shadow, 9)
    end,

    -- Heals everything of its own side around it, allies' units too. Two of them
    -- don't heal the same unit twice.
    Mend = function(self)
        local beat = Random(0, 3)
        while not self.Dead do
            WaitSeconds(1)
            local p, now, busy = self:GetPosition(), GetGameTimeSeconds(), false
            for _, u in Chthon.Around(self.Army, PATIENTS, p[1], p[3], FIELD.radius, 'Ally') do
                if not Chthon.Gone(u) and u ~= self and (u.NPMended or 0) < now - 0.9 and u:GetFractionComplete() == 1 then
                    local full = u:GetMaxHealth()
                    if u:GetHealth() < full * 0.998 then
                        u.NPMended = now
                        u:AdjustHealth(self, math.min(FIELD.most, full * FIELD.share / 100 + FIELD.plus))
                        busy = true
                        if math.mod(beat, 2) == 0 then CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'mend_emit.bp') end
                    end
                end
            end
            beat = beat + 1
            if busy and math.mod(beat, 4) == 0 then
                self:Act('mend', 1, 1)
                self:PlayUnitSound('Mend')
                CreateEmitterAtEntity(self, self.Army, Chthon.FX .. 'mend_ring_emit.bp')
            end
        end
    end,
}

TypeClass = CHL0206
