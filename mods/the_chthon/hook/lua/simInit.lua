-- The AIs do not know how to play the Chthon: one that got it, at random or by hand,
-- plays one of the other four.
local ChthonOnCreateArmyBrain = OnCreateArmyBrain

function OnCreateArmyBrain(index, brain, name, nickname)
    local info = ScenarioInfo.ArmySetup[name]
    local key = import('/mods/the_chthon/lua/faction.lua').KEY
    if info and not info.Human and not info.Civilian and info.Faction == import('/lua/factions.lua').FactionIndexMap[key] and not ScenarioInfo.ChthonBots then
        info.Faction = math.mod(index, 4) + 1
        SetArmyFactionIndex(index, info.Faction - 1)
        LOG('The Chthon: army ', index, ' is an AI, it plays faction ', info.Faction)
    end
    ChthonOnCreateArmyBrain(index, brain, name, nickname)
end
