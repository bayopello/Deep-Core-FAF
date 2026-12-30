local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Creature = Chthon.Creature

local HUNT = Data.Ability('chl0201', 'Hunt')
local FEAST = Data.Passive('chl0201', 'Feast')

CHL0201 = ClassUnit(Creature) {
    Weapons = {
        Quills = ClassWeapon(Chthon.Lob) {},
        Jaws = ClassWeapon(Chthon.Strike) {},
        Pounce = ClassWeapon(Chthon.Pounce) {},
    },

    Abilities = {
        Hunt = {
            Use = function(self, a, x, z, prey)
                self.Prey, self.Kept = prey, nil
                IssueClearCommands({ self })
                self.NPMine = nil
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(self.Harry)
    end,

    -- A kill drives it on: faster, stronger, and it heals.
    OnKilledUnit = function(self, victim, experience)
        Creature.OnKilledUnit(self, victim, experience)
        if self.Dead or not EntityCategoryContains(categories.MOBILE + categories.STRUCTURE - categories.WALL, victim) then return end
        self:AdjustHealth(self, self:GetMaxHealth() * FEAST.heal / 100)
        if self.Feasting then KillThread(self.Feasting) end
        self.NPFury = 1 + FEAST.fury / 100
        self:SetSpeedMult(1 + FEAST.speed / 100)
        self.Feasting = self:ForkThread(function(self)
            WaitSeconds(FEAST.seconds)
            self.NPFury = 1
            self:SetSpeedMult(1)
            self.Feasting = nil
        end)
    end,

    -- What it hunts: what it was told, or on automatic what it is shooting at.
    Quarry = function(self)
        if self.Prey then
            if not Chthon.Gone(self.Prey) and Chthon.Idle(self) then return self.Prey end
            self.Prey = nil
        end
        if not self.NPAuto.Hunt or not Chthon.Free(self) then return end
        local quills = self:GetWeaponByLabel('Quills')
        local prey = quills and quills.GetCurrentTarget and quills:GetCurrentTarget()
        if prey and prey.GetPosition and not prey:BeenDestroyed() then return prey end
    end,

    -- It never stands still: it runs around its prey, shooting, and every few
    -- passes goes in for a bite.
    Harry = function(self)
        local side, pass = Random(1, 2) == 1 and 1 or -1, Random(0, 3)
        while not self.Dead do
            WaitSeconds(1.3 + Random() * 0.5)
            local prey = self:Quarry()
            if prey then
                local p, q = self:GetPosition(), prey:GetPosition()
                pass = pass + 1
                self.NPOwnWay = GetGameTimeSeconds() + 3
                if not self.Kept then self.Kept = Chthon.Orders(self) end      -- to go on with them afterwards
                local x, z = q[1], q[3]
                if math.mod(pass, HUNT.pass) ~= 0 then
                    local a = math.atan2(p[3] - q[3], p[1] - q[1]) + side * 1.1
                    x, z = q[1] + math.cos(a) * HUNT.ring, q[3] + math.sin(a) * HUNT.ring
                    if Chthon.Hooks.Blocked and Chthon.Hooks.Blocked(x, z) then
                        side = -side
                        x, z = nil, nil
                    end
                end
                if x then Chthon.Go(self, x, z) end
            elseif self.Kept then
                if Chthon.Idle(self) and not self.NPWild then
                    IssueClearCommands({ self })
                    Chthon.Resume(self, self.Kept)
                end
                self.Kept = nil
            end
        end
    end,
}

TypeClass = CHL0201
