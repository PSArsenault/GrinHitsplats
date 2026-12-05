local _, H = ...
function H.Plain(v)
    if issecretvalue and issecretvalue(v) then return nil end
    return v
end
-- A combined school (e.g. Shadowflame) can resolve using one of its schools.
function H.SchoolMatches(expected,reported)
    expected,reported=H.Plain(expected),H.Plain(reported)
    if type(expected)~='number' or type(reported)~='number' or reported<1 or expected>127 or reported>expected then return false end
    if reported%1~=0 or expected%1~=0 then return false end
    if expected==reported then return true end
    while reported>0 do
        if reported%2==1 and expected%2==0 then return false end
        reported,expected=math.floor(reported/2),math.floor(expected/2)
    end
    return true
end
function H.GroupKey()
    if LE_PARTY_CATEGORY_INSTANCE then
        if H.Plain(IsInRaid(LE_PARTY_CATEGORY_INSTANCE)) then return 'useRaid' end
        if H.Plain(IsInGroup(LE_PARTY_CATEGORY_INSTANCE)) then return 'useParty' end
    end
    if H.Plain(IsInRaid()) then return 'useRaid' end
    if H.Plain(IsInGroup()) then return 'useParty' end
    return 'useSolo'
end
function H.IsActive()
    return GrinHitsCharDB and GrinHitsCharDB.enabled and GrinHitsCharDB[H.groupKey or H.GroupKey()]~=false
end
local avoids={MISS='Miss',DODGE='Dodge',PARRY='Parry',IMMUNE='Immune',EVADE='Evade',
    RESIST='Resist',ABSORB='Absorb',BLOCK='Block',DEFLECT='Deflect',REFLECT='Reflect'}
function H.Feedback(event,flags,amount,healing)
    event,flags=H.Plain(event),H.Plain(flags)
    if event=='WOUND' or (event=='HEAL' and healing) then
        -- Restricted amounts are passed only to the permitted display sink.
        -- Never compare, format, sum, or derive animation/colour from them.
        if issecretvalue and issecretvalue(amount) then
            return event=='HEAL' and 'heal' or 'hit',amount,flags=='CRITICAL'
        end
        if type(amount)~='number' or amount~=amount or amount<0 or amount==math.huge then return end
        if amount==0 then return 'avoid',avoids[flags] or '0',false end
        return event=='HEAL' and 'heal' or 'hit',math.floor(amount),flags=='CRITICAL'
    end
    if avoids[event] then return 'avoid',avoids[event],false end
end
function H.Alpha(age,instant)
    if age<0 then return 0 end
    if age<.08 and not instant then return age/.08 end
    if age<1 then return 1 end
    return math.max(0,1-(age-1)/.25)
end
function H.ChooseSlot(slots,amount,now,start)
    for offset=0,3 do
        local i=(start+offset-1)%4+1
        if not slots[i].active or now-slots[i].started>=1.25 then return i end
    end
    local value=H.Plain(amount)
    local smallest,oldest=1,1
    local readable=type(value)=='number'
    for i,s in ipairs(slots) do
        if s.rank==nil then readable=false end
        if s.started<slots[oldest].started then oldest=i end
        if s.rank and slots[smallest].rank and s.rank<slots[smallest].rank then smallest=i end
    end
    -- Unknown/secret values cannot be ranked; keep displaying arrivals.
    if not readable then return oldest end
    if value>=slots[smallest].rank then return smallest end
end
