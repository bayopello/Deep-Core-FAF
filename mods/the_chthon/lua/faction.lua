-- What the game needs to know about the Chthon as a faction: the lobby
-- (lua/AI/LobbyOptions/lobbyoptions.lua) and the match (hook/lua/factions.lua)
-- both take it from here.
local MOD = '/mods/the_chthon'

UID = '7c0de5a2-4b1f-4e0e-9d57-thechthon0004'
KEY = 'chthon'

local function icon(id) return MOD .. '/icons/units/' .. id .. '_icon.dds' end

function Data()
    return {
        Key = KEY,
        Category = 'CHTHON',
        FactionInUnitBp = 'Chthon',
        IsCustomFaction = true,
        DisplayName = 'Chthon',
        SoundPrefix = 'Cybran',
        InitialUnit = 'chl0001',
        CampaignFileDesignator = 'H',
        TransmissionLogColor = 'ffff9a4a',
        Icon = MOD .. '/textures/faction/icon.dds',
        VeteranIcon = '/game/veteran-logo_bmp/cybran-veteran_bmp.dds',
        SmallIcon = MOD .. '/textures/faction/small.dds',
        LargeIcon = MOD .. '/textures/faction/large.dds',
        TooltipID = 'lob_chthon',
        DefaultSkin = 'cybran',
        loadingMovie = '/movies/cybran_load.sfd',
        loadingColor = 'FFff9a4a',
        loadingTexture = '/cybran_load.dds',
        IdleEngTextures = { T1 = icon('CHL0105'), T2 = icon('CHL0208'), T3 = icon('CHL0309'), SCU = icon('CHL0301') },
        IdleFactoryTextures = {
            LAND = { icon('CHB0101'), icon('CHB0201'), icon('CHB0301') },
            AIR = { icon('CHB0102'), icon('CHB0202'), icon('CHB0302') },
            NAVAL = { icon('CHB0103'), icon('CHB0203'), icon('CHB0303') },
        },
        GAZ_UI_Info = { BuildingIdPrefixes = { 'chb' } },
    }
end
