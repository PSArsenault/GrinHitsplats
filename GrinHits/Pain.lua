local _, H = ...
-- Spell IDs are stable across client languages. All eight ranks tick every three seconds.
H.painRanks={[589]=true,[594]=true,[970]=true,[992]=true,[2767]=true,
    [10892]=true,[10893]=true,[10894]=true}


-- Find Improved Shadow Word: Pain in the player's active talents. Cache its node,
-- then read the current rank when casting, including after a respec.
local cachedConfig,cachedNode
function H.PainTicks()
    local config=C_ClassTalents and C_ClassTalents.GetActiveConfigID and C_ClassTalents.GetActiveConfigID()
    if not config or not C_Traits then return 6 end
    if cachedConfig~=config or not cachedNode then
        local info=C_Traits.GetConfigInfo(config)
        if not info then return 6 end
        cachedConfig,cachedNode=config,nil
        for _,tree in ipairs(info.treeIDs or {}) do
            for _,id in ipairs(C_Traits.GetTreeNodes(tree) or {}) do
                local node=C_Traits.GetNodeInfo(config,id)
                for _,entryID in ipairs(node and node.entryIDs or {}) do
                    local entry=C_Traits.GetEntryInfo(config,entryID)
                    local definition=entry and entry.definitionID and C_Traits.GetDefinitionInfo(entry.definitionID)
                    if definition and definition.spellID==15275 then cachedNode=id; break end
                end
                if cachedNode then break end
            end
            if cachedNode then break end
        end
    end
    local node=cachedNode and C_Traits.GetNodeInfo(config,cachedNode)
    return 6+math.max(0,math.min(2,node and node.activeRank or 0))
end
