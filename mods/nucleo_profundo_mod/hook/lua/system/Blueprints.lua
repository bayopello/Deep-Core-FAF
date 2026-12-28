-- Deep Core: every faction can build the Hive (and upgrade it). In the caves it
-- is the best way to keep digging and repairing around a base.
do
    local OldModBlueprints = ModBlueprints
    function ModBlueprints(all)
        OldModBlueprints(all)
        for _, id in { 'xrb0104', 'xrb0204', 'xrb0304' } do
            local bp = all.Unit[id]
            if bp and bp.Categories then
                for _, faction in { 'UEF', 'AEON', 'SERAPHIM' } do
                    if not table.find(bp.Categories, faction) then table.insert(bp.Categories, faction) end
                end
            end
        end
    end
end
