-- What the weapons of the third version do besides hurting: hornets and leeches that hold on
-- and go to the next one, lightning, lances that go through, nails, needles that mark, dust
-- that is contagious, shells that open in the air, worms, and pods with creatures inside.
-- Every projectile of theirs takes its class from here, by its name without the CH.

local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Spit = import('/mods/the_chthon/lua/chspit.lua').Spit
local Entity = import('/lua/sim/entity.lua').Entity
local VizMarker = import('/lua/sim/vizmarker.lua').VizMarker
local Weapon = import('/lua/sim/weapon.lua').Weapon

local MOD = '/mods/the_chthon'
local FX = Chthon.FX
local gone = Chthon.Gone
local getn, insert, remove = table.getn, table.insert, table.remove

local PLANES = categories.AIR * categories.MOBILE - categories.UNTARGETABLE
local GROUND = categories.ALLUNITS - categories.AIR - categories.UNTARGETABLE - categories.WALL
local HEAVY = categories.EXPERIMENTAL + categories.COMMAND

local function hits(kind) return kind == 'Unit' or kind == 'UnitAir' end

-- 1. What holds on ---------------------------------------------------------------------
-- `how`: mesh and scale (what is seen on the victim), bites, gap (ticks between them),
-- damage (each one), reach (how far it goes for another victim, when one dies), slow
-- (share of its speed each one takes, up to half) and prey (what it goes for).

local function slowed(u)
    local n = u.NPDrag or 0
    u:SetSpeedMult(math.max(0.5, 1 - n))
end

-- Slows it by a share more (or less) of its speed.
function Drag(u, share)
    if gone(u) then return end
    u.NPDrag = math.max(0, (u.NPDrag or 0) + share)
    slowed(u)
end

local function another(how, army, from, not_)
    local seen = {}
    for _, u in Chthon.Struck(army, how.prey, from[1], from[3], how.reach) do
        if u ~= not_ and math.abs(u:GetPosition()[2] - from[2]) < how.reach then insert(seen, u) end
    end
    return (Chthon.Nearest(seen, from[1], from[3]))
end

function Cling(army, owner, target, how)
    if (how.damage or 0) <= 0 then return end        -- somebody took its sting on the way
    local e = Entity()
    e.Army = army
    e:SetMesh(how.mesh, false)
    e:SetDrawScale(how.scale)
    local function hold(u)
        local bp = u.Blueprint
        e:AttachTo(u, -1)
        e:SetParentOffset(Vector((Random() - 0.5) * (bp.SizeX or 1) * 0.7, (bp.SizeY or 0.6) * (0.4 + 0.4 * Random()), (Random() - 0.5) * (bp.SizeZ or 1) * 0.7))
        if how.slow then
            u.NPDrag = (u.NPDrag or 0) + how.slow
            slowed(u)
        end
    end
    local function free(u)
        if e:BeenDestroyed() then return end
        e:DetachFrom()
        if how.slow and not gone(u) then
            u.NPDrag = math.max(0, (u.NPDrag or 0) - how.slow)
            slowed(u)
        end
    end
    ForkThread(function()
        local left, last = how.bites, table.copy(target:GetPosition())
        if gone(target) then target = another(how, army, last, target) else hold(target) end
        while left > 0 and target do
            WaitTicks(how.gap)
            if e:BeenDestroyed() then return end
            if gone(target) then
                -- it does not waste itself on the dead: to the next one
                if not target:BeenDestroyed() then last = table.copy(target:GetPosition()) end
                free(target)
                local new = another(how, army, last, target)
                if new then
                    for k = 1, 5 do
                        if gone(new) then break end
                        local q = new:GetPosition()
                        Warp(e, Vector(last[1] + (q[1] - last[1]) * k / 5, last[2] + (q[2] - last[2]) * k / 5 + 0.8 * k * (5 - k) / 6, last[3] + (q[3] - last[3]) * k / 5))
                        WaitTicks(1)
                    end
                    if not gone(new) then hold(new) end
                end
                target = new
            else
                last = table.copy(target:GetPosition())
                left = left - 1
                Damage(gone(owner) and e or owner, last, target, how.damage, 'Normal')
                if math.mod(left, 2) == 0 then CreateEmitterAtEntity(e, army, FX .. 'gore_drops_emit.bp'):ScaleEmitter(0.35) end
                if gone(target) then WaitTicks(1) end
            end
        end
        if target then free(target) end
        e:Destroy()
    end)
end

local STING, SUCK = Data.Passive('chl0209', 'Sting'), Data.Passive('chb2304', 'Hold')

-- It does nothing to the armour when it lands: it bites, four times.
Hornet = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        local army, owner, p = self.Army, self.NPOwner, table.copy(self:GetPosition())
        if kind ~= 'Shield' then
            local all = self.DamageData.DamageAmount
            self.DamageData.DamageAmount = 0
            local how = { mesh = MOD .. '/units/CHX0008/CHX0008_mesh', scale = 0.34, bites = STING.bites, gap = 6, damage = all / STING.bites, reach = STING.reach, prey = GROUND }
            local victim = hits(kind) and target or another(how, army, p)
            if victim and IsEnemy(army, victim.Army) then Cling(army, owner, victim, how) end
        end
        Spit.OnImpact(self, kind, target)
    end,
}

Leech = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        if hits(kind) and target and not gone(target) then
            Cling(self.Army, self.NPOwner, target, { mesh = MOD .. '/units/CHX0005/CHX0005_mesh', scale = 0.34, bites = SUCK.bites, gap = 5, damage = SUCK.damage, reach = SUCK.reach, slow = SUCK.slow / 100, prey = PLANES })
        end
        Spit.OnImpact(self, kind, target)
    end,
}

-- 2. Lightning --------------------------------------------------------------------------

local STORM = Data.Passive('chl0308', 'Storm')

Rod = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        if hits(kind) and target and not gone(target) then
            target.NPRod = GetGameTimeSeconds() + STORM.rod
            local e = CreateAttachedEmitter(target, -1, self.Army, FX .. 'static_emit.bp')
            target.Trash:Add(e)
            ForkThread(function() WaitSeconds(STORM.rod) e:Destroy() end)
        end
        Spit.OnImpact(self, kind, target)
    end,
}

local function bolt(army, a, bone, b)
    AttachBeamEntityToEntity(a, bone, b, -1, army, FX .. 'bolt_beam.bp')
    CreateEmitterAtEntity(b, army, FX .. 'spark_emit.bp')
end

-- From `unit` to its target, and from there to whatever is close: the ones with a rod
-- in them call it from further away, and get all of it.
Bolt = bolt
function Lightning(unit, bone, target, damage, prey, jumps)
    local army, struck, at = unit.Army, { [target.EntityId] = true }, target
    bolt(army, unit, bone, target)
    Damage(unit, unit:GetPosition(), target, damage, 'Normal')
    unit:ForkThread(function(unit)
        for _ = 1, jumps do
            WaitTicks(1)
            if unit.Dead or at:BeenDestroyed() then return end
            local p, now, best, score = at:GetPosition(), GetGameTimeSeconds(), nil, nil
            for _, u in Chthon.Struck(army, prey, p[1], p[3], STORM.far) do
                if not struck[u.EntityId] then
                    local q = u:GetPosition()
                    local d, rod = VDist3(p, q), (u.NPRod or 0) > now
                    if d <= (rod and STORM.far or STORM.near) then
                        local s = d + (rod and 0 or 100)
                        if not score or s < score then best, score = u, s end
                    end
                end
            end
            if not best then return end
            struck[best.EntityId] = true
            bolt(army, at, -1, best)
            Damage(unit, p, best, damage * ((best.NPRod or 0) > now and 1 or STORM.weak / 100), 'Normal')
            at = best
        end
    end)
end

-- 3. What goes through, and what stays in ----------------------------------------------------

local PIERCE = Data.Passive('chl0306', 'Pierce')

-- The weapon that throws them. The bones of a Pike need to know who, and from where.
Marrow = ClassWeapon(Chthon.Lob) {
    Throw = function(self, bone, target, at, exact)
        local proj = Chthon.Lob.Throw(self, bone, target, at, exact)
        if proj then proj.NPGun, proj.NPFrom = self, table.copy(self.unit:GetPosition()) end
        return proj
    end,
}

-- A bone: it comes out of the other side with a bit less strength, and goes on.
Pike = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        local p, vx, vy, vz = table.copy(self:GetPosition()), self:GetVelocity()
        local gun, from, left, damage = self.NPGun, self.NPFrom, self.NPLeft or PIERCE.most, self.DamageData.DamageAmount
        Spit.OnImpact(self, kind, target)
        if kind ~= 'Unit' or not target or left <= 1 or not gun or gone(gun.unit) then return end
        local v = math.sqrt(vx * vx + vz * vz)
        if v < 0.01 then return end
        local bp = target.Blueprint
        local out = math.max(bp.SizeX or 1, bp.SizeZ or 1) * 0.5 + 0.7
        local x, z = p[1] + vx / v * out, p[3] + vz / v * out
        if VDist2(x, z, from[1], from[3]) > PIERCE.range then return end
        local proj = gun:CreateProjectileForWeapon(gun.Blueprint.NPBones[1])
        if not proj or proj:BeenDestroyed() then return end
        Warp(proj, Vector(x, math.max(p[2], GetSurfaceHeight(x, z) + 0.5), z))
        proj:SetBallisticAcceleration(0)
        proj:SetVelocity(vx * 10, 0, vz * 10)
        proj.NPGun, proj.NPFrom, proj.NPLeft, proj.NPOwner = gun, from, left - 1, gun.unit
        proj.DamageData.DamageAmount = damage * (1 - PIERCE.less / 100)
    end,
}

-- Held to the ground for a moment. Nothing holds commanders or experimentals.
function Pin(target, army, seconds)
    if gone(target) or target.NPPinned or not EntityCategoryContains(categories.MOBILE * categories.LAND - HEAVY - categories.UNTARGETABLE, target) then return end
    target.NPPinned = true
    target:SetSpeedMult(0.02)
    CreateEmitterOnEntity(target, army, FX .. 'spit_dust_emit.bp'):ScaleEmitter(0.6)
    target:ForkThread(function(self)
        WaitSeconds(seconds)
        self.NPPinned = nil
        self:SetSpeedMult(1 - 0.14 * (self.NPStone or 0))
    end)
end

local NAILS = Data.Passive('chb2301', 'Nails')

Nail = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        if kind == 'Unit' and target then Pin(target, self.Army, EntityCategoryContains(categories.TECH3, target) and NAILS.big or NAILS.seconds) end
        Spit.OnImpact(self, kind, target)
    end,
}

local MARK = Data.Passive('chl0307', 'Mark')

-- The needle that marks: whatever has some of them in it is seen by all, and each new one
-- hurts more.
Needle = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        if hits(kind) and target and not gone(target) then
            local now, army = GetGameTimeSeconds(), self.Army
            local m = target.NPMark
            if not m or m.till < now then
                m = { n = 0, till = now + MARK.seconds }
                target.NPMark = m
                local e = CreateAttachedEmitter(target, -1, army, FX .. 'marked_emit.bp')
                target.Trash:Add(e)
                target:ForkThread(function(u)
                    while not u.Dead and u.NPMark == m and m.till > GetGameTimeSeconds() do
                        local p = u:GetPosition()
                        VizMarker({ X = p[1], Z = p[3], Radius = 3, LifeTime = 1.2, Army = army, Omni = false, Radar = false, Vision = true, WaterVision = false })
                        WaitSeconds(1)
                    end
                    e:Destroy()
                    if u.NPMark == m then u.NPMark = nil end
                end)
            end
            self.DamageData.DamageAmount = self.DamageData.DamageAmount * (1 + MARK.more / 100 * m.n)
            m.n, m.till = math.min(MARK.most, m.n + 1), now + MARK.seconds
            if self.NPPin then
                if EntityCategoryContains(HEAVY, target) then target:SetSpeedMult(0.6) target:ForkThread(function(u) WaitSeconds(self.NPPin) u:SetSpeedMult(1) end) else Pin(target, army, self.NPPin) end
            end
        end
        Spit.OnImpact(self, kind, target)
    end,
}

-- 4. In the air: dust ---------------------------------------------------------------------------

local DUST = Data.Passive('chb2204', 'Dust')

-- It goes on hurting for a while, and passes to the planes that fly beside it.
function Choke(target, army, owner, seconds)
    if gone(target) or not EntityCategoryContains(PLANES, target) or not IsEnemy(army, target.Army) then return end
    local now = GetGameTimeSeconds()
    local c = target.NPChoke
    if c then
        c.till = math.max(c.till, now + seconds)
        return
    end
    c = { till = now + seconds }
    target.NPChoke = c
    local e = CreateAttachedEmitter(target, -1, army, FX .. 'choke_emit.bp')
    target.Trash:Add(e)
    target:ForkThread(function(u)
        local beat = 0
        while c.till > GetGameTimeSeconds() do
            WaitTicks(5)
            if u.Dead then return end
            beat = beat + 1
            Damage(not gone(owner) and owner or nil, u:GetPosition(), u, DUST.damage * 0.5, 'Normal')
            if u.Dead then return end
            if math.mod(beat, 2) == 0 then
                local left, p = c.till - GetGameTimeSeconds() - 1, u:GetPosition()
                if left > 1 then
                    for _, other in Chthon.Struck(army, PLANES, p[1], p[3], DUST.near) do
                        if other ~= u and not other.NPChoke then Choke(other, army, owner, left) end
                    end
                end
            end
        end
        e:Destroy()
        u.NPChoke = nil
    end)
end

-- Bursts on the plane, or where the plane should have been.
Puff = ClassProjectile(Spit) {
    Fuse = function(self, seconds)
        self:ForkThread(function(self)
            WaitSeconds(seconds)
            if not self:BeenDestroyed() then self:OnImpact('Air') end
        end)
    end,

    OnImpact = function(self, kind, target)
        if self.NPDone then return end
        self.NPDone = true
        local p = self:GetPosition()
        for _, u in Chthon.Struck(self.Army, PLANES, p[1], p[3], DUST.radius) do
            if math.abs(u:GetPosition()[2] - p[2]) < DUST.radius + 1 then Choke(u, self.Army, self.NPOwner, DUST.seconds) end
        end
        Spit.OnImpact(self, kind, target)
    end,
}

-- 5. What opens on the way ---------------------------------------------------------------------------

local SOW = Data.Passive('chb2302', 'Sow')

-- The shell of the Sower, that is a crowd before it lands.
Sowing = ClassProjectile(Spit) {
    Opens = function(self, seconds, x, z)
        self:ForkThread(function(self)
            WaitSeconds(seconds)
            if self:BeenDestroyed() then return end
            local p, army = table.copy(self:GetPosition()), self.Army
            Chthon.Burst(army, p, { 'acid_flash', 'hatch', 'spores' }, 4)
            if self.Blueprint.Audio.Impact then self:PlaySound(self.Blueprint.Audio.Impact) end
            local turn = Random() * 6.28
            for k = 1, SOW.seeds do
                -- spread evenly: each one further out than the one before
                local a, r = turn + k * 2.4, SOW.radius * math.sqrt((k - 0.5) / SOW.seeds)
                local tx, tz = x + math.cos(a) * r + (Random() - 0.5) * 3, z + math.sin(a) * r + (Random() - 0.5) * 3
                local seed = self:CreateChildProjectile(MOD .. '/projectiles/CHSeedling/CHSeedling_proj.bp')
                local t = 1.5 + Random() * 0.9
                seed.NPOwner = self.NPOwner
                seed.DamageData = self.DamageData
                seed:SetBallisticAcceleration(-20)
                seed:SetVelocity((tx - p[1]) / t, (GetSurfaceHeight(tx, tz) - p[2]) / t + 10 * t, (tz - p[3]) / t)
            end
            self:Destroy()
        end)
    end,
}

-- 6. What comes from below, and what goes up for the great missiles ---------------------------------------

Worm = ClassProjectile(Spit) {}

Biter = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        if kind == 'Projectile' and target and not target:BeenDestroyed() and not self.NPFed then
            self.NPFed = true
            local owner, p = self.NPOwner, table.copy(self:GetPosition())
            local prize = Data.Passive('chb4302', 'Feast').mass
            ArmyBrains[self.Army]:GiveResource('MASS', prize)
            Chthon.Burst(self.Army, p, { 'gore', 'slag_flash', 'slag_drops', 'spores' }, 5)
            ForkThread(function()       -- whatever is left of it, it eats
                WaitTicks(2)
                if not target:BeenDestroyed() then target:Destroy() end
            end)
        end
        Spit.OnImpact(self, kind, target)
    end,
}

-- An egg with creatures inside: what is done with them when it lands, the one that threw it
-- says (NPOpens: position, whether a shield stopped it).
Brood = ClassProjectile(Spit) {
    OnImpact = function(self, kind, target)
        local p, opens = table.copy(self:GetPosition()), self.NPOpens
        self.NPOpens = nil
        Spit.OnImpact(self, kind, target)
        if opens then opens(p, kind == 'Shield') end
    end,
}

-- 7. The silos ------------------------------------------------------------------------------------------
-- A weapon that shoots what it has stored. The unit does it: Launch(weapon, target, at).

Silo = ClassWeapon(Weapon) {
    OnFire = function(self)
        local unit, nuke = self.unit, self.Blueprint.NukeWeapon
        if unit.Dead or unit:GetFractionComplete() < 1 or unit.NPLaunching then return end
        if (nuke and unit:GetNukeSiloAmmoCount() or unit:GetTacticalSiloAmmoCount()) < 1 then return end
        local target, at = self:GetCurrentTarget(), self:GetCurrentTargetPos()
        if not target and not at then return end
        if unit:Launch(self, target, at and table.copy(at)) == false then return end
        if nuke then unit:RemoveNukeSiloAmmo(1) else unit:RemoveTacticalSiloAmmo(1) end
        if self.Blueprint.Audio.Fire then self:PlaySound(self.Blueprint.Audio.Fire) end
    end,
}

-- The Great Spore leaves: from a building or from the back of something that swims. `seed` is
-- the bone that is not there afterwards, and `bone` where it leaves from.
function Germinate(self, weapon, target, at, bone, seed, clip)
    if not at then at = table.copy(target:GetPosition()) end
    self.NPLaunching = true
    if seed then self:ShowBone(seed, true) end
    if clip then clip(self) end
    self:NukeCreatedAtUnit()
    -- the warning that everybody gets
    local ally = GetFocusArmy() == -1 or IsAlly(self.Army, GetFocusArmy())
    if ally or self.Blueprint.Audio.NuclearLaunchDetected then
        Sync.NukeLaunchData = Sync.NukeLaunchData or {}
        insert(Sync.NukeLaunchData, { army = self.Army - 1, location = ally and at or nil })
    end
    self:ForkThread(function(self)
        WaitSeconds(1.5)
        if self.Dead then return end
        if seed then self:HideBone(seed, true) end
        Chthon.Burst(self.Army, self:GetPosition(bone), { 'spores', 'hatch', 'acid_ring', 'quake' }, 5)
        self:ShakeCamera(60, 2, 0, 1)
        local seed = weapon:CreateProjectileForWeapon(bone)
        if seed and not seed:BeenDestroyed() then
            seed.InnerRing, seed.OuterRing = nil, nil
            seed:SetNewTargetGround(Vector(at[1], at[2], at[3]))
            seed:SetOrientation(import('/lua/utilities.lua').OrientFromDir(Vector(0, 1, 0.001)), true)      -- straight up, whatever the bone says
            seed:SetVelocity(0, 0.1, 0)
        end
        WaitSeconds(3.5)
        self.NPLaunching = nil
    end)
end

-- One of the clips of a building, on top of the one it always plays.
function Clip(unit, name, rate)
    if unit.NPClipping then unit.NPClipping:Destroy() end
    local id = unit.UnitId
    id = string.upper(id)
    unit.NPClipping = CreateAnimator(unit)
    unit.NPClipping:SetPrecedence(20)
    unit.NPClipping:PlayAnim(MOD .. '/units/' .. id .. '/' .. id .. '_a' .. name .. '.sca', false):SetRate(rate or 1)
    unit.Trash:Add(unit.NPClipping)
    return unit.NPClipping
end

-- Turns a bone of a building until it looks at a place, at so many degrees a second, and
-- waits until it is there.
function Face(unit, bone, x, z, speed)
    local p = unit:GetPosition()
    local turn = math.mod(math.deg(math.atan2(x - p[1], z - p[3]) - unit:GetHeading()) + 540, 360) - 180
    if not unit.NPNeck then
        unit.NPNeck, unit.NPLooks = CreateRotator(unit, bone, 'y', 0, speed, 60, speed), 0
        unit.Trash:Add(unit.NPNeck)
    end
    local way = math.abs(math.mod(turn - unit.NPLooks + 540, 360) - 180)
    unit.NPLooks = turn
    unit.NPNeck:SetGoal(turn)
    WaitSeconds(0.1 + way / speed)
end
