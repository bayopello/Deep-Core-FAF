local StructureUnit = import("/lua/defaultunits.lua").StructureUnit

NPB0101 = ClassUnit(StructureUnit) {
    OnCreate = function(self)
        StructureUnit.OnCreate(self)
        self.Trash:Add(CreateRotator(self, 'Orbe', 'y', nil, 25, 25, 25))
        self.Trash:Add(CreateRotator(self, 'Anillo1', 'x', nil, 35, 35, 35))
        self.Trash:Add(CreateRotator(self, 'Anillo2', 'z', nil, 50, 50, -50))
    end,

    -- no concrete floor: it stands on rock
    CreateTarmac = function(self) end,
}

TypeClass = NPB0101
