-- The Chthon in the lobby's list of factions, only while the mod is on. The host's
-- choice of mods reaches everybody, so the numbers of the factions always match.
local Faction = import('/mods/the_chthon/lua/faction.lua')

local ART = '/mods/the_chthon/textures/faction/'
local BUTTON = '/factionselector/' .. Faction.KEY

local function isOn()
    return import('/lua/mods.lua').GetSelectedMods()[Faction.UID]
end

-- The lobby asks for the art of each faction by its key, among the game's textures.
local function ownArt(name)
    local UIUtil = import('/lua/ui/uiutil.lua')
    local old = UIUtil[name]
    UIUtil[name] = function(file, a, b, c)
        if type(file) == 'string' and string.find(file, BUTTON, 1, true) then
            return ART .. string.gsub(string.sub(file, string.len('/factionselector/') + 1), '^/', '')
        elseif type(file) == 'string' and string.find(file, '/mods/', 1, true) == 1 then
            return file
        end
        return old(file, a, b, c)
    end
end

-- Which factions each slot offers: the lobby takes them from the map if it says.
local function offer(lobby)
    local old = lobby.UpdateAvailableSlots
    lobby.UpdateAvailableSlots = function(spots, scenario)
        local setup = scenario and scenario.Configurations and scenario.Configurations.standard
        if not setup then return old(spots, scenario) end
        local own = setup.factions
        setup.factions = {}
        for k = 1, spots do
            local list = {}
            for _, key in own and own[k] or { 'uef', 'aeon', 'cybran', 'seraphim' } do table.insert(list, key) end
            if isOn() then table.insert(list, Faction.KEY) end
            setup.factions[k] = list
        end
        local result = old(spots, scenario)
        setup.factions = own
        return result
    end
end

-- The AIs start with faction 5, that used to be "random"; the lobby takes any number
-- that is too high as random.
local function random(lobby)
    local old = lobby.GetAIPlayerData
    lobby.GetAIPlayerData = function(name, personality, slot)
        local data = old(name, personality, slot)
        if isOn() then data.Faction = 100 end
        return data
    end
end

function Add()
    local factions = import('/lua/factions.lua').Factions
    for _, f in factions do if f.Key == Faction.KEY then return end end
    table.insert(factions, Faction.Data())
    -- what was picked last time is kept as a number: without us, 5 is "random"
    local Prefs = import('/lua/user/prefs.lua')
    if not isOn() and (Prefs.GetFromCurrentProfile('LastFaction') or 1) > 4 then
        Prefs.SetToCurrentProfile('LastFaction', table.getn(factions) + 1)
    end
    ownArt('UIFile')
    import('/lua/ui/help/tooltips.lua').Tooltips['lob_chthon'] = {
        title = 'The Chthon',
        description = 'A hive that feeds on the battle. It plants its buildings, gives birth in litters, and what it kills works for it.',
    }
    -- the lobby is still loading now
    ForkThread(function()
        local path = '/lua/ui/lobby/lobby.lua'
        while not (__modules[path] and rawget(__modules[path], 'UpdateAvailableSlots')) do WaitFrames(1) end
        offer(__modules[path])
        random(__modules[path])
    end)
end
