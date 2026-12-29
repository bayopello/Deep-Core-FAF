local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')
local Data = import('/mods/nucleo_profundo_mod/lua/chdata.lua')
local Creature = Chthon.Creature

local VEIL = Data.Passive('chl0207', 'Veil')
local HERD = categories.MOBILE - categories.AIR - categories.EXPERIMENTAL - categories.UNTARGETABLE - categories.COMMAND

CHL0207 = ClassUnit(Creature) {
    GoreScale = 1.2,

    Abilities = {
        Fog = {
            Use = function(self, a)
                local p = self:GetPosition()
                self:PlayUnitSound('Puff')
                Chthon.Burst(self.Army, p, { 'veil', 'spores', 'mend_ring' }, 3)
                for _, u in Chthon.Around(self.Army, HERD, p[1], p[3], VEIL.radius, 'Ally') do
                    if not Chthon.Gone(u) and u:GetFractionComplete() == 1 then
                        Chthon.Veil(u, a.seconds, a.seconds)
                        CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'motes_emit.bp'):ScaleEmitter(0.8)
                    end
                end
            end,
            Auto = function(self, a)
                local p, n = self:GetPosition(), 0
                for _, u in Chthon.Around(self.Army, HERD, p[1], p[3], VEIL.radius, 'Ally') do
                    if not Chthon.Gone(u) and Chthon.Fights(u) then n = n + 1 end
                end
                if n >= a.fighting then return p[1], p[3] end
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self.Trash:Add(CreateAttachedEmitter(self, 'Grove', self.Army, Chthon.FX .. 'veil_emit.bp'))
        self.Trash:Add(CreateAttachedEmitter(self, 'Grove', self.Army, Chthon.FX .. 'motes_emit.bp'):ScaleEmitter(0.8))
        self:ForkThread(self.Shroud)
        self:ForkThread(Chthon.Shadow, 7)
    end,

    -- Hides what is around it for as long as it does not fight.
    Shroud = function(self)
        local beat = Random(0, 5)
        while not self.Dead do
            local p = self:GetPosition()
            for _, u in Chthon.Around(self.Army, HERD, p[1], p[3], VEIL.radius, 'Ally') do
                if not Chthon.Gone(u) and u:GetFractionComplete() == 1 then Chthon.Veil(u, 2.5) end
            end
            beat = beat + 1
            if math.mod(beat, 8) == 0 then self:PlayUnitSound('Puff') end
            WaitSeconds(1)
        end
    end,
}

TypeClass = CHL0207
