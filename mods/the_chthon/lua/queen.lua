-- The queen of the hive in all her forms, and how she changes from one to another.
--   Improvements are the ones of any commander (Enhancements in the blueprint: cost, time,
--   and the numbers of what they give); what they are called and what they do, for the
--   player, is in Upgrades, in lua/chdata.lua. Each form says what they do in its Improve.

local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Mycelium = import('/mods/the_chthon/lua/mycelium.lua')
local Entity = import('/lua/sim/entity.lua').Entity
local Game = import('/lua/game.lua')
local ACUUnit = import('/lua/defaultunits.lua').ACUUnit
local ACUDeathWeapon = import('/lua/sim/defaultweapons.lua').ACUDeathWeapon

local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL
local COCOON = '/mods/the_chthon/units/CHL0009/CHL0009_mesh'
local HUSK = 0.5               -- share of the damage that gets through the cocoon
FORMS = { Hunter = 'chl0002', Mother = 'chl0003', Plague = 'chl0004' }

local Base = Hive.Planter(Chthon.Body(ACUUnit))

-- Her hands are for one thing at a time: she does not fight while she plants, or changes.
function HandsFree(Weapon) return ClassWeapon(Weapon) {
    OnFire = function(self)
        if not self.unit.BuildingUnit and not self.unit.WorkItem then Weapon.OnFire(self) end
    end,
} end

Queen = ClassUnit(Base) {
    GoreScale = 1.8,
    Working = 'build',
    Weapons = {
        Scythes = HandsFree(Chthon.Strike),
        Thorns = HandsFree(Chthon.Lob),
        DeathWeapon = ClassWeapon(ACUDeathWeapon) {},
    },
    Improve = {},

    OnCreate = function(self)
        Base.OnCreate(self)
        self:SetCapturable(false)
    end,

    OnStopBeingBuilt = function(self, builder, layer)
        Base.OnStopBeingBuilt(self, builder, layer)
        self:ForkThread(function(self) WaitTicks(5) self:Tell() end)
    end,

    -- the arm that the commanders of the others put away and take out
    ResetRightArm = function(self)
        self:SetImmobile(false)
    end,

    CreateEnhancementEffects = function(self, work)
        if FORMS[work] then return end
        self:Act(self.Working, 1, nil, true)
        self.Growing = {
            CreateAttachedEmitter(self, 'Torso', self.Army, Chthon.FX .. 'infected_emit.bp'):ScaleEmitter(1.4),
            CreateAttachedEmitter(self, 0, self.Army, Chthon.FX .. 'motes_emit.bp'),
        }
    end,

    CleanupEnhancementEffects = function(self, work)
        Base.CleanupEnhancementEffects(self, work)
        for _, e in self.Growing or {} do e:Destroy() end
        self.Growing = nil
        if not self.Dead and not self.Cocoon then self:Calm() end
    end,

    -- What every improvement can give, and then what is its own.
    CreateEnhancement = function(self, name)
        Base.CreateEnhancement(self, name)
        if FORMS[name] then
            self:ForkThread(self.Emerge, FORMS[name])
            return
        end
        local e = self.Blueprint.Enhancements[name]
        if not e then return end
        if e.NewHealth then
            self:SetMaxHealth(self:GetMaxHealth() + e.NewHealth)
            self:AdjustHealth(self, e.NewHealth)
        end
        if e.NewRegenRate then self:SetRegen(self.Blueprint.Defense.RegenRate + e.NewRegenRate) end
        if e.NewBuildRate then self:SetBuildRate(e.NewBuildRate) end
        if e.ProductionPerSecondMass then
            local eco = self.Blueprint.Economy
            self:SetProductionPerSecondMass(eco.ProductionPerSecondMass + e.ProductionPerSecondMass)
            self:SetProductionPerSecondEnergy(eco.ProductionPerSecondEnergy + e.ProductionPerSecondEnergy)
        end
        if self.Improve[name] then self.Improve[name](self, e) end
        Chthon.Burst(self.Army, self:GetPosition(), { 'hatch', 'mend' }, 2)
        self:Act('call', 1, 1.6)
        self:Tell()
    end,

    -- The chrysalis --------------------------------------------------------------------

    OnWorkBegin = function(self, work)
        if not Base.OnWorkBegin(self, work) then return false end
        if FORMS[work] then self:Enclose() end
        return true
    end,

    OnWorkFail = function(self, work)
        Base.OnWorkFail(self, work)
        self:Disclose()
    end,

    Enclose = function(self)
        self:Disclose()
        self.NPBusy = true
        local e = Entity()
        e.Army = self.Army
        e:SetMesh(COCOON, false)
        e:SetDrawScale(0.05)
        Warp(e, self:GetPosition())
        self.Trash:Add(e)
        self.Cocoon = e
        self:Act('call', 0.8)
        CreateEmitterAtEntity(e, self.Army, Chthon.FX .. 'spores_emit.bp'):ScaleEmitter(0.7)
        CreateEmitterAtEntity(e, self.Army, Chthon.FX .. 'motes_emit.bp')
        local p = self:GetPosition()
        self.NPPatch = Mycelium.Spread(self.Army, p[1], p[3], 7)
        self.CocoonThread = self:ForkThread(function(self)
            for k = 1, 20 do                -- it closes over her
                e:SetDrawScale(0.05 + 0.41 * k / 20)
                if k == 14 then self:HideBone(0, true) end
                WaitTicks(1)
            end
            local t = 0
            while not e:BeenDestroyed() do  -- and beats, faster and faster
                local w = self.WorkProgress or 0
                t = t + 0.18 + 0.5 * w
                e:SetDrawScale(0.46 * (1 + (0.012 + 0.03 * w) * math.sin(t)))
                WaitTicks(1)
            end
        end)
    end,

    -- it was called off
    Disclose = function(self)
        if not self.Cocoon then return end
        KillThread(self.CocoonThread)
        Chthon.Burst(self.Army, self:GetPosition(), { 'gore', 'gore_drops', 'hatch' }, 2)
        self.Cocoon:Destroy()
        self.Cocoon = nil
        Mycelium.Wither(self.NPPatch)
        self.NPPatch = nil
        self:ShowBone(0, true)
        self:Calm()
        self.NPBusy = false
    end,

    -- What comes out is another unit, in her place and with what she was carrying.
    Emerge = function(self, bp)
        local p, army = self:GetPosition(), self.Army
        local orders = Chthon.Orders(self)
        Game.IgnoreRestrictions(true)
        local new = CreateUnitHPR(bp, army, p[1], p[2], p[3], 0, self:GetHeading(), 0)
        Game.IgnoreRestrictions(false)
        if not new or new:BeenDestroyed() then self:Disclose() return end
        new:SetHealth(new, new:GetMaxHealth() * math.min(1, self:GetHealthPercent() + 0.35))
        if (self.VetExperience or 0) > 0 then new:AddVetExperience(self.VetExperience, true) end
        for _, stat in { 'KILLS', 'MASSKILLS' } do
            local n = self:GetStat(stat, 0).Value
            if n and n > 0 then new:SetStat(stat, n) end
        end
        if ArmyBrains[army].BrainType == 'Human' then
            new:SetCustomName(ArmyBrains[army].Nickname)
            Sync.ChthonChanged = Sync.ChthonChanged or {}
            table.insert(Sync.ChthonChanged, { army = army, old = self.EntityId, new = new.EntityId })
        end
        local ready = self.NPReady.SporeRain
        if ready then new.NPReady.SporeRain = ready end
        for id, on in self.NPAuto do if new:Skill(id) then new.NPAuto[id] = on end end
        Mycelium.Wither(self.NPPatch)
        Mycelium.Spread(army, p[1], p[3], 9, { seconds = 120 })
        Chthon.Burst(army, p, { 'gore', 'gore_drops', 'hatch', 'slag_flash', 'quake' }, 3)
        new:PlayUnitSound('CommanderArrival')
        new:ShakeCamera(40, 1.6, 0, 0.8)
        new:Act('call', 1, 1.6)
        new:ForkThread(function(u)
            for k = 1, 12 do
                Chthon.Size(u, 0.35 + k * 0.65 / 12)
                WaitTicks(1)
            end
            Chthon.Resume(u, orders)
        end)
        if Chthon.Hooks.Changed then Chthon.Hooks.Changed(self, new) end
        self:Destroy()
    end,

    OnDamage = function(self, instigator, amount, vector, damageType)
        if self.Cocoon then amount = amount * HUSK end
        Base.OnDamage(self, instigator, amount, vector, damageType)
    end,

    OnDestroy = function(self)
        Mycelium.Wither(self.NPPatch)
        self.NPPatch = nil
        Base.OnDestroy(self)
    end,

    OnKilled = function(self, instigator, type, overkill)
        self:Disclose()
        Base.OnKilled(self, instigator, type, overkill)
    end,

    -- The rain of spores: hers, whatever she becomes -----------------------------------

    Abilities = {
        SporeRain = {
            Use = function(self, a, x, z)
                if self.Cocoon or not Chthon.Sees(self.Army, x, z) then return false end
                self:PlayUnitSound('Cry')
                self:Act('call', 1, 1.6)
                self:ForkThread(self.Rain, a, x, z)
            end,
            Auto = function(self, a)
                local p = self:GetPosition()
                local seen = Chthon.Around(self.Army, GROUND, p[1], p[3], a.near, 'Enemy')
                local best, most = nil, a.crowd - 1
                for _, u in seen do
                    local q, n = u:GetPosition(), 0
                    for _, other in seen do
                        local r = other:GetPosition()
                        if VDist2Sq(q[1], q[3], r[1], r[3]) < 36 then n = n + 1 end
                    end
                    if n > most then best, most = q, n end
                end
                if best then return best[1], best[3] end
            end,
        },
    },

    Rain = function(self, a, x, z)
        WaitSeconds(0.7)
        local army, turn = self.Army, Random() * 6.28
        Mycelium.Spread(army, x, z, a.radius, { seconds = a.seconds })
        for k = 1, a.pods do
            if self:BeenDestroyed() then return end
            local b = turn + k * 6.28 / a.pods
            local px, pz = x + math.cos(b) * 3.2, z + math.sin(b) * 3.2
            local y = GetSurfaceHeight(px, pz)
            local pod = self:CreateProjectileAtBone('/mods/the_chthon/projectiles/CHPod/CHPod_proj.bp', 0)
            Warp(pod, Vector(px, y + 46, pz))
            pod:SetVelocity(0, -34, 0)
            pod.NPLanded = function(p)
                for _, u in Chthon.Struck(army, categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE, p[1], p[3], a.blast) do
                    Damage(self, p, u, a.damage, 'Normal')
                end
                for n = 1, a.young do
                    local c = n * 3.14 + b
                    Chthon.Fleeting(Chthon.Hatch('chl0101', army, p[1] + math.cos(c) * 0.8, p[3] + math.sin(c) * 0.8, self), a.life)
                end
            end
            WaitSeconds(0.35)
        end
    end,
}

-- One of her forms: she can plant what is of T2, and what is of T3 with an improvement.
Form = ClassUnit(Queen) {
    OnCreate = function(self)
        Queen.OnCreate(self)
        self:AddBuildRestriction(categories.CHTHON * categories.BUILTBYTIER3COMMANDER - categories.CHTHON * (categories.BUILTBYTIER2COMMANDER + categories.BUILTBYCOMMANDER))
    end,

    Elder = function(self)
        self:RemoveBuildRestriction(categories.CHTHON * categories.BUILTBYTIER3COMMANDER)
    end,

    -- Changes one of her weapons: `damage` and `range` as they are in the improvement.
    Sharpen = function(self, label, e, was)
        local w = self:GetWeaponByLabel(label)
        if e.NPDamage then w:AddDamageMod(w.Blueprint.Damage * (e.NPDamage - (was or 1))) end
        if e.NPReach then w:ChangeMaxRadius(w.Blueprint.MaxRadius + e.NPReach) end
        if e.NPRange then
            w:ChangeMaxRadius(e.NPRange)
            self:SetIntelRadius('Vision', math.max(self.Blueprint.Intel.VisionRadius, e.NPRange))
        end
    end,
}
