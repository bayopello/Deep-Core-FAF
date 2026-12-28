-- The map's own lobby options. `default` is the position inside `values`.
options = {
    {
        default = 1, label = "Mode", key = 'NPModo', pref = 'DeepCore_Mode',
        help = "Standard has no time limit. In Rush the mountain collapses when the timer ends; each Archive claimed adds 2 minutes",
        values = {
            { text = "Standard", help = "No time limit", key = 0 },
            { text = "Rush: 30 minutes", help = "Get the Core out in time", key = 30 },
            { text = "Rush: 25 minutes", help = "Get the Core out in time", key = 25 },
            { text = "Rush: 20 minutes", help = "For people who know the map", key = 20 },
        },
    },
    {
        default = 2, label = "Difficulty", key = 'NPDificultad', pref = 'DeepCore_Difficulty',
        help = "How strong attacks, nests and the guardian are. They also grow with the number of players",
        values = {
            { text = "Easy", help = "A third fewer enemies", key = 1 },
            { text = "Normal", help = "The intended strength", key = 2 },
            { text = "Hard", help = "40 % more enemies", key = 3 },
            { text = "Nightmare", help = "Almost twice the enemies", key = 4 },
        },
    },
    {
        default = 2, label = "Action", key = 'NPRitmo', pref = 'DeepCore_Pace',
        help = "How often something breaks through the walls, even if nobody digs",
        values = {
            { text = "Calm", help = "A breach every 2-3 minutes", key = 0.6 },
            { text = "Normal", help = "A breach every 75-115 seconds", key = 1 },
            { text = "Intense", help = "A breach every 45-70 seconds", key = 1.6 },
        },
    },
    {
        default = 2, label = "Digging noise", key = 'NPRuido', pref = 'DeepCore_Noise',
        help = "How fast the noise bar fills",
        values = {
            { text = "Low (x0.6)", help = "More time between nest attacks", key = 0.6 },
            { text = "Normal (x1)", help = "The intended noise", key = 1 },
            { text = "High (x1.5)", help = "They have good ears", key = 1.5 },
        },
    },
    {
        default = 2, label = "Lost colonies", key = 'NPCivil', pref = 'DeepCore_Civil',
        help = "Civilian settlements hidden in the rock, with random buildings",
        values = {
            { text = "None", help = "No colonies", key = 0 },
            { text = "Random", help = "Each one is friendly or hostile", key = 1 },
            { text = "Friendly", help = "They join whoever claims them", key = 2 },
            { text = "Hostile", help = "They shoot first", key = 3 },
        },
    },
    {
        default = 1, label = "Artillery", key = 'NPArty', pref = 'DeepCore_Artillery',
        help = "Mobile and fixed artillery, which can shell over the rock",
        values = { { text = "Off", help = "Nobody can build it", key = 0 }, { text = "On", help = "Allowed", key = 1 } },
    },
    {
        default = 1, label = "Tactical missiles", key = 'NPTML', pref = 'DeepCore_TML',
        help = "Tactical missile launchers and commanders' missile upgrades",
        values = { { text = "Off", help = "Nobody can build them", key = 0 }, { text = "On", help = "Allowed", key = 1 } },
    },
    {
        default = 1, label = "Anti-air", key = 'NPAA', pref = 'DeepCore_AA',
        help = "There are no aircraft underground, so by default anti-air is hidden from the build menus",
        values = { { text = "Off", help = "Hidden", key = 0 }, { text = "On", help = "Allowed", key = 1 } },
    },
    {
        default = 1, label = "Cutscenes", key = 'NPCutscenes', pref = 'DeepCore_Cutscenes',
        help = "Short camera moves at the start and when a new area opens. Everyone can skip them with a click",
        values = { { text = "On", help = "Show them", key = 1 }, { text = "Off", help = "Never move the camera", key = 0 } },
    },
}
