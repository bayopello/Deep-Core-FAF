local Chthon = import('/mods/nucleo_profundo_mod/lua/chthon.lua')
local Strike = Chthon.Strike

local STONE = categories.MOBILE - categories.AIR - categories.EXPERIMENTAL - categories.UNTARGETABLE

-- What it bites is infected, and takes twice as much if the acid has it slowed.
local Jaws = ClassWeapon(Strike) {
    Land = function(self, target, amount)
        if (target.NPStone or 0) > 2 then amount = amount * 2 end
        Chthon.Infect(target, self.unit.Army, 12)
        Strike.Land(self, target, amount)
    end,
}

CHL0305 = ClassUnit(Chthon.Creature) {
    GoreScale = 2,
    Weapons = {
        Acid = ClassWeapon(Chthon.Lob) {},
        Jaws = Jaws,
    },

    Abilities = {
        Petrify = {
            Use = function(self, a, x, z, target)
                if self.NPBusy or Chthon.Gone(target) or not EntityCategoryContains(STONE, target) then return false end
                local p, q = self:GetPosition(), target:GetPosition()
                if VDist2(p[1], p[3], q[1], q[3]) > a.range then
                    self:Approach(a.range * 0.95, function()
                        if Chthon.Gone(target) then return end
                        local q = target:GetPosition()
                        return q[1], q[3]
                    end, function() self:Use('Petrify', x, z, target) end)
                    return false
                end
                self:ForkThread(self.Gaze, a, target)
            end,
            -- the one that is worth most
            Auto = function(self, a)
                if not Chthon.Free(self) then return end
                local p, best, most = self:GetPosition(), nil, 200
                for _, u in Chthon.Around(self.Army, STONE - categories.COMMAND, p[1], p[3], a.range, 'Enemy') do
                    local worth = not Chthon.Gone(u) and not u:IsStunned() and u.Blueprint.Economy.BuildCostMass or 0
                    if worth > most then best, most = u, worth end
                end
                if best then
                    local q = best:GetPosition()
                    return q[1], q[3], best
                end
            end,
        },
    },

    Gaze = function(self, a, target)
        self.NPBusy = true
        self:Act('spit', 0.9, 1)
        self:PlayUnitSound('UISelection')
        WaitSeconds(0.45)
        if not self.Dead and not Chthon.Gone(target) then
            local boss = EntityCategoryContains(categories.COMMAND, target)
            Chthon.Burst(self.Army, target:GetPosition(), { 'acid_ring', 'acid_flash', 'acid_splash' }, 1.6)
            for _ = 1, 4 do Chthon.Petrify(target, self.Army) end
            Chthon.Infect(target, self.Army, a.infect)
            if not boss then
                target:SetStunned(a.seconds)
                local e = CreateEmitterOnEntity(target, self.Army, Chthon.FX .. 'acid_bubbles_emit.bp'):ScaleEmitter(1)
                target.Trash:Add(e)
                target:ForkThread(function() WaitSeconds(a.seconds) e:Destroy() end)
            end
        end
        WaitSeconds(0.5)
        self.NPBusy = false
    end,
}

TypeClass = CHL0305
