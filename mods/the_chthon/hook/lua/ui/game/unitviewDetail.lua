-- A pit breeds eggs, and what the player wants to know is what comes out of them. And the
-- weapons of the hive have no barrels to count: without this the game says that they do 0
-- damage a second. (The blueprints of the interface are its own copy: the battle has another.)
local ChthonText = WrapAndPlaceText

local function count(bp)
    if bp.NPCounted then return end
    bp.NPCounted = true
    for _, w in bp.Weapon or {} do
        if not w.RackBones or table.empty(w.RackBones) then
            local shots, bones = w.NPShots or 1, {}
            for k = 1, shots do bones[k] = 0 end
            w.RackBones = { { MuzzleBones = bones, RackBone = 0 } }
            w.MuzzleSalvoSize, w.MuzzleSalvoDelay = shots, 0
            w.Damage = w.NPSays or w.Damage
        end
    end
end

function WrapAndPlaceText(bp, builder, descID, control)
    if bp and string.sub(bp.BlueprintId or '', 1, 2) == 'ch' then
        if bp.NPLitter then bp = __blueprints[bp.NPLitter.bp] or bp end
        count(bp)
    end
    ChthonText(bp, builder, descID, control)
end
