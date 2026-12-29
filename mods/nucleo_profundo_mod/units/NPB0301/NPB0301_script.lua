local StructureUnit = import("/lua/defaultunits.lua").StructureUnit

NPB0301 = ClassUnit(StructureUnit) {
    OnCreate = function(self)
        StructureUnit.OnCreate(self)
        self.Trash:Add(CreateRotator(self, 'Alma', 'y', nil, 20, 20, 20))
    end,

    -- no concrete floor: it stands on rock
    CreateTarmac = function(self) end,
}

TypeClass = NPB0301
