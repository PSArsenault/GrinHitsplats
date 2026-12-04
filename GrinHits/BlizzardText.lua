local _, H = ...
local cvars={
    'floatingCombatTextCombatDamage_v2','floatingCombatTextCombatHealing_v2',
    'floatingCombatTextCombatLogPeriodicSpells_v2','floatingCombatTextCombatHealingAbsorbTarget_v2',
    'enableFloatingCombatText',
}
local function get(key)
    if not C_CVar or not C_CVar.GetCVar then return end
    local ok,v=pcall(C_CVar.GetCVar,key)
    if ok then return H.Plain(v) end
end
local damageCVar=cvars[1]
local function releaseNativeDamage()
    if GrinHitsCharDB and GrinHitsCharDB.nativeDamageBackup then
        local current=get(damageCVar)
        if current==nil then return end
        if current=='1' then
            pcall(C_CVar.SetCVar,damageCVar,GrinHitsCharDB.nativeDamageBackup)
            if get(damageCVar)~=GrinHitsCharDB.nativeDamageBackup then return end
        end
        GrinHitsCharDB.nativeDamageBackup=nil
    end
end
local function releaseSuppression()
    local saved=GrinHitsCharDB and GrinHitsCharDB.blizzardTextBackup
    if not saved then return end
    for key,value in pairs(saved) do
        local current=get(key)
        if current=='0' then
            local ok=pcall(C_CVar.SetCVar,key,value)
            if ok and get(key)==value then saved[key]=nil end
        elseif current~=nil then saved[key]=nil end -- respect subsequent user changes
    end
    if not next(saved) then GrinHitsCharDB.blizzardTextBackup=nil end
end
function H.RestoreBlizzardText()
    releaseSuppression()
    releaseNativeDamage()
end
function H.SyncBlizzardText()
    if not GrinHitsCharDB then return end
    if GrinHitsCharDB.keepScrollingText then
        H.RestoreBlizzardText()
        return
    end
    if not H.IsActive() then
        releaseSuppression()
        if get(damageCVar)=='0' then
            pcall(C_CVar.SetCVar,damageCVar,'1')
            if get(damageCVar)=='1' then GrinHitsCharDB.nativeDamageBackup='0' end
        end
        return
    end
    releaseNativeDamage()
    GrinHitsCharDB.blizzardTextBackup=GrinHitsCharDB.blizzardTextBackup or {}
    local saved=GrinHitsCharDB.blizzardTextBackup
    for _,key in ipairs(cvars) do
        local value=get(key)
        if value~=nil then
            if saved[key]==nil then saved[key]=value end
            if value~='0' then pcall(C_CVar.SetCVar,key,'0') end
        end
    end
end
-- Portrait feedback is separate from the floating-number CVars.
local hooked=false
function H.HookPortraitText()
    if hooked or type(CombatFeedback_OnCombatEvent)~='function' then return end
    hooked=true
    hooksecurefunc('CombatFeedback_OnCombatEvent',function(frame)
        if H.IsActive() and not GrinHitsCharDB.keepScrollingText and frame and frame.feedbackText then
            frame.feedbackText:Hide()
        end
    end)
end
