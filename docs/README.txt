DEEP CORE - version 4
By Bayopello
Co-op campaign map for RTS Core Engine (1 to 8 players, 2 or more recommended;
AI allies welcome)

INSTALL
  1. Delete older versions: maps/nucleo_profundo and mods/nucleo_profundo_mod.
  2. Copy the folder inside "maps" into your maps folder, and the one inside
     "mods" into your mods folder.
  3. RESTART the game: the engine only looks for new mods when it starts.
  4. In the lobby turn on the mod "Deep Core" and pick the map "Deep Core".
  Everybody in the game needs this same version.

HOW TO PLAY
  Vote     The game opens with a vote: map size, difficulty and countdown.
  Dig      Order an excavator, an engineer or your commander to reclaim the
           boulders in the walls. Excavators go on by themselves.
  Crates   Reclaim the ore crates: two next to every commander, more in the
           ore stores, and now and then one buried in the rock.
  Explore  Rooms and the Core change every game. Keep a unit about 6 seconds
           by the green terminal to claim the reward.
  Archives Claiming one unlocks tech and leaves a building to protect. If it
           is destroyed you lose 5 minutes and the Warden grows stronger.
  Relics   You vote for the power each one gives. It works for whoever stands
           next to it, so the creatures can take it and use it against you.
  Nests    They breed all the time, fight back when attacked, and burst into
           living bombs when they die. Each one you kill weakens all attacks.
  Noise    Digging fills the noise bar; when full, a nest attacks.
  Champions  Big creatures that dig towards your Archives and relics.
  Core     Beat the Warden, keep a unit by the Core for 40 seconds, then
           escort the floating Core to the elevator. It can't cross rock.
  Reaping  When the countdown ends, huge creatures dig in from the edges to
           kill the commanders. You can still win.
  You lose if every commander dies.
  The "?" button on the panel shows this again.

THE CHTHON
  Rest the mouse on a creature to read what it does and when.
  An engineer can capture it, and then it obeys you. Select it, and its
  ability is on the bar at the bottom left:
    Left click   use it (some then ask for a place, an enemy or a wreck)
    Right click  automatic or manual. On automatic it chooses the moment,
                 but it never drops an order of yours.
  They can have keys: look for "Chthon" in the key bindings (F1).
  Infection: a unit that dies infected leaves no wreck; a creature hatches
  from it. Cinder Ticks, Kiln Weavers and Basilisks infect.

LOBBY OPTIONS
  Map size            10x10 or 20x20
  Difficulty          Easy, Normal, Hard, Nightmare (grows with the players)
  Countdown           45, 60, 30 or 20 minutes, or Off
  When time runs out  The Reaping, or Defeat
  Votes               On, Off
  Action              Calm, Normal, Intense
  Digging noise       Low, Normal, High
  Lost colonies       None, Random, Friendly, Hostile
  Artillery           Off by default (the Fatboy is always allowed)
  Tactical missiles, Anti-air    Off by default
  Cutscenes           On, Off

FILES
  maps/nucleo_profundo/nucleo_profundo_script.lua     the rules of the mode
  mods/nucleo_profundo_mod/lua/ui/nppanel.lua         the interface
  mods/nucleo_profundo_mod/lua/chdata.lua             what each creature can do
  mods/nucleo_profundo_mod/hook       votes, and the Hive for every faction
  All models, textures, sounds and code were made for this mode. The scripts
  that made them are at https://github.com/bayopello/Deep-Core-FAF
