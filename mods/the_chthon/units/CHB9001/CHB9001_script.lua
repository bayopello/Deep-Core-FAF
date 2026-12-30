-- Nobody sees it: it is what makes a seed grow by itself (lua/hive.lua).
local Unit = import('/lua/sim/unit.lua').Unit

CHB9001 = ClassUnit(Unit) {
    OnCreate = function(self)
        Unit.OnCreate(self)
        self:SetCollisionShape('None')
        self:HideBone(0, true)
        self:SetDoNotTarget(true)
        self:SetCanTakeDamage(false)
        self:SetCapturable(false)
        self:SetReclaimable(false)
    end,

    CreateWreckage = function(self) end,
    CreateBuildEffects = function(self, built, order) end,
}

TypeClass = CHB9001
