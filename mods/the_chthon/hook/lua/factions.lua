-- The Chthon, after the four of the game.
do
    local data = import('/mods/the_chthon/lua/faction.lua').Data()
    table.insert(Factions, data)
    local index = table.getn(Factions)
    FactionIndexMap[data.Key] = index
    FactionDesToKey[data.CampaignFileDesignator] = data.Key
    FactionInUnitBpToKey[data.FactionInUnitBp] = index
end
