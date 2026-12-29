local HoverUnit = import("/lua/defaultunits.lua").MobileUnit

NPL0201 = ClassUnit(HoverUnit) {
    OnCreate = function(self)
        HoverUnit.OnCreate(self)
        self.Trash:Add(CreateRotator(self, 'Orbe', 'y', nil, 40, 40, 40))
        self.Trash:Add(CreateRotator(self, 'Anillo1', 'x', nil, 60, 60, 60))
    end,
}

TypeClass = NPL0201
