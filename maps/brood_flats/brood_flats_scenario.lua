version = 3
ScenarioInfo = {
    name = 'Brood Flats',
    description = 'A small flat battlefield for two players, open enough to try every creature and building of the Chthon. Works with any faction and with AIs.',
    preview = '',
    map_version = 1,
    type = 'skirmish',
    starts = true,
    size = {256, 256},
    map = '/maps/brood_flats/brood_flats.scmap',
    save = '/maps/brood_flats/brood_flats_save.lua',
    script = '/maps/brood_flats/brood_flats_script.lua',
    norushradius = 50,
    Configurations = {
        ['standard'] = {
            teams = { { name = 'FFA', armies = {'ARMY_1','ARMY_2',} }, },
            customprops = { },
        },
    },
}
