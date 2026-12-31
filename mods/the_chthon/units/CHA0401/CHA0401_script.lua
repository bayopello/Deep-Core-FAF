local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Sky = import('/mods/the_chthon/lua/sky.lua')
local Base = Hive.Hatched(Sky.Flyer)

local SWARM, WRATH = Data.Passive('cha0401', 'Swarm'), Data.Passive('cha0401', 'Wrath')
local PREY = categories.ALLUNITS - categories.UNTARGETABLE - categories.WALL - categories.INSIGNIFICANTUNIT

-- A nest that floats. It breeds wasps by itself, and sends them by itself at whatever
-- there is around it, on the ground and in the air.
CHA0401 = ClassUnit(Base) {
    GoreScale = 4,
    Weapons = { Spit = ClassWeapon(Chthon.Lob) {} },

    Abilities = {
        Point = {
            Use = function(self, a, x, z)
                self.NPPoint = { x = x, z = z, till = GetGameTimeSeconds() + a.seconds }
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Base.OnStopBeingBuilt(self, builder, layer)
        self.Wasps = {}
        self:ForkThread(self.Breed)
        self:ForkThread(self.Lead)
    end,

    Breed = function(self)
        while not self.Dead do
            WaitSeconds(SWARM.every)
            if table.getn(self.Wasps) < SWARM.most and not self:IsStunned() then
                local p = self:GetPosition('Door')
                local u = Chthon.Hatch('cha9001', self.Army, p[1], p[3], self)
                if u then
                    u:SetPosition({ p[1], p[2], p[3] }, true)
                    u.NPNest = self
                    table.insert(self.Wasps, u)
                end
            end
        end
    end,

    -- What there is to sting, the closest to the nest first, and never too many on the same one.
    Lead = function(self)
        local turn = 0
        while not self.Dead do
            WaitSeconds(0.8)
            for k = table.getn(self.Wasps), 1, -1 do
                if Chthon.Gone(self.Wasps[k]) then table.remove(self.Wasps, k) end
            end
            local n = table.getn(self.Wasps)
            if n > 0 and self:GetFireState() ~= 1 then
                local p, now = self:GetPosition(), GetGameTimeSeconds()
                local x, z, reach = p[1], p[3], SWARM.reach
                local point = self.NPPoint
                if point and point.till > now then x, z, reach = point.x, point.z, 18 else self.NPPoint, point = nil, nil end
                local prey = {}
                for _, u in Chthon.Around(self.Army, PREY, x, z, reach, 'Enemy') do
                    if not Chthon.Gone(u) then
                        local q, bp = u:GetPosition(), u.Blueprint
                        table.insert(prey, { u = u, d = VDist2(x, z, q[1], q[3]), most = math.max(3, math.ceil((bp.Economy.BuildCostMass or 50) / 120)), on = 0 })
                    end
                end
                table.sort(prey, function(a, b) return a.d < b.d or a.d == b.d and a.u.EntityId < b.u.EntityId end)
                local kept = {}
                for _, w in self.Wasps do
                    for _, e in prey do
                        if w.NPSting == e.u then e.on, kept[w.EntityId] = e.on + 1, true break end
                    end
                end
                turn = turn + 1
                for k, w in self.Wasps do
                    if not kept[w.EntityId] then
                        local new
                        for _, e in prey do
                            if e.on < e.most then new = e break end
                        end
                        new = new or prey[1]
                        if new then
                            new.on = new.on + 1
                            w.NPSting = new.u
                            IssueClearCommands({ w })
                            IssueAttack({ w }, new.u)
                        else
                            -- nobody: around the nest, or where it is told
                            w.NPSting = nil
                            local a, r = turn * 0.45 + k * 6.28 / n, point and 7 or 6 + math.mod(k, 3) * 2
                            IssueClearCommands({ w })
                            IssueMove({ w }, { x + math.cos(a) * r, p[2], z + math.sin(a) * r })
                        end
                    end
                end
            end
        end
    end,

    -- Without a nest they do not live long, and they know it.
    OnKilled = function(self, instigator, type, overkill)
        Base.OnKilled(self, instigator, type, overkill)
        for _, w in self.Wasps or {} do
            if not Chthon.Gone(w) then w:ForkThread(w.Madden, WRATH) end
        end
        self.Wasps = {}
    end,
}

TypeClass = CHA0401
