local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local Clip = import('/mods/the_chthon/lua/arsenal.lua').Clip
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

CHB2303 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = {
        Bladder = ClassWeapon(Chthon.Lob) {
            OnFire = function(self)
                local unit, target, at = self.unit, self:GetCurrentTarget(), self:GetCurrentTargetPos()
                if unit.Dead or not (target or at) then return end
                Clip(unit, 'fire', 1)
                unit:ForkThread(function()
                    WaitSeconds(0.5)
                    if unit.Dead then return end
                    self:Throw('Muzzle', target, at)
                    self:PlaySound(self.Blueprint.Audio.Fire)
                end)
            end,
        },
    },
}

TypeClass = CHB2303
