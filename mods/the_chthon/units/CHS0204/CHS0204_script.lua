local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')
local Diver = Sea.Diver

local HULL = categories.NAVAL * categories.MOBILE - categories.UNTARGETABLE

-- It holds on to a hull from below, drinks, and goes wherever that goes.
CHS0204 = ClassUnit(Diver) {
    Weapons = { Eels = ClassWeapon(Sea.Eels) {}, Snap = Sea.Snapper() },

    Abilities = {
        Latch = {
            Use = function(self, a, x, z, target)
                if self.NPBusy or self.NPHost_ or Chthon.Gone(target) or not EntityCategoryContains(HULL, target) or (target.NPLatched or 0) >= a.most then return false end
                local p, q = self:GetPosition(), target:GetPosition()
                if VDist2(p[1], p[3], q[1], q[3]) > a.range then
                    self:Approach(a.range * 0.9, function()
                        if Chthon.Gone(target) then return end
                        local q = target:GetPosition()
                        return q[1], q[3]
                    end, function() self:Use('Latch', x, z, target) end)
                    return false
                end
                self:ForkThread(self.Hold, a, target)
            end,
            Auto = function(self, a)
                if self.NPHost_ or self.NPGoing or not Chthon.Free(self) then return end
                local p, best, most = self:GetPosition(), nil, 200
                -- the one it was sent for, or the one that is worth most around it
                local q = self:GetCommandQueue()[1]
                local sent = q and q.target
                if sent and IsUnit(sent) and not Chthon.Gone(sent) and EntityCategoryContains(HULL, sent) and IsEnemy(self.Army, sent.Army) and (sent.NPLatched or 0) < a.most then
                    q = sent:GetPosition()
                    if VDist2(p[1], p[3], q[1], q[3]) < a.sight then return q[1], q[3], sent end
                    return
                end
                for _, u in Chthon.Around(self.Army, HULL, p[1], p[3], a.sight, 'Enemy') do
                    local worth = not Chthon.Gone(u) and (u.NPLatched or 0) < a.most and u.Blueprint.Economy.BuildCostMass or 0
                    if worth > most then best, most = u, worth end
                end
                if best then
                    local q = best:GetPosition()
                    return q[1], q[3], best
                end
            end,
        },
    },

    Hold = function(self, a, host)
        self.NPHost_, self.NPBusy = host, true
        host.NPLatched = (host.NPLatched or 0) + 1
        local n, bp, me = host.NPLatched, host.Blueprint, self:GetPosition()
        self:SetImmobile(true)
        self:PlayUnitSound('Latch')
        self:Act('suck', 1, nil, true)
        Arsenal.Drag(host, a.slow / 100)
        -- where on the hull: each one in its place
        local side, along = (math.mod(n, 2) == 0 and 0.22 or -0.22) * (bp.SizeX or 1), (math.floor((n - 1) / 2) - 0.4) * 0.3 * (bp.SizeZ or 2)
        local x0, y0, z0, beat = me[1], me[2], me[3], 0
        while not self.Dead and not Chthon.Gone(host) do
            beat = beat + 1
            local q, h, t = host:GetPosition(), host:GetHeading(), math.min(1, beat / 8)
            local tx = q[1] + math.cos(h) * side + math.sin(h) * along
            local tz = q[3] - math.sin(h) * side + math.cos(h) * along
            local ty = q[2] - 0.35 - (bp.SizeY or 1) * 0.25
            self:SetPosition({ x0 + (tx - x0) * t, y0 + (ty - y0) * t, z0 + (tz - z0) * t }, true)
            self:SetOrientation(host:GetOrientation(), true)
            if beat > 8 and math.mod(beat, 10) == 0 then
                Damage(self, self:GetPosition(), host, a.drink, 'Normal')
                self:AdjustHealth(self, a.heal)
                if math.mod(beat, 20) == 0 then Chthon.Burst(self.Army, { tx, q[2], tz }, { 'gore_drops', 'foam' }, 0.8) end
            end
            local order = self:GetCommandQueue()[1]
            if order and order.commandType == 2 then break end          -- it has been called
            if host.Layer == 'Land' then break end
            WaitTicks(1)
        end
        if not host:BeenDestroyed() then
            host.NPLatched = math.max(0, (host.NPLatched or 1) - 1)
            Arsenal.Drag(host, -a.slow / 100)
        end
        self.NPHost_ = nil
        if self.Dead then return end
        self:Calm()
        self.NPBusy = false
        self:SetImmobile(false)
        self.NPReady.Latch = GetGameTimeSeconds() + 3
    end,
}

TypeClass = CHS0204
