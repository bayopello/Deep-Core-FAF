-- A princess: she plants all that the hive has, fights, and where she takes root the ground
-- is theirs.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Mycelium = import('/mods/the_chthon/lua/mycelium.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local HandsFree = import('/mods/the_chthon/lua/queen.lua').HandsFree
local Marrow = import('/mods/the_chthon/lua/arsenal.lua').Marrow
local CommandUnit = import('/lua/defaultunits.lua').CommandUnit
local Base = Hive.Planter(Chthon.Body(CommandUnit))

local ROOT = Data.Ability('chl0301', 'Root')
local COURT = Data.Passive('chl0301', 'Court')
local BROOD = Chthon.BROOD - categories.COMMAND
local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL
local BUILT = categories.CHTHON * categories.STRUCTURE - categories.WALL

-- With the venom, what she cuts falls ill.
local function venom(Weapon)
    return HandsFree(ClassWeapon(Weapon) {
        Land = Weapon.Land and function(self, target, amount)
            local v = self.unit.Venom
            if v then
                Chthon.Infect(target, self.unit.Army, v.NPInfect, 2)
                amount = amount * v.NPDamage
            end
            Weapon.Land(self, target, amount)
        end,
    })
end

CHL0301 = ClassUnit(Base) {
    GoreScale = 1.6,
    Working = 'build',
    Tends = 14,
    Weapons = { Marrow = HandsFree(Marrow), Scythes = venom(Chthon.Strike), Thorns = HandsFree(Chthon.Lob) },

    Abilities = {
        Root = {
            Use = function(self, a)
                if self.NPBusy or self.WorkItem then return false end
                if self.Rooted then self:Unroot() else self:Settle(a) end
            end,
        },
        Flight = {
            Use = function(self, a, x, z)
                if self.NPBusy or self.WorkItem or not Chthon.Open(x, z) then return false end
                local p = self:GetPosition()
                if VDist2(p[1], p[3], x, z) > a.range then return false end
                self:Fall(x, z, 14, 6, a)
            end,
        },
        Leap = {
            Use = function(self, a, x, z, target)
                if self.NPBusy or self.WorkItem or self.Rooted or Chthon.Gone(target) then return false end
                local p, q = self:GetPosition(), target:GetPosition()
                local d = VDist2(p[1], p[3], q[1], q[3])
                if d > a.range or d < 4 then return false end
                local near = ((target.Blueprint.SizeX or 1) + 1.3) * 0.5
                x, z = p[1] + (q[1] - p[1]) * (d - near) / d, p[3] + (q[3] - p[3]) * (d - near) / d
                if not Chthon.Open(x, z) then return false end
                self:Fall(x, z, 5, 4, a, 0.9)
            end,
            Auto = function(self, a)
                if not Chthon.Free(self) or self.BuildingUnit then return end
                local p = self:GetPosition()
                local best, worth = nil, 300
                for _, u in Chthon.Around(self.Army, GROUND, p[1], p[3], a.range, 'Enemy') do
                    local mass, q = u.Blueprint.Economy.BuildCostMass or 0, u:GetPosition()
                    if not Chthon.Gone(u) and mass > worth and VDist2(p[1], p[3], q[1], q[3]) > 7 then best, worth = u, mass end
                end
                if best then
                    local q = best:GetPosition()
                    return q[1], q[3], best
                end
            end,
        },
    },

    OnCreate = function(self)
        Base.OnCreate(self)
        self:SetCapturable(false)
    end,

    OnStopBeingBuilt = function(self, builder, layer)
        Base.OnStopBeingBuilt(self, builder, layer)
        self.Young = {}
        self:SetWeaponEnabledByLabel('Marrow', false)
        self:ForkThread(self.Watch)
    end,

    ResetRightArm = function(self)
        if not self.Rooted then self:SetImmobile(false) end
    end,

    -- Through the air, `speed` a tick, and down on whoever is there.
    Fall = function(self, x, z, height, speed, a, daze)
        if self.Rooted then self:Unroot() end
        local p, orders = self:GetPosition(), Chthon.Orders(self)
        IssueClearCommands({ self })
        self:SetOrientation(import('/lua/utilities.lua').QuatFromXZDirection(x - p[1], z - p[3]), true)
        self:Act('call', 1.4, 1.2)
        self:PlayUnitSound('Leap')
        Chthon.Burst(self.Army, p, { 'spit_dust', 'spores' }, 1.6)
        local ticks = math.max(6, math.floor(VDist2(p[1], p[3], x, z) / speed * 2))
        Chthon.Vault(self, x, z, height, ticks, function(u)
            local q = u:GetPosition()
            Chthon.Burst(u.Army, q, { 'quake', 'rock', 'gore' }, 1.8)
            u:PlayUnitSound('Impact')
            u:ShakeCamera(16, 1.2, 0, 0.4)
            for _, foe in Chthon.Struck(u.Army, GROUND, q[1], q[3], a.radius) do
                Damage(u, q, foe, a.damage, 'Normal')
                if daze then Chthon.Shove(foe, q[1], q[3], 2, daze) end
            end
            u:Act('slash', 1.3, 0.7)
            Chthon.Resume(u, orders)
        end)
    end,

    -- She lets herself down and spreads: from there she does everything faster.
    Settle = function(self, a)
        local p = self:GetPosition()
        self.Rooted = true
        IssueClearCommands({ self })
        self:SetImmobile(true)
        self:PlayUnitSound('Root')
        self:Act('call', 1, 1.6)
        Chthon.Burst(self.Army, p, { 'hatch', 'quake', 'spores' }, 2.5)
        local deep = self.Deep
        self.NPPatch = Mycelium.Spread(self.Army, p[1], p[3], deep and deep.NPRadius or a.radius)
        self:SetBuildRate(self.Blueprint.Economy.BuildRate * a.faster * (deep and deep.NPFaster or 1))
        self:SetRegen((self.Healing or self.Blueprint.Defense.RegenRate) * a.heals)
        self.Holds = CreateAttachedEmitter(self, 0, self.Army, Chthon.FX .. 'spores_emit.bp')
        self.Trash:Add(self.Holds)
    end,

    Unroot = function(self)
        self.Rooted = nil
        self:SetImmobile(false)
        Mycelium.Wither(self.NPPatch)
        self.NPPatch = nil
        self:SetBuildRate(self.Blueprint.Economy.BuildRate)
        self:SetRegen(self.Healing or self.Blueprint.Defense.RegenRate)
        if self.Holds then self.Holds:Destroy() self.Holds = nil end
        Chthon.Burst(self.Army, self:GetPosition(), { 'hatch', 'gore' }, 1.5)
    end,

    -- Told to go somewhere, she gets up. What is hers around her fights better.
    Watch = function(self)
        while not self.Dead do
            WaitSeconds(1)
            local p, now, share = self:GetPosition(), GetGameTimeSeconds(), 1 + COURT.share / 100
            if self.Deep and self.Rooted then
                for _, u in Chthon.Around(self.Army, BUILT, p[1], p[3], self.Deep.NPRadius, 'Ally') do
                    if not Chthon.Gone(u) and u:GetFractionComplete() == 1 and u:GetHealth() < u:GetMaxHealth() then u:AdjustHealth(self, u:GetMaxHealth() * self.Deep.NPHeal / 100) end
                end
            end
            local q = self:GetCommandQueue()[1]
            if self.Rooted and q and q.commandType == 2 then self:Unroot() end
            for _, u in Chthon.Around(self.Army, BROOD, p[1], p[3], COURT.radius, 'Ally') do
                if not Chthon.Gone(u) and u ~= self and u.NPFury then
                    if not u.NPCourt then
                        u.NPCourt = share
                        u.NPFury = u.NPFury * share
                        u.NPCourtTill = now + 1.6
                        u:ForkThread(function(u)
                            while u.NPCourtTill > GetGameTimeSeconds() do WaitTicks(5) end
                            u.NPFury = u.NPFury / u.NPCourt
                            u.NPCourt = nil
                        end)
                    end
                    u.NPCourtTill = now + 1.6
                end
            end
        end
    end,

    CreateEnhancementEffects = function(self, work)
        self:Act(self.Working, 1, nil, true)
    end,

    CleanupEnhancementEffects = function(self, work)
        Base.CleanupEnhancementEffects(self, work)
        if not self.Dead then self:Calm() end
    end,

    CreateEnhancement = function(self, name)
        Base.CreateEnhancement(self, name)
        self:SetImmobile(self.Rooted or false)
        local e = self.Blueprint.Enhancements[name]
        if not e then return end
        if e.NewHealth then
            self:SetMaxHealth(self:GetMaxHealth() + e.NewHealth)
            self:AdjustHealth(self, e.NewHealth)
        end
        if e.NewRegenRate then
            self.Healing = self.Blueprint.Defense.RegenRate + e.NewRegenRate
            self:SetRegen(self.Healing * (self.Rooted and ROOT.heals or 1))
        end
        local gone = e.RemoveEnhancements and e.RemoveEnhancements[1]
        if gone then
            self:Lose(gone, self.Blueprint.Enhancements[gone])
            self:Tell()
            return
        end
        if name == 'Venom' then
            self.Venom = e
            local w = self:GetWeaponByLabel('Thorns')
            w:AddDamageMod(w.Blueprint.Damage * (e.NPDamage - 1))
        elseif name == 'Marrow' then
            self:SetWeaponEnabledByLabel('Marrow', true)
        elseif name == 'Roots' then
            self.Deep = e
        elseif name == 'Nursery' then
            self.Nursing = self:ForkThread(self.Nurse, e)
        elseif name == 'Nectar' then
            local eco = self.Blueprint.Economy
            self:SetProductionPerSecondMass(eco.ProductionPerSecondMass + e.ProductionPerSecondMass)
            self:SetProductionPerSecondEnergy(eco.ProductionPerSecondEnergy + e.ProductionPerSecondEnergy)
        elseif name == 'Stomach' then
            self.Digesting = self:ForkThread(self.Digest, e)
        end
        Chthon.Burst(self.Army, self:GetPosition(), { 'hatch', 'mend' }, 2)
        self:PlayUnitSound('Cry')
        self:Tell()
    end,

    -- What an improvement gave, taken back: there is another one coming in its place.
    Lose = function(self, name, e)
        if self.Rooted then self:Unroot() end
        if e.NewHealth then
            local share = self:GetHealthPercent()
            self:SetMaxHealth(self:GetMaxHealth() - e.NewHealth)
            self:SetHealth(self, self:GetMaxHealth() * share)
        end
        if e.NewRegenRate then
            self.Healing = nil
            self:SetRegen(self.Blueprint.Defense.RegenRate)
        end
        if name == 'Venom' then
            self.Venom = nil
            local w = self:GetWeaponByLabel('Thorns')
            w:AddDamageMod(-w.Blueprint.Damage * (e.NPDamage - 1))
        elseif name == 'Marrow' then
            self:SetWeaponEnabledByLabel('Marrow', false)
        elseif name == 'Roots' then
            self.Deep = nil
        elseif name == 'Nursery' and self.Nursing then
            KillThread(self.Nursing)
        elseif name == 'Nectar' then
            self:SetProductionPerSecondMass(self.Blueprint.Economy.ProductionPerSecondMass)
            self:SetProductionPerSecondEnergy(self.Blueprint.Economy.ProductionPerSecondEnergy)
        elseif name == 'Stomach' and self.Digesting then
            KillThread(self.Digesting)
        end
    end,

    -- The wrecks around her: mass for the hive, and health for her.
    Digest = function(self, e)
        local beat = 0
        while not self.Dead do
            WaitSeconds(1)
            local p = self:GetPosition()
            local meal = Chthon.Wreck(p[1], p[3], e.NPRadius)
            if meal then
                local bite = math.min(e.NPBite, meal.MaxMassReclaim * meal.ReclaimLeft)
                meal:OnDamage(self, meal:GetMaxHealth() * bite / meal.MaxMassReclaim + 0.1, nil, 'Normal')
                self.Brain:GiveResource('MASS', bite)
                self:AdjustHealth(self, bite * e.NPHeals)
                if math.mod(beat, 3) == 0 and not meal:BeenDestroyed() then Chthon.Burst(self.Army, meal:GetPosition(), { 'acid_splash', 'acid_drops' }, 0.8) end
                beat = beat + 1
            end
        end
    end,

    -- Lurchers, and a Ramback every third time.
    Nurse = function(self, e)
        local n = 0
        while not self.Dead do
            WaitSeconds(e.NPEvery)
            for k = table.getn(self.Young), 1, -1 do
                if Chthon.Gone(self.Young[k]) then table.remove(self.Young, k) end
            end
            if table.getn(self.Young) < e.NPMost and not self.Dead then
                n = n + 1
                local p, h = self:GetPosition(), self:GetHeading() + 3.14 + (Random() - 0.5) * 1.5
                local child = Chthon.Hatch(math.mod(n, 3) == 0 and 'chl0202' or 'chl0201', self.Army, p[1] + math.sin(h) * 2, p[3] + math.cos(h) * 2, self)
                if child then
                    table.insert(self.Young, child)
                    self:PlayUnitSound('Birth')
                    IssueGuard({ child }, self)
                end
            end
        end
    end,

    OnDestroy = function(self)
        Mycelium.Wither(self.NPPatch)
        self.NPPatch = nil
        Base.OnDestroy(self)
    end,
}

TypeClass = CHL0301
