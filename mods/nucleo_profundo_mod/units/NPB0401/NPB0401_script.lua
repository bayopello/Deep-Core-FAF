local StructureUnit = import("/lua/defaultunits.lua").StructureUnit

NPB0401 = ClassUnit(StructureUnit) {
    OnCreate = function(self)
        StructureUnit.OnCreate(self)
        self.Trash:Add(CreateRotator(self, 'Datos', 'y', nil, 30, 30, 30))
    end,

    -- no concrete floor: it stands on rock
    CreateTarmac = function(self) end,
}

TypeClass = NPB0401
