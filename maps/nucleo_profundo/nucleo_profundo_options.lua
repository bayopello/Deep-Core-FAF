-- The map's own lobby options. `default` is the position inside `values`.
-- No percent signs in these texts: FAF's lobby runs them through string.format,
-- fails, and leaves that option and the next ones empty.
options = {
    {
        default = 1, label = "Map size", key = 'NPTam', pref = 'DeepCore_Size',
        help = "The start is the same. It decides how much rock there is around it once the map expands",
        values = {
            { text = "10x10", help = "About 25 rooms", key = 10 },
            { text = "20x20", help = "Twice as wide, with many more rooms. Better with 3 or more players", key = 20 },
        },
    },
    {
        default = 2, label = "Difficulty", key = 'NPDificultad', pref = 'DeepCore_Difficulty',
        help = "How strong everything is. It also grows with the number of players. Two or more are recommended",
        values = {
            { text = "Easy", help = "A third fewer enemies. Good for playing alone", key = 1 },
            { text = "Normal", help = "The intended strength", key = 2 },
            { text = "Hard", help = "Almost half as many enemies again", key = 3 },
            { text = "Nightmare", help = "Almost twice the enemies", key = 4 },
        },
    },
    {
        default = 1, label = "Countdown", key = 'NPReloj', pref = 'DeepCore_Countdown',
        help = "Time to win. Each Archive you lose takes 5 minutes away",
        values = {
            { text = "45 minutes", help = "The intended time", key = 45 },
            { text = "60 minutes", help = "For the 20x20 map, or a calmer game", key = 60 },
            { text = "30 minutes", help = "In a hurry", key = 30 },
            { text = "20 minutes", help = "For people who know the map", key = 20 },
            { text = "Off", help = "No time limit", key = 0 },
        },
    },
    {
        default = 1, label = "When time runs out", key = 'NPFinal', pref = 'DeepCore_TimeOut',
        help = "What happens when the countdown reaches zero",
        values = {
            { text = "The Reaping", help = "Huge creatures dig in from the edges of the map to kill your commanders. You can still win", key = 0 },
            { text = "Defeat", help = "The mountain collapses and the game is lost", key = 1 },
        },
    },
    {
        default = 1, label = "Votes", key = 'NPVoto', pref = 'DeepCore_Votes',
        help = "Players vote inside the game: map size, difficulty and countdown at the start, and which power each relic gives",
        values = {
            { text = "On", help = "The lobby settings win ties, and count if nobody votes", key = 1 },
            { text = "Off", help = "Always use the lobby settings", key = 0 },
        },
    },
    {
        default = 2, label = "Action", key = 'NPRitmo', pref = 'DeepCore_Pace',
        help = "How often something breaks through the walls, and how fast nests breed",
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
        help = "There are no aircraft underground, so nobody needs it",
        values = { { text = "Off", help = "Nobody can build it", key = 0 }, { text = "On", help = "Allowed", key = 1 } },
    },
    {
        default = 1, label = "Cutscenes", key = 'NPCutscenes', pref = 'DeepCore_Cutscenes',
        help = "Short camera sequences. Each player can skip them",
        values = { { text = "On", help = "Show them", key = 1 }, { text = "Off", help = "Never move my camera", key = 0 } },
    },
}
