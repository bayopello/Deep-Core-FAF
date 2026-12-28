local LandUnit = import("/lua/defaultunits.lua").MobileUnit

NPL0201 = ClassUnit(LandUnit) {
    OnCreate = function(self)
        LandUnit.OnCreate(self)
        self.Trash:Add(CreateRotator(self, 'Orbe', 'y', nil, 40, 40, 40))
    end,
}

TypeClass = NPL0201
