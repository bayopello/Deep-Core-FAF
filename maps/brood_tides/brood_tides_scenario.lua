version = 3
ScenarioInfo = {
    name = 'Brood Tides',
    description = 'Two shores and a deep sea between them, for two players: to try what flies and what swims. Works with any faction.',
    preview = '',
    map_version = 1,
    type = 'skirmish',
    starts = true,
    size = {256, 256},
    map = '/maps/brood_tides/brood_tides.scmap',
    save = '/maps/brood_tides/brood_tides_save.lua',
    script = '/maps/brood_tides/brood_tides_script.lua',
    norushradius = 50,
    Configurations = {
        ['standard'] = {
            teams = { { name = 'FFA', armies = {'ARMY_1','ARMY_2',} }, },
            customprops = { },
        },
    },
}
