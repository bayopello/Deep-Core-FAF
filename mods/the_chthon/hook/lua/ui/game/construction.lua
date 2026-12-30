
-- The icons of the improvements of the queen: the game knows them by the second letter.
local ChthonPrefix = GetEnhancementPrefix
function GetEnhancementPrefix(unitID, iconID)
    if string.lower(string.sub(unitID, 1, 2)) == 'ch' then return '/game/chthon-enhancements/' .. string.gsub(iconID, '^.*%-', '') end
    return ChthonPrefix(unitID, iconID)
end
