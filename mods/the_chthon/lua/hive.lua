-- The buildings of the Chthon, and those that plant them. Nothing is built: a seed is
-- planted and it grows by itself, faster if whoever planted it stays beside it.

local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Mycelium = import('/mods/the_chthon/lua/mycelium.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Game = import('/lua/game.lua')

local FX = Chthon.FX
local getn = table.getn
local PLANTS = categories.CHTHON * (categories.STRUCTURE + categories.EXPERIMENTAL)

local function clip(id, name)
    id = string.upper(id)
    return '/mods/the_chthon/units/' .. id .. '/' .. id .. '_a' .. name .. '.sca'
end

-- 1. Planting ------------------------------------------------------------------------
-- For the queen and the Borer.
-- `Working`: the clip it plays meanwhile. `Tends`: with nothing to do, how far it
-- goes to help a seed grow (0: only what it reaches from where it is).

function Planter(Base) return ClassUnit(Base) {
    Working = nil,
    Tends = 0,

    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:ForkThread(self.Tend)
    end,

    Tend = function(self)
        WaitSeconds(1 + Random())
        while not self.Dead do
            if not self.NPWild and not self.NPBusy and not self.NPGoing and self:IsIdleState() and self:GetFireState() ~= 1 then
                local p, reach = self:GetPosition(), self.Blueprint.Economy.MaxBuildDistance
                local best, dmin
                for _, u in self.Brain:GetUnitsAroundPoint(PLANTS, p, math.max(self.Tends, reach + 4), 'Ally') or {} do
                    if u.Army == self.Army and not u.Dead and u:GetFractionComplete() < 1 then
                        local q = u:GetPosition()
                        local d = VDist2(p[1], p[3], q[1], q[3])
                        if d <= math.max(self.Tends, reach + (u.Blueprint.Physics.SkirtSizeX or 1) / 2) and (not dmin or d < dmin) then best, dmin = u, d end
                    end
                end
                if best then IssueRepair({ self }, best) end
            end
            WaitSeconds(1.5)
        end
    end,

    OnPrepareArmToBuild = function(self)
        if self:IsMoving() then self:GetNavigator():AbortMove() end
    end,

    OnStartBuild = function(self, built, order)
        if Base.OnStartBuild(self, built, order) == false then return end
        self.UnitBeingBuilt, self.UnitBuildOrder, self.BuildingUnit = built, order, true
        if EntityCategoryContains(PLANTS, built) and self:GetCommandQueue()[2] then self:ForkThread(self.NextSeed, built) end
    end,

    -- The seed is in the ground: with something else to do, it goes and does it.
    NextSeed = function(self, built)
        WaitSeconds(Data.PLANTING)
        if self.UnitBeingBuilt ~= built or built.Dead or built:GetFractionComplete() >= 1 then return end
        local list = Chthon.Orders(self)
        if not list[2] then return end
        table.remove(list, 1)
        IssueClearCommands({ self })
        Chthon.Resume(self, list)
    end,

    OnStopBuild = function(self, built, order)
        Base.OnStopBuild(self, built, order)
        self.UnitBeingBuilt, self.UnitBuildOrder, self.BuildingUnit = nil, nil, false
    end,

    OnFailedToBuild = function(self)
        Base.OnFailedToBuild(self)
        self.BuildingUnit = false
    end,

    CreateBuildEffects = function(self, built, order)
        if self.Dead or built:BeenDestroyed() then return end
        if self.Working then self:Act(self.Working, 1, nil, true) end
        for _, bone in self.Blueprint.General.BuildBones.BuildEffectBones do
            self.BuildEffectsBag:Add(CreateAttachedEmitter(self, bone, self.Army, FX .. 'infected_emit.bp'):ScaleEmitter(0.6))
        end
        self.BuildEffectsBag:Add(CreateAttachedEmitter(built, 0, self.Army, FX .. 'motes_emit.bp'):ScaleEmitter(0.7))
    end,

    StopBuildingEffects = function(self, built)
        Base.StopBuildingEffects(self, built)
        if self.Working and not self.Dead then self:Calm() end
    end,
} end

-- 2. Growing ---------------------------------------------------------------------------

local SEED = 0.16              -- how big a seed is, next to what it becomes

-- How fast a building of the hive grows or, once it has grown, breeds: with what others give
-- it (a Tender: Help). It pays for it, as with any other help.
function Rate(u)
    local more = u.NPHelp or 0
    if u:GetFractionComplete() < 1 then
        if u.Root and not u.Root:BeenDestroyed() then u.Root:SetBuildRate((u.Blueprint.NPRoot or 2) + more) end
    elseif u.Blueprint.Economy.BuildRate then
        u:SetBuildRate(u.Blueprint.Economy.BuildRate * (u.NPSettled or 1) + more)
    end
end

function Help(u, power)
    u.NPHelp = math.max(0, (u.NPHelp or 0) + power)
    Rate(u)
end

-- Makes a building of the hive of any building of the game.
function Grown(Base) return ClassUnit(Base) {
    OnStartBeingBuilt = function(self, builder, layer)
        Base.OnStartBeingBuilt(self, builder, layer)
        if builder and EntityCategoryContains(categories.STRUCTURE, builder) and builder.Blueprint.General.UpgradesTo == self.UnitId then
            self.Older = builder
            self:HideBone(0, true)
            ForkThread(self.Moult, self, builder)
            return
        end
        Chthon.Size(self, SEED)
        if builder and builder.PlayUnitSound then builder:PlayUnitSound('Construct') end
        Chthon.Burst(self.Army, self:GetPosition(), { 'hatch' }, 0.6)
        self:ForkThread(self.Sprout)
    end,

    -- It is not planted: it grows inside the one it was, which swells until it bursts.
    Moult = function(self, old)
        while not self:BeenDestroyed() and not self.Dead and not old:BeenDestroyed() and self:GetFractionComplete() < 1 do
            Chthon.Size(old, 1 + 0.10 * self:GetFractionComplete() + 0.015 * math.sin(GetGameTick() * 0.35))
            WaitTicks(2)
        end
        if not old:BeenDestroyed() and not old.Dead then Chthon.Size(old, 1) end        -- it was called off
    end,

    Sprout = function(self)
        WaitTicks(1)
        if self:GetFractionComplete() < 1 then
            local p = self:GetPosition()
            Game.IgnoreRestrictions(true)
            local root = CreateUnitHPR('chb9001', self.Army, p[1], p[2], p[3], 0, 0, 0)
            Game.IgnoreRestrictions(false)
            if root and not root:BeenDestroyed() then
                self.Root = root
                Rate(self)
                IssueRepair({ root }, self)
            end
        end
        while not self.Dead and self:GetFractionComplete() < 1 do
            Chthon.Size(self, SEED + (1 - SEED) * math.pow(self:GetFractionComplete(), 0.7))
            WaitTicks(3)
        end
        self:Uproot()
    end,

    Uproot = function(self)
        if self.Root and not self.Root:BeenDestroyed() then self.Root:Destroy() end
        self.Root = nil
    end,

    OnStopBeingBuilt = function(self, builder, layer)
        self:Uproot()
        Chthon.Size(self, 1)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:PlayUnitSound('Rooted')
        local bp, old = self.Blueprint, self.Older
        if old then
            self.Older = nil
            self:ShowBone(0, true)
            Chthon.Burst(self.Army, self:GetPosition(), { 'gore', 'gore_drops', 'hatch' }, 1 + (bp.SizeX or 1) * 0.5)
            if not old:BeenDestroyed() then self.NPPatch, old.NPPatch = old.NPPatch, nil end      -- the ground goes on being theirs
            self:ForkThread(function(self)
                for k = 1, 8 do
                    Chthon.Size(self, 0.8 + k * 0.025)
                    WaitTicks(1)
                end
            end)
        end
        if (bp.NPMycelium or 0) > 0 and not self.NPPatch then
            local p = self:GetPosition()
            self.NPPatch = Mycelium.Spread(self.Army, p[1], p[3], bp.NPMycelium)
        end
        if bp.Display.NPClip then
            self.Living = CreateAnimator(self)
            self.Living:PlayAnim(clip(self.UnitId, bp.Display.NPClip), true)
            self.Trash:Add(self.Living)
        end
    end,

    OnDestroy = function(self)
        self:Uproot()
        Mycelium.Wither(self.NPPatch)
        self.NPPatch = nil
        Base.OnDestroy(self)
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:Uproot()
        Base.OnKilled(self, instigator, type, overkill)
    end,

    -- it bursts, it does not explode
    CreateDestructionEffects = function(self, overkill)
        local bp = self.Blueprint
        local k = math.max(bp.SizeX or 1, bp.SizeZ or 1)
        Chthon.Burst(self.Army, self:GetPosition(), { 'gore', 'gore_drops', 'hatch' }, 0.7 + k * 0.5)
    end,

    -- no beams between neighbours: they touch underground
    CreateAdjacentEffect = function(self, adjacentUnit) end,
    CreateBlinkingLights = function(self) end,
    ChangeBlinkingLights = function(self, state) end,
} end

-- The great ones are planted too, though they get up and walk away. The mycelium and the
-- clips of a building are not for them.
function Hatched(Base)
    local Egg = Grown(Base)
    return ClassUnit(Egg) {
        CreateDestructionEffects = Base.CreateDestructionEffects,
        OnStopBeingBuilt = function(self, builder, layer)
            Egg.OnStopBeingBuilt(self, builder, layer)
            if builder then Chthon.Burst(self.Army, self:GetPosition(), { 'gore', 'gore_drops', 'hatch' }, 5) end
        end,
    }
end

-- 3. The turrets, that grow with what they kill -------------------------------------------
-- The passive Growth of lua/chdata.lua says how. The game counts what each unit has
-- killed (VeteranMass in the blueprint): here every level of it is a stage.

function Hungry(Base) return ClassUnit(Base) {
    OnCreate = function(self)
        Base.OnCreate(self)
        self:Shape(1)
    end,

    -- What it looks like at a stage: how big it is, and which bones are out.
    Shape = function(self, n)
        local g = Data.Passive(self.UnitId, 'Growth')
        self.Stage = n
        for k, stage in ipairs(g.stages) do
            for _, bone in stage.show do
                if k <= n then self:ShowBone(bone, true) else self:HideBone(bone, true) end
            end
        end
        return g.stages[n]
    end,

    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        local young = Data.Passive(self.UnitId, 'Growth').stages[1]
        Chthon.Size(self, young.size)
        self:SetIntelRadius('Vision', young.range + 2)        -- it can't shoot at what nobody sees
    end,

    AddVetLevel = function(self)
        self.VetLevel = self.VetLevel + 1
        self:UpdateStat('VetLevel', self.VetLevel)
        local stages = Data.Passive(self.UnitId, 'Growth').stages
        local n = self.VetLevel + 1
        if self.Dead or not stages[n] then return end
        local old, new = stages[n - 1], self:Shape(n)
        local hurt = self:GetMaxHealth() - self:GetHealth()
        self:SetMaxHealth(new.health)
        self:SetHealth(self, math.max(1, new.health - hurt))
        local w = self:GetWeapon(1)
        w:ChangeMaxRadius(new.range)
        self:SetIntelRadius('Vision', new.range + 2)
        w:AddDamageMod(w.Blueprint.Damage * (new.damage - old.damage))
        self:PlayUnitSound('Grow')
        Chthon.Burst(self.Army, self:GetPosition(), { 'hatch', 'mend' }, 1)
        self:ForkThread(function(self)
            for k = 1, 10 do
                Chthon.Size(self, old.size + (new.size - old.size) * k / 10)
                WaitTicks(1)
            end
        end)
    end,
} end

-- The stores: as big as what they hold.
function Swell(self, what)
    local size = 1
    while not self.Dead do
        local goal = 0.82 + 0.26 * self.Brain:GetEconomyStoredRatio(what)
        size = size + math.max(-0.02, math.min(0.02, goal - size))
        Chthon.Size(self, size)
        WaitTicks(4)
    end
end

-- 4. The pit ---------------------------------------------------------------------------------
-- It is asked for a litter (blueprint field NPLitter): eggs that grow in the nest. When
-- they are ready they hatch, and the creatures take the orders the eggs were given.

local LEAP = { 3.6, 3.9, 4.7 }    -- how far from the middle they land, by the rank of the pit

function Pit(Factory)
    local Base = Grown(Factory)
    return ClassUnit(Base) {
    -- It opens its claws, and they jump out one after another.
    Birth = function(self, eggs)
        local what, orders = eggs.Blueprint.NPLitter, Chthon.Orders(eggs)
        local p = self:GetPosition()
        local x, y, z = p[1], p[2], p[3]
        local goal = orders[1]
        local LEAP = self.Leap or LEAP[EntityCategoryContains(categories.TECH3, self) and 3 or EntityCategoryContains(categories.TECH2, self) and 2 or 1]
        local heading = goal and goal.x and math.atan2(goal.x - x, goal.z - z) or self:GetHeading()
        eggs:Destroy()
        self:PlayUnitSound('Birth')
        self:Open()
        WaitTicks(5)
        for k = 1, what.count do
            if self.Dead then return end
            local child = Chthon.Hatch(what.bp, self.Army, x, z, self)
            if child then self:Leaves(child, heading + (k - (what.count + 1) / 2) * 0.62, x, z, LEAP, orders) end
            WaitTicks(3)
        end
    end,

    -- How each kind goes: the ones that fly, by the top; the ones that swim, by the mouth of
    -- the reef; and the others jump, by the way out that is free and closest to where they go.
    Leaves = function(self, child, a, x, z, far, orders)
        local dir = import('/lua/utilities.lua').QuatFromXZDirection
        if EntityCategoryContains(categories.AIR, child) then
            local q = self:GetPosition('Nest')
            child:SetPosition({ q[1], q[2] + 0.8, q[3] }, true)
            child:SetOrientation(dir(math.sin(a), math.cos(a)), true)
            if orders[1] then Chthon.Resume(child, orders) else IssueMove({ child }, { x + math.sin(a) * far * 2.2, q[2], z + math.cos(a) * far * 2.2 }) end
            return
        end
        local swims = EntityCategoryContains(categories.NAVAL, child)
        if swims then
            local size = math.max(self.Blueprint.SizeX or 8, 8)
            a, far = self:GetHeading(), size * 0.62 + (child.Blueprint.SizeZ or 3) * 0.7
        end
        for try = 0, 7 do
            local b = a + math.floor((try + 1) / 2) * 0.78 * (math.mod(try, 2) == 0 and 1 or -1)
            local tx, tz = x + math.sin(b) * far, z + math.cos(b) * far
            if (swims and Chthon.Deep(tx, tz) or not swims and Chthon.Open(tx, tz)) and not self:Taken(tx, tz) then a = b break end
        end
        child:SetOrientation(dir(math.sin(a), math.cos(a)), true)
        Chthon.Vault(child, x + math.sin(a) * far, z + math.cos(a) * far, swims and 0 or 1.6, swims and 24 or 6, function(u)
            Chthon.Resume(u, orders)
        end)
    end,

    -- a building of somebody stands there
    Taken = function(self, x, z)
        for _, u in GetUnitsInRect(x - 0.6, z - 0.6, x + 0.6, z + 0.6) or {} do
            if u ~= self and not u.Dead and EntityCategoryContains(categories.STRUCTURE - categories.WALL, u) then return true end
        end
        return false
    end,

    Open = function(self)
        if self.Blueprint.Display.NPQuiet then return end
        if self.Opening then self.Opening:Destroy() end
        self.Opening = CreateAnimator(self)
        self.Opening:SetPrecedence(20)
        self.Opening:PlayAnim(clip(self.UnitId, 'birth'), false):SetRate(1)
        self.Trash:Add(self.Opening)
    end,

    RolloffBody = function(self)
        local eggs = self.UnitBeingBuilt
        if eggs and not eggs:BeenDestroyed() and not eggs.Blueprint.NPLitter then return Base.RolloffBody(self) end    -- something of another mod
        self:SetBusy(true)
        self:SetBlockCommandQueue(true)
        if eggs and not eggs:BeenDestroyed() then self:Birth(eggs) end
        if self.Dead then return end
        self:SetBusy(false)
        self:SetBlockCommandQueue(false)
        ChangeState(self, self.IdleState)
    end,

    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:ForkThread(self.Settle)
    end,

    -- Once its mycelium has spread, it breeds faster.
    Settle = function(self)
        while not self.Dead and not Mycelium.Grown(self.NPPatch) do WaitSeconds(2) end
        self.NPSettled = 1 + Data.MYCELIUM.breed / 100
        if not self.Dead then Rate(self) end
    end,
} end
