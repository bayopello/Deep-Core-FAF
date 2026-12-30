local Hive = import('/mods/the_chthon/lua/hive.lua')
local MassCollectionUnit = import('/lua/defaultunits.lua').MassCollectionUnit
local Root = Hive.Grown(MassCollectionUnit)

CHB1103 = ClassUnit(Root) {
    OnProductionPaused = function(self)
        Root.OnProductionPaused(self)
        if self.Living then self.Living:SetRate(0) end
    end,

    OnProductionUnpaused = function(self)
        Root.OnProductionUnpaused(self)
        if self.Living then self.Living:SetRate(1) end
    end,
}

TypeClass = CHB1103
