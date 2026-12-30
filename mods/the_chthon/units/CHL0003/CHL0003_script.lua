-- The Mother: plants faster than any, gives birth as she goes, and what is hers fights
-- better around her.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Queens = import('/mods/the_chthon/lua/queen.lua')
local Form = Queens.Form

local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL
local BROOD = Chthon.BROOD - categories.COMMAND
local COURT = Data.Passive('chl0003', 'Court')
local CRADLE = Data.Passive('chl0003', 'Cradle')

CHL0003 = ClassUnit(Form) {
    Abilities = {
        SporeRain = Queens.Queen.Abilities.SporeRain,
        Litter = {
            Use = function(self, a)
                if self.NPBusy or self.BuildingUnit or self.WorkItem then return false end
                self:ForkThread(self.Bear, a)
            end,
            Auto = function(self, a)
                local p = self:GetPosition()
                if table.getn(Chthon.Around(self.Army, GROUND, p[1], p[3], a.near, 'Enemy')) >= a.crowd then return p[1], p[3] end
            end,
        },
    },

    Improve = {
        Elder = Form.Elder,
        Jelly = function(self, e) self.Royal = e end,
        Brood = function(self, e) self.Better = e.NPYoung end,
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Form.OnStopBeingBuilt(self, builder, layer)
        self.Young = {}
        self:ForkThread(self.Court)
        self:ForkThread(self.Cradle)
    end,

    -- one more of them, from behind her
    Drop = function(self, bp, k)
        local p, h = self:GetPosition(), self:GetHeading() + 3.14 + (k or 0)
        local child = Chthon.Hatch(bp, self.Army, p[1] + math.sin(h) * 2.2, p[3] + math.cos(h) * 2.2, self)
        if child then
            table.insert(self.Young, child)
            self:PlayUnitSound('Birth')
        end
        return child
    end,

    Bear = function(self, a)
        self:Act('birth', 1, 1.4)
        WaitSeconds(0.5)
        for k = 1, a.young do
            if self.Dead then return end
            local child = self:Drop(self.Better and self.Better[math.mod(k, 2) + 1] or a.what, (k - (a.young + 1) / 2) * 0.5)
            if child then Chthon.Fleeting(child, a.life) end
            WaitTicks(3)
        end
    end,

    -- Every so often one is born by itself, while she has few of them.
    Cradle = function(self)
        while not self.Dead do
            WaitSeconds(CRADLE.every)
            for k = table.getn(self.Young), 1, -1 do
                if Chthon.Gone(self.Young[k]) then table.remove(self.Young, k) end
            end
            if table.getn(self.Young) < CRADLE.most and not self.Cocoon then
                local child = self:Drop(CRADLE.what, (Random() - 0.5) * 1.5)
                if child then IssueGuard({ child }, self) end
            end
        end
    end,

    -- What is around her fights better, and heals with the royal jelly.
    Court = function(self)
        while not self.Dead do
            WaitSeconds(1)
            local e, p, now = self.Royal, self:GetPosition(), GetGameTimeSeconds()
            local share = 1 + (e and e.NPDamage or COURT.share) / 100
            for _, u in Chthon.Around(self.Army, BROOD, p[1], p[3], e and e.NPRadius or COURT.radius, 'Ally') do
                if not Chthon.Gone(u) and u ~= self and u.NPFury then
                    if not u.NPCourt then
                        u.NPCourt = share
                        u.NPFury = u.NPFury * share
                        u.NPCourtTill = now + 1.6
                        CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'mend_emit.bp'):ScaleEmitter(0.6)
                        u:ForkThread(function(u)
                            while u.NPCourtTill > GetGameTimeSeconds() do WaitTicks(5) end
                            u.NPFury = u.NPFury / u.NPCourt
                            u.NPCourt = nil
                        end)
                    end
                    u.NPCourtTill = now + 1.6
                    if e and u:GetHealth() < u:GetMaxHealth() then u:AdjustHealth(self, u:GetMaxHealth() * e.NPHeal / 100 + 3) end
                end
            end
        end
    end,
}

TypeClass = CHL0003
