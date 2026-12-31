-- The Sower: it turns to where it is going to shoot, and its shell opens on the way.
local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Arsenal = import('/mods/the_chthon/lua/arsenal.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

local SOW = Data.Passive('chb2302', 'Sow')

CHB2302 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = {
        Horn = ClassWeapon(Chthon.Lob) {
            OnFire = function(self)
                local unit, target, at = self.unit, self:GetCurrentTarget(), self:GetCurrentTargetPos()
                if unit.Dead or unit.Aiming or not (target or at) then return end
                unit.Aiming = true
                unit:ForkThread(unit.Sow, self, target, at and table.copy(at))
            end,
        },
    },

    Sow = function(self, gun, target, at)
        local q = target and not target:BeenDestroyed() and target:GetPosition() or at
        Arsenal.Face(self, 'Yaw', q[1], q[3], 45)
        if self.Dead then return end
        Arsenal.Clip(self, 'fire', 1)
        WaitSeconds(0.38)
        if self.Dead then return end
        local shell = gun:Throw('Muzzle', target, at or q)
        if shell and not shell:BeenDestroyed() then shell:Opens(math.max(0.5, shell.NPTime - SOW.before), shell.NPGoal[1], shell.NPGoal[3]) end
        gun:PlaySound(gun.Blueprint.Audio.Fire)
        self:ShakeCamera(60, 2, 0, 0.6)
        WaitSeconds(0.8)
        self.Aiming = nil
    end,
}

TypeClass = CHB2302
