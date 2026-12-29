version = 3
-- Lo escribe tools/gen_mapa.py.
ScenarioInfo = {
    name = 'Deep Core',
    description = 'Co-op digging campaign for 1-8 players. Dig through a solid mountain, explore and claim its hidden rooms, crack the vault, beat the guardian and haul the Core back to the elevator. Digging makes noise, and noise wakes what lives down there. Rooms and Core move every game. Solo works, two or more players recommended. 10x10 or 20x20 in the options. Needs the Deep Core mod. Works with M28AI allies.',
    preview = '',
    map_version = 4,
    type = 'skirmish',
    starts = true,
    size = {1024, 1024},
    map = '/maps/nucleo_profundo/nucleo_profundo.scmap',
    save = '/maps/nucleo_profundo/nucleo_profundo_save.lua',
    script = '/maps/nucleo_profundo/nucleo_profundo_script.lua',
    norushradius = 0,
    Configurations = {
        ['standard'] = {
            teams = {
                { name = 'FFA', armies = {'ARMY_1','ARMY_2','ARMY_3','ARMY_4','ARMY_5','ARMY_6','ARMY_7','ARMY_8',} },
            },
            customprops = {
                ['ExtraArmies'] = STRING( 'ARMY_9 ARMY_10' ),
            },
        },
    },
}
