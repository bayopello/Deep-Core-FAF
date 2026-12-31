local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Mycelium = import('/mods/the_chthon/lua/mycelium.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')
local Swimmer = Sea.Swimmer

-- A reef with two mouths. It can crawl up a beach, very slowly, and put down roots there.
CHS0201 = ClassUnit(Swimmer) {
    GoreScale = 2.4,
    Weapons = {
        Front = ClassWeapon(Chthon.Lob) {},
        Back = ClassWeapon(Chthon.Lob) {},
        Eels = ClassWeapon(Sea.Eels) {},
        Snap = Sea.Snapper(),
    },

    Abilities = {
        Beach = {
            Use = function(self, a, x, z)
                if self.Rooted then
                    self:Rise()
                    return
                end
                if self.NPBusy then return false end
                x, z = self:Shallows(x, z, a.deep)
                if not x then return false end          -- there is no shore near there
                if self.NPGoing then KillThread(self.NPGoing) end
                self.NPGoing = self:ForkThread(self.Crawl, a, x, z)
            end,
        },
    },

    -- It goes, and where it stops, or close enough, it takes root. Any other order stops it.
    Crawl = function(self, a, x, z)
        Chthon.Go(self, x, z)
        WaitTicks(5)
        while true do
            local p = self:GetPosition()
            local d = VDist2(p[1], p[3], x, z)
            if d < 1.5 or d < 7 and self:IsIdleState() then break end
            if self:IsIdleState() or not Chthon.Idle(self) then self.NPGoing = nil return end
            WaitTicks(4)
        end
        self.NPGoing = nil
        self:Settle(a)
    end,

    -- The closest place to there where the bottom can be reached.
    Shallows = function(self, x, z, deep)
        for r = 0, 24, 2 do
            local best, least
            for k = 0, r > 0 and 15 or 0 do
                local a = k * 0.3927
                local tx, tz = x + math.sin(a) * r, z + math.cos(a) * r
                local d = GetSurfaceHeight(tx, tz) - GetTerrainHeight(tx, tz)
                if d <= deep - 0.4 and (not least or math.abs(d - 1.4) < least) then best, least = { tx, tz }, math.abs(d - 1.4) end
            end
            if best then return best[1], best[2] end
        end
    end,

    OnCreate = function(self)
        Swimmer.OnCreate(self)
        self:HideBone('Anchors', true)
    end,

    LayerChangeTrigger = function(self, new, old)
        self:SetSpeedMult(new == 'Land' and (self.Blueprint.Physics.LandSpeedMultiplier or 0.4) or 1)
    end,

    OnLayerChange = function(self, new, old)
        Swimmer.OnLayerChange(self, new, old)
        self:LayerChangeTrigger(new, old)
    end,

    -- Where it can: the bottom has to be close.
    Settle = function(self, a)
        local p = self:GetPosition()
        if self.Dead or self.Rooted or GetSurfaceHeight(p[1], p[3]) - GetTerrainHeight(p[1], p[3]) > a.deep then return end
        self.Rooted = true
        IssueClearCommands({ self })
        self:SetImmobile(true)
        self:ShowBone('Anchors', true)
        self:PlayUnitSound('Root')
        Chthon.Burst(self.Army, p, { 'rock', 'spit_dust', 'hatch', 'foam' }, 2.4)
        self.NPPatch = Mycelium.Spread(self.Army, p[1], p[3], a.radius)
        self.NPFury = self.NPFury * a.fury
        for _, label in { 'Front', 'Back' } do
            local w = self:GetWeaponByLabel(label)
            w:ChangeMaxRadius(w.Blueprint.MaxRadius + a.further)
        end
        self:SetIntelRadius('Vision', self.Blueprint.Intel.VisionRadius + 10)
        self:SetRegenRate((self.Blueprint.Defense.RegenRate or 0) + a.heal)
        self.Settled = a
        self:ForkThread(function(self)
            WaitSeconds(1.5)
            while self.Rooted and not self.Dead do
                WaitTicks(5)
                local q = self:GetCommandQueue()[1]
                if q and (q.commandType == 2 or q.commandType == 15) then self:Rise() end       -- sent somewhere
            end
        end)
    end,

    Rise = function(self)
        local a = self.Settled
        if not self.Rooted or self.Dead then return end
        self.Rooted = nil
        self:HideBone('Anchors', true)
        self:PlayUnitSound('Root')
        Chthon.Burst(self.Army, self:GetPosition(), { 'rock', 'spit_dust', 'foam' }, 2)
        Mycelium.Wither(self.NPPatch)
        self.NPPatch = nil
        self.NPFury = self.NPFury / a.fury
        for _, label in { 'Front', 'Back' } do
            local w = self:GetWeaponByLabel(label)
            w:ChangeMaxRadius(w.Blueprint.MaxRadius)
        end
        self:SetIntelRadius('Vision', self.Blueprint.Intel.VisionRadius)
        self:SetRegenRate(self.Blueprint.Defense.RegenRate or 0)
        self:SetImmobile(false)
    end,

    OnDamage = function(self, instigator, amount, vector, damageType)
        if self.Rooted then amount = amount * (1 - self.Settled.share / 100) end
        Swimmer.OnDamage(self, instigator, amount, vector, damageType)
    end,

    OnKilled = function(self, instigator, type, overkill)
        Mycelium.Wither(self.NPPatch)
        self.NPPatch = nil
        Swimmer.OnKilled(self, instigator, type, overkill)
    end,
}

TypeClass = CHS0201
