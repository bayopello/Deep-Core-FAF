-- The lobby reads this file of every installed mod, for its options. Ours has
-- none: it is the place to add the Chthon to the factions that can be picked.
AIOpts = {}

import('/mods/the_chthon/lua/lobby.lua').Add()
