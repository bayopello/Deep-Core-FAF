local StructureUnit = import("/lua/defaultunits.lua").StructureUnit

NPB0201 = ClassUnit(StructureUnit) {
    OnCreate = function(self)
        StructureUnit.OnCreate(self)
        self.Trash:Add(CreateRotator(self, 'Saco', 'y', nil, 12, 12, 12))
    end,

    CreateTarmac = function(self) end,
}

TypeClass = NPB0201
