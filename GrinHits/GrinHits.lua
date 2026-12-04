local _, H = ...
local lanes,unlocked={},false
local defaults={enabled=true,player=true,target='all',friendly=true,selfAnchor='portrait',healing=true,scale=1,largeCrits=false,critScale=1.3,plateOffset=-32,style='Splat',schoolColors=false,otherFights=false,
    useSolo=true,useParty=false,useRaid=false,personalOnly=false,zeroAvoids=false,keepScrollingText=false}
local colors={hit={.62,.045,.04},avoid={.08,.25,.72},heal={.55,.18,.72}}
H.schools={
    {mask=1, name='Physical', color=colors.hit},
    {mask=2, name='Holy', color={.76,.57,.08}},
    {mask=4, name='Fire', color={.94,.47,.04}},
    {mask=8, name='Nature', color={.16,.54,.10}},
    {mask=16, name='Frost', color={.10,.56,.67}},
    {mask=32, name='Shadow', color={.27,.13,.43}},
    {mask=64, name='Arcane', color={.69,.16,.48}},
}
local defaultColors={critBorder={1,.78,.18}}
for _,school in ipairs(H.schools) do defaultColors[school.mask]=school.color end
local palette={}
local function validChannel(value)
    return type(value)=='number' and value>=0 and value<=1
end
local function loadPalette()
    palette={}
    for key,default in pairs(defaultColors) do
        local custom=GrinHitsDB.palette[key]
        if type(custom)=='table' and validChannel(custom[1]) and validChannel(custom[2]) and validChannel(custom[3]) then
            palette[key]=custom
        else
            GrinHitsDB.palette[key]=nil
            palette[key]=default
        end
    end
end

local function damageColor(schoolMask)
    local mask=H.Plain(schoolMask)
    if type(mask)~='number' or mask<1 or mask>127 or mask%1~=0 then return colors.hit end
    if palette[mask] then return palette[mask] end
    local red,green,blue,count=0,0,0,0
    for _,school in ipairs(H.schools) do
        if math.floor(mask/school.mask)%2==1 then
            local color=palette[school.mask]
            red=red+color[1]
            green=green+color[2]
            blue=blue+color[3]
            count=count+1
        end
    end
    palette[mask]={red/count,green/count,blue/count}
    return palette[mask]
end
function H.GetPaletteColor(key)
    if key=='critBorder' then return palette.critBorder end
    return damageColor(key)
end

local function refreshPalette()
    loadPalette()
    for _,lane in pairs(lanes) do
        for _,slot in ipairs(lane.slots) do
            if slot.active and slot.damageSchool then
                local color=damageColor(slot.damageSchool)
                slot.fill[1]:SetVertexColor(color[1],color[2],color[3],1)
            end
            if slot.active and slot.isCrit then
                local color=palette.critBorder
                slot.border[1]:SetVertexColor(color[1],color[2],color[3],1)
            end
        end
    end
end

function H.SetPaletteColor(key,r,g,b)
    if not (validChannel(r) and validChannel(g) and validChannel(b)) then return end
    local current=palette[key]
    if r==current[1] and g==current[2] and b==current[3] then return end
    local original=defaultColors[key]
    if r==original[1] and g==original[2] and b==original[3] then
        GrinHitsDB.palette[key]=nil
    else
        GrinHitsDB.palette[key]={r,g,b}
    end
    refreshPalette()
end

function H.ResetColors()
    GrinHitsDB.palette={}
    refreshPalette()
end
-- Tight diamond: silhouettes overlap while the number centres stay distinct.
local offsets={{0,16},{-21,0},{0,-16},{21,0}}
local clusterDrop=20
local numberFont='Interface\\AddOns\\GrinHits\\GrinPixelNumbersFine.ttf'
local artPath='Interface\\AddOns\\GrinHits\\'
H.styles={{'Splat','Shaded'},{'Classic','Stepped'},{'Star','Starburst'},{'Round','Round'}}
function H.SetStyle(id)
    for _,entry in ipairs(H.styles) do
        if entry[1]==id then GrinHitsDB.style=id; return end
    end
    GrinHitsDB.style='Splat'
end
local function text(parent,font)
    return parent:CreateFontString(nil,'OVERLAY',font or 'GameFontHighlightSmall')
end
local function clear(lane)
    for _,s in ipairs(lane.slots) do s:Hide(); s.active=false end
    lane:SetScript('OnUpdate',nil)
    lane.preview=false; lane.plate=nil; lane.plateToken=nil; lane.lingering=false
    lane.position=nil; lane.finishing=false; lane.lastSlot=false
    lane.next=1
    if not unlocked then lane.label:Hide() end
end
local function clearAll() for _,lane in pairs(lanes) do clear(lane) end end
local function getPlate(unit)
    if not (C_NamePlate and C_NamePlate.GetNamePlateForUnit) then return end
    local plate=C_NamePlate.GetNamePlateForUnit(unit)
    if plate and H.Plain(plate:IsForbidden())==false and H.Plain(plate:IsShown())==true then return plate end
end
local function playerPortrait()
    if not PlayerFrame or not PlayerFrame:IsVisible() then return end
    local container=PlayerFrame.PlayerFrameContainer
    local portrait=(container and container.PlayerPortrait) or PlayerFrame.portrait or PlayerPortrait
    if portrait and portrait:IsVisible() then return portrait end
end
local function plateUnit(plate)
    if plate.GetUnit then return H.Plain(plate:GetUnit()) end
    return H.Plain(plate.namePlateUnitToken)
end
-- Only sample the original plate when both public security checks allow it.
local positionLifetime=.25
local function readablePlate(plate)
    return H.Plain(plate:IsForbidden())==false and plate.IsAnchoringRestricted
        and H.Plain(plate:IsAnchoringRestricted())==false and plate.IsAnchoringSecret
        and H.Plain(plate:IsAnchoringSecret())==false
end
local function samplePosition(plate,position)
    if not readablePlate(plate) or H.Plain(plate:IsShown())~=true then return end
    local x,y=plate:GetCenter()
    x,y=H.Plain(x),H.Plain(y)
    local scale=H.Plain(plate:GetEffectiveScale())
    if type(x)~='number' or type(y)~='number' or type(scale)~='number' or scale<=0 then return end
    position=position or {}
    position.x,position.y,position.at,position.plate=x*scale,y*scale,GetTime(),plate
    return position
end
local function placeAtPosition(lane,position)
    if not position or GetTime()-position.at>positionLifetime or not readablePlate(position.plate) then return false end
    -- SetPoint offsets use the moving frame's units. Both live lanes and the
    -- final-hit lane inherit UIParent's scale and use the same vertical offset.
    local scale=UIParent:GetEffectiveScale()*GrinHitsDB.scale
    lane:ClearAllPoints()
    lane:SetPoint('CENTER',UIParent,'BOTTOMLEFT',position.x/scale,position.y/scale+GrinHitsDB.plateOffset)
    lane.position=nil; lane.plate=nil; lane.plateToken=nil; lane.lingering=true
    return true
end
local function liveAnchor(unit)
    if unit=='player' then
        local plate=GrinHitsDB.selfAnchor=='body' and getPlate(unit)
        if plate then return plate,false end
        local portrait=playerPortrait()
        if portrait then return portrait,true end
    end
    return getPlate(unit),false
end
local function anchor(lane,preview)
    if lane.fixedAnchor then
        lane.preview=preview or false
        return true
    end
    local plate,isPortrait=liveAnchor(lane.unit)
    if not plate then return false end
    if lane.lingering or (lane.plate and lane.plate~=plate) then clear(lane) end
    lane.preview=preview or false
    lane:ClearAllPoints()
    lane.plate=plate
    lane.plateToken=not isPortrait and plateUnit(plate) or nil
    lane:SetPoint('CENTER',plate,'CENTER',0,isPortrait and clusterDrop or GrinHitsDB.plateOffset)
    return true
end
local function finishLane(lane)
    if lane.finishing then return end
    local last=lane.lastSlot
    if lane.preview or lane.unit=='player' or not last or not last.active or GetTime()-last.started>=1.25 then
        clear(lane); return
    end
    if not placeAtPosition(lane,lane.position) then
        -- A UIParent-owned splat can keep its existing anchor after the plate
        -- hides. Never measure that anchor. Plate reassignment cancels it.
        if not lane.plate or not lane.plateToken or H.Plain(lane.plate:IsForbidden())~=false then
            clear(lane); return
        end
        lane.lingering=true; lane.position=nil
    end
    lane.finishing=true
    last.fadeAt=math.max(last.started+1,GetTime()+.9)
end
local function tick(lane)
    if not lane.finishing and lane.lingering and lane.plate and lane.plateToken and getPlate(lane.plateToken)~=lane.plate then
        finishLane(lane)
    end
    if not lane.fixedAnchor and not lane.lingering and liveAnchor(lane.unit)~=lane.plate then
        if lane==lanes.target and lane.plateToken and getPlate(lane.plateToken)==lane.plate then
            lane.lingering=true
        else
            finishLane(lane)
        end
    end
    local now,active=GetTime(),false
    if lane.position and lane.plate and now-lane.position.at>=.08
        and lane.plateToken and getPlate(lane.plateToken)==lane.plate then
        lane.position=samplePosition(lane.plate,lane.position)
    end
    for _,s in ipairs(lane.slots) do
        if s.active then
            local age=now-s.started
            if s.fadeAt and now<s.fadeAt+.4 then
                s:SetAlpha(math.min(1,(s.fadeAt+.4-now)/.4)); active=true
            elseif age>=1.25 then s.active=false; s:Hide()
            else s:SetAlpha(H.Alpha(age,s.instant)); active=true end
        end
    end
    if not active then clear(lane) end
end
local function splat(parent)
    local s=CreateFrame('Frame',nil,parent)
    s:SetSize(42,42); s:EnableMouse(false)
    s.fill={}; s.border={}
    -- Two authored pixel textures replace the horizontal geometry strips.
    local asset='Interface\\AddOns\\GrinHits\\'
    local border=s:CreateTexture(nil,'BACKGROUND')
    border:SetTexture(asset..'SplatBorder.tga','CLAMP','CLAMP','NEAREST')
    border:SetAllPoints(s)
    border:SetVertexColor(.04,.025,.025,1); s.border[1]=border
    local fill=s:CreateTexture(nil,'ARTWORK')
    fill:SetTexture(asset..'SplatFill.tga','CLAMP','CLAMP','NEAREST')
    fill:SetAllPoints(s); s.fill[1]=fill
    s.number=text(s); s.number:SetFont(numberFont,14,'MONOCHROME')
    s.number:SetPoint('CENTER'); s.number:SetTextColor(1,1,1)
    s.number:SetShadowColor(0,0,0,1); s.number:SetShadowOffset(1,-1)
    s.active=false; s:Hide(); return s
end
local function createLane(unit,x,y,title,fixedAnchor)
    local lane=CreateFrame('Frame',nil,fixedAnchor or UIParent,'BackdropTemplate')
    lane.fixedAnchor=fixedAnchor or false
    lane.unit=unit; lane.preview=false; lane.lingering=false; lane.finishing=false; lane.lastSlot=false
    lane:SetSize(150,105)
    if not fixedAnchor or fixedAnchor==UIParent then lane:SetFrameStrata('HIGH') end
    lane:SetClampedToScreen(false)
    lane:SetMovable(true); lane:RegisterForDrag('LeftButton'); lane:EnableMouse(false)
    lane:SetBackdrop({bgFile='Interface\\Buttons\\WHITE8X8'})
    lane:SetBackdropColor(0,0,0,0)
    local pos=GrinHitsDB.positions[unit]
    lane:SetPoint('CENTER',fixedAnchor or UIParent,'CENTER',pos and pos.x or x,pos and pos.y or y)
    lane:SetScale(GrinHitsDB.scale)
    lane.label=text(lane); lane.label:SetPoint('TOP',0,0); lane.label:SetText(title); lane.label:Hide()
    lane.slots={}; lane.next=1
    for i,offset in ipairs(offsets) do
        local s=splat(lane); s:SetPoint('CENTER',offset[1],offset[2]-clusterDrop); lane.slots[i]=s
    end
    lanes[unit]=lane
end
local function show(unit,kind,amount,crit,preview,schoolMask,personalHit,alreadyPlaced)
    local lane=lanes[unit]; if not lane then return 'no lane' end
    -- Preserve a finishing target splat when the player immediately hits the
    -- next mob. Reuse at most four spare lanes across rapid target changes.
    if lane.finishing and not alreadyPlaced and not lane.fixedAnchor
        and lane.lastSlot and GetTime()<lane.lastSlot.fadeAt+.4 then
        local spare=1
        while spare<4 and lanes[spare] and lanes[spare].finishing do spare=spare+1 end
        local replacement=lanes[spare]
        if replacement then clear(replacement); replacement.unit=unit; lanes[unit]=replacement
        else createLane(unit,0,0,'') end
        lanes[spare],lane=lane,lanes[unit]
    end
    if not alreadyPlaced and not anchor(lane,preview) then return 'no visible anchor' end
    local index=H.ChooseSlot(lane.slots,amount,GetTime(),lane.next)
    if not index then return 'four larger hits visible' end
    local s=lane.slots[index]; lane.next=index%4+1
    local readable=H.Plain(amount)
    local numericAvoid=kind=='avoid' and GrinHitsDB.zeroAvoids
    s.rank=type(readable)=='number' and readable or nil
    -- Restricted amounts get enough space for four digits without inspecting them.
    local diameter=numericAvoid and 26 or 42
    if type(readable)=='number' then
        if readable<100 then diameter=26 elseif readable<1000 then diameter=34 end
    end
    local useCritFill=crit and kind~='avoid' or false
    local style=GrinHitsDB.style
    if s.artStyle~=style then
        s.border[1]:SetTexture(artPath..style..'Border.tga','CLAMP','CLAMP','NEAREST')
    end
    if s.artStyle~=style or useCritFill~=(s.isCrit==true) then
        s.fill[1]:SetTexture(artPath..style..(useCritFill and 'CritFill.tga' or 'Fill.tga'),'CLAMP','CLAMP','NEAREST')
    end
    s.artStyle=style
    s.isCrit=useCritFill
    if s.isCrit then diameter=diameter+6 end
    s:SetSize(diameter,diameter)
    s:SetScale(s.isCrit and GrinHitsDB.largeCrits and GrinHitsDB.critScale or 1)
    s:SetFrameLevel(crit and 30 or 20)
    local color=colors[kind]
    s.damageSchool=kind=='hit' and GrinHitsDB.schoolColors and H.Plain(schoolMask) or false
    if s.damageSchool then color=damageColor(s.damageSchool) end
    if useCritFill then
        local trim=palette.critBorder
        s.border[1]:SetVertexColor(trim[1],trim[2],trim[3],1)
    else
        s.border[1]:SetVertexColor(.04,.025,.025,1)
    end
    s.fill[1]:SetVertexColor(color[1],color[2],color[3],1)
    if kind=='avoid' and not numericAvoid then s.number:SetFont('Fonts\\ARIALN.TTF',11,'OUTLINE, MONOCHROME')
    elseif style=='Classic' then s.number:SetFont('Fonts\\ARIALN.TTF',14,'OUTLINE')
    else s.number:SetFont(numberFont,14,'MONOCHROME') end
    -- SetText is the sole sink for potentially secret combat amounts.
    s.number:SetText(numericAvoid and '0' or amount)
    if not preview and lane.plateToken and unit~='player' then
        lane.position=samplePosition(lane.plate,lane.position) or (personalHit and personalHit.position)
    end
    lane.lastSlot=s; s.fadeAt=false
    s.instant=personalHit~=nil
    s.started=personalHit and personalHit.at or GetTime()
    s.active=true; s:SetAlpha(H.Alpha(GetTime()-s.started,s.instant)); s:Show()
    lane.label:Hide(); lane:SetScript('OnUpdate',tick)
    return 'shown'
end
local function lock(value)
    unlocked=value
    for _,lane in pairs(lanes) do
        lane:EnableMouse(value); lane:SetBackdropColor(0,0,0,value and .35 or 0)
        lane.label:SetShown(value)
    end
end
-- Shuffle a complete set so every school gets a turn before the next round.
local function sampleDeck()
    local cards={1,2,4,8,16,32,64,'avoid'}
    if GrinHitsDB.healing then cards[#cards+1]='heal' end
    for i=#cards,2,-1 do
        local j=math.random(i)
        cards[i],cards[j]=cards[j],cards[i]
    end
    return cards
end
local outcomes={'Miss','Dodge','Resist'}
local function drawSample(key,card,fixedPreview,crit)
    if card=='avoid' then
        show(key,'avoid',outcomes[math.random(#outcomes)],false,fixedPreview)
    elseif card=='heal' then
        show(key,'heal',math.random(25,460),false,fixedPreview)
    else
        local amount=crit and math.random(1000,2999) or math.random(8,260)
        show(key,'hit',amount,crit,fixedPreview,card)
    end
end
local function eligible(unit)
    if not H.IsActive() then return false end
    if unit=='player' then return GrinHitsDB.player end
    if H.Plain(UnitCanAttack('player',unit)) then
        return GrinHitsDB.target~='off' and 'enemy'
    end
    return GrinHitsDB.friendly and H.Plain(UnitCanAssist('player',unit))==true
        and H.Plain(UnitIsUnit(unit,'player'))==false
end

local previewGeneration=0
local quickRunning=false
local function sampleLocations(card,crit)
    local used=0
    local function emit(unit)
        used=used+1
        local key='demo'..used
        if not lanes[key] then createLane(key,0,0,'') end
        local lane=lanes[key]
        if lane.unit~=unit then clear(lane); lane.unit=unit end
        drawSample(key,card,true,crit)
    end
    if card=='heal' and not GrinHitsDB.healing then card=1 end
    if eligible('player') and liveAnchor('player') then emit('player') end
    local playerPlate=getPlate('player')
    local enemies,friends=0,0
    for _,plate in ipairs(C_NamePlate.GetNamePlates() or {}) do
        if plate~=playerPlate and not plate:IsForbidden() and plate:IsShown() then
            local unit=plateUnit(plate)
            local category=unit and eligible(unit)
            if category then
                if category=='enemy' then
                    if enemies<4 then emit(unit); enemies=enemies+1 end
                elseif friends<4 then emit(unit); friends=friends+1 end
                if enemies==4 and friends==4 then break end
            end
        end
    end
    for i=used+1,9 do
        if lanes['demo'..i] then clear(lanes['demo'..i]) end
    end
    return used
end
function H.StopQuickPreview()
    previewGeneration=previewGeneration+1
    quickRunning=false
    if lanes.panelSample then clear(lanes.panelSample) end
    for i=1,9 do if lanes['demo'..i] then clear(lanes['demo'..i]) end end
end
local function preview(sampleAnchor,firstSchool)
    H.StopQuickPreview()
    if not sampleAnchor and not H.IsActive() then return end
    if sampleAnchor and not lanes.panelSample then
        createLane('panelSample',0,clusterDrop,'',sampleAnchor)
    end
    quickRunning=true
    local generation=previewGeneration
    local cards=sampleDeck()
    local critSchool=2^math.random(0,6)
    -- Show both sizes at the start of a settings preview, even on a quick replay.
    if sampleAnchor then
        if type(firstSchool)=='number' then
            for i,card in ipairs(cards) do
                if card==firstSchool then cards[1],cards[i]=cards[i],cards[1]; break end
            end
        end
        local front=1
        for i,card in ipairs(cards) do
            if type(card)=='number' then
                cards[front],cards[i]=cards[i],cards[front]
                front=front+1
                if front>2 then break end
            end
        end
        critSchool=firstSchool=='critBorder' and cards[1] or cards[2]
        if firstSchool=='avoid' then
            for i,card in ipairs(cards) do
                if card=='avoid' then cards[1],cards[i]=cards[i],cards[1]; break end
            end
        end
    end
    local function step(i)
        if generation~=previewGeneration then return end
        local card=cards[i]
        if sampleAnchor then
            local db=GrinHitsDB
            if db.enabled and (db.player or db.friendly or db.target~='off') and (card~='heal' or db.healing) then
                drawSample('panelSample',card,true,card==critSchool)
            end
        else
            local count=sampleLocations(card,card==critSchool)
            if i==1 and count==0 then
                print('|cffffcc55GrinSplats:|r No visible preview anchors match your current settings.')
            end
        end
        if i<#cards then C_Timer.After(.45,function() step(i+1) end)
        else quickRunning=false end
    end
    step(1)
end
H.PreviewInPanel=preview
local function say(msg) print('|cffffcc55GrinSplats:|r '..msg) end
local demoTimer
function H.SetScale(value)
    GrinHitsDB.scale=math.max(.6,math.min(2,tonumber(value) or 1))
    for _,lane in pairs(lanes) do lane:SetScale(GrinHitsDB.scale) end
end
function H.SetCritSize(enabled,value)
    GrinHitsDB.largeCrits=enabled or false
    GrinHitsDB.critScale=math.max(1,math.min(2,tonumber(value) or 1.3))
    for _,lane in pairs(lanes) do
        for _,s in ipairs(lane.slots) do s:SetScale(s.isCrit and GrinHitsDB.largeCrits and GrinHitsDB.critScale or 1) end
    end
end
function H.SetTestMode(enabled)
    if demoTimer then demoTimer:Cancel(); demoTimer=nil end
    H.testMode=enabled and H.IsActive() or false
    H.StopQuickPreview()
    if not H.testMode then return end
    local cards={}
    local function pulse()
        if quickRunning then return end
        if #cards==0 then cards=sampleDeck() end
        sampleLocations(table.remove(cards),math.random(4)==1)
    end
    pulse(); demoTimer=C_Timer.NewTicker(.45,pulse)
end
-- UNIT_COMBAT has no attacker. Keep only the two latest target impacts and
-- accept an isolated impact near one observable player action, in either order.
local matchWindow=.15
local soloProjectileWindow=2.25
local maxSoloRangedWindow=3
local latestHit,previousHitAt,lastActionAt,pending,cast,departing
local painByPlate={}
local aliasTime,aliasPlate,targetReports,plateReports
local function clearMatches(keepDeparting)
    if not keepDeparting then departing=nil; aliasTime=nil; aliasPlate=nil end
    latestHit,previousHitAt,lastActionAt,pending,cast=nil,nil,nil,nil,nil
end
local function showFinalAtPosition(hit)
    local lane=lanes.target
    local position=hit.position
    if lane.plate==hit.plate and lane.position and (not position or lane.position.at>position.at) then
        position=lane.position
    end
    if not position then return end
    if lane.plate~=hit.plate then
        if not lanes.lastTargetHit then createLane('lastTargetHit',0,0,'',UIParent) end
        lane=lanes.lastTargetHit
    end
    if not placeAtPosition(lane,position) then return end
    if lane==lanes.lastTargetHit then clear(lane) end
    local result=show(lane.unit,hit.kind,hit.amount,hit.crit,false,hit.school,hit,true)
    if result=='shown' then
        lane.finishing=true
        lane.lastSlot.fadeAt=math.max(lane.lastSlot.started+1,GetTime()+.9)
    end
end
local function renderPersonalHit(hit,removed)
    local selected=getPlate('target')
    if not GrinHitsDB.personalOnly or not H.IsActive()
        or GrinHitsDB.target=='off' then return end
    if removed then
        showFinalAtPosition(hit)
    elseif selected==hit.plate then
        show('target',hit.kind,hit.amount,hit.crit,false,hit.school,hit)
    elseif hit.token and getPlate(hit.token)==hit.plate then
        -- The selected target can change while the struck mob's own plate is still visible.
        local key=hit.token
        local attached=lanes.target.plate==hit.plate
        if attached then
            key='target'
            lanes.target.plateToken=hit.token
            lanes.target.lingering=true
        elseif not lanes[key] then
            createLane(key,0,0,'')
        end
        show(key,hit.kind,hit.amount,hit.crit,false,hit.school,hit,attached)
    else
        showFinalAtPosition(hit)
    end
end
local function confirmCandidate(match,removed)
    if pending~=match and departing~=match then return end
    if match.count~=1 then return end
    if pending==match then pending=nil end
    if departing==match then departing=nil end
    renderPersonalHit(match.hit,removed)
end

local function beginPain(plate)
    local dot={start=GetTime(),ticks=H.PainTicks(),token=plateUnit(plate)}
    painByPlate[plate]=dot
    C_Timer.After(dot.ticks*3+.3,function()
        if painByPlate[plate]==dot then painByPlate[plate]=nil end
    end)
end
local function finishPainHit(dot,removed)
    local hit=dot.hit
    if not hit then return end
    dot.hit=nil
    renderPersonalHit(hit,removed)
end
local function painImpact(dot,plate,unit,kind,amount,crit,school)
    local now=GetTime()
    local elapsed=now-dot.start
    local index=math.floor(elapsed/3+.5)
    if index>dot.ticks or math.abs(elapsed-index*3)>.25 then return false end
    if index==0 then
        if kind~='avoid' or (school and school~=32) then return false end
    elseif kind~='hit' or school~=32 then return false end
    local report=unit=='target' and 'targetReport' or 'plateReport'
    if dot.index==index then
        if dot.hit and (dot[report] or now~=dot.hit.at) then
            dot.hit=nil
        end
        dot[report]=true
        return true
    end
    dot.index=index; dot.targetReport=false; dot.plateReport=false; dot[report]=true
    if unit~='target' then dot.token=unit end
    dot.hit={at=now,kind=kind,amount=amount,crit=crit,school=school,plate=plate,
        token=dot.token,position=samplePosition(plate)}
    -- A resist on application disarms all future tick windows for this cast.
    if index==0 then dot.ticks=0 end
    C_Timer.After(0,function()
        if painByPlate[plate]==dot and dot.index==index then finishPainHit(dot,false) end
    end)
    return true
end
local function addCandidate(match,hit)
    match.count=match.count+1
    match.hit=hit
    if match.count>1 then return end
    -- Let target and plate aliases settle in this batch, then draw on the next frame.
    C_Timer.After(0,function() confirmCandidate(match) end)
end
local function recordImpact(unit,kind,amount,crit,school,plate,match)
    if not plate then return end
    local now=GetTime()
    -- Pair same-frame notifications from the target and its nameplate by
    -- occurrence. Either unit can be the only reporter; amounts stay opaque.
    if aliasTime~=now or aliasPlate~=plate then aliasTime,aliasPlate,targetReports,plateReports=now,plate,0,0 end
    if unit=='target' then
        targetReports=targetReports+1
        if targetReports<=plateReports then return end
    else
        plateReports=plateReports+1
        if plateReports<=targetReports then
            if latestHit and latestHit.plate==plate then latestHit.token=unit end
            return
        end
    end
    previousHitAt=latestHit and latestHit.at
    local token=unit
    if unit=='target' then token=plateUnit(plate) or (match and match.token) end
    latestHit={at=now,kind=kind,amount=amount,crit=crit,school=school,plate=plate,
        token=token,position=samplePosition(plate) or (match and match.position)}
    if match and now<=match.expires and match.plate==plate then
        if match.blockedUntil and now<=match.blockedUntil then
            latestHit.used=true
            return
        end
        latestHit.used=true
        addCandidate(match,latestHit)
    end
end
local function recordAction(plate,source,projectileWindow)
    local now=GetTime()
    local previous=pending
    local solo=H.groupKey=='useSolo'
    local window=solo and projectileWindow or matchWindow
    -- One solo shot can emit both reports on the same frame, in either order.
    -- Keep one matching opportunity; a third report or multiple impacts are ambiguous.
    if solo and previous and previous.plate==plate and previous.at==now and previous.source~=source
        and previous.source~='paired' then
        previous.source='paired'
        previous.expires=math.max(previous.expires,now+window)
        return
    end
    local overlaps=lastActionAt and now-lastActionAt<=2*matchWindow
        or previous and previous.hit and now-previous.hit.at<=matchWindow
    lastActionAt=now
    if overlaps then pending=nil; return end
    -- The new action is too late to explain the prior impact. Finish that
    -- hit before replacing its pending record, even if its timer has not run.
    if solo and previous and previous.count==1 then confirmCandidate(previous) end
    local match={count=0,plate=plate,token=plateUnit(plate),position=samplePosition(plate),
        expires=now+window,at=now,source=source}
    if previous and previous.count==0 then match.blockedUntil=previous.expires end
    pending=match
    if latestHit and not latestHit.used and latestHit.plate==plate and now-latestHit.at<=matchWindow then
        latestHit.used=true
        if previousHitAt and now-previousHitAt<=matchWindow then
            match.count=2
        else
            addCandidate(match,latestHit)
        end
    end
    -- A same-frame cast can extend a solo swing's window after this timer is set.
    C_Timer.After((solo and maxSoloRangedWindow or matchWindow)+2*matchWindow,function()
        if pending==match and match.count~=1 then
            pending=nil
        end
    end)
end
local isOurFight
local function personalAction(event,unitOrDuration,a,b,c)
    if not GrinHitsDB.personalOnly then return end
    if eligible('target')~='enemy' then return end
    local plate=getPlate('target')
    if not plate then return end
    if event=='PLAYER_SWING' then
        local duration=H.Plain(unitOrDuration)
        if type(duration)=='number' and duration>0 then
            local window
            if H.Plain(a)==2 then -- PlayerSwingType.Ranged
                window=math.min(maxSoloRangedWindow,math.max(soloProjectileWindow,duration+matchWindow))
            end
            recordAction(plate,'swing',window)
        end
        return
    end
    if H.Plain(unitOrDuration)~='player' then return end
    if event=='UNIT_SPELLCAST_SENT' then
        local name,id,spell=H.Plain(a),H.Plain(b),H.Plain(c)
        cast={id=id,spell=spell,plate=plate}
        if type(id)~='string' or type(spell)~='number' then return end
        if not (C_Spell and C_Spell.IsSpellHarmful and H.Plain(C_Spell.IsSpellHarmful(spell))) then
            return
        end
        if type(name)=='string' and name~='' and name==H.Plain(UnitName('target')) then
            cast.accepted=true
        elseif name=='' and H.groupKey=='useSolo' and isOurFight('target','enemy') then
            cast.accepted=true
        end
    elseif cast and cast.accepted and H.Plain(a)==cast.id and H.Plain(b)==cast.spell and plate==cast.plate then
        local pain=H.painRanks[cast.spell]
        cast=nil
        if pain then beginPain(plate) else recordAction(plate,'cast',soloProjectileWindow) end
    end
end
local function updateContext()
    H.groupKey=H.GroupKey()
    painByPlate={}
    clearMatches()
    H.SetTestMode(false)
    clearAll()
    H.SyncBlizzardText()
end
function H.SetDisplayOption(key,value)
    if key=='keepScrollingText' then
        GrinHitsDB.keepScrollingText=value
        H.SyncBlizzardText()
        return
    elseif key=='enemy' then
        GrinHitsDB.target=value and 'all' or 'off'
    elseif key=='body' then
        GrinHitsDB.selfAnchor=value and 'body' or 'portrait'
    else
        GrinHitsDB[key]=value
    end
    if key=='enabled' or key==H.groupKey then
        updateContext()
    else
        if key=='enemy' or key=='personalOnly' then painByPlate={} end
        clearMatches()
        clearAll()
    end
end
-- UNIT_COMBAT identifies the recipient. A selected target alone is not evidence
-- of participation: the player can target somebody else's fight from a distance.
isOurFight=function(unit,category)
    if category~='enemy' then
        return H.Plain(UnitIsUnit(unit,'pet'))==true
            or H.Plain(UnitPlayerOrPetInParty(unit))==true
            or H.Plain(UnitPlayerOrPetInRaid(unit))==true
    end
    if type(H.Plain(UnitThreatSituation('player',unit)))=='number' then return true end
    local pet=H.Plain(UnitExists('pet'))==true
    if pet and type(H.Plain(UnitThreatSituation('pet',unit)))=='number' then return true end
    if H.Plain(UnitAffectingCombat(unit))~=true then return false end
    local victim=unit..'target'
    return H.Plain(UnitIsUnit(victim,'player'))==true
        or (pet and H.Plain(UnitIsUnit(victim,'pet'))==true)
end

local function combatEvent(_,_,unit,action,flags,amount,schoolMask)
    unit=H.Plain(unit)
    if not unit then return end
    local category=eligible(unit)
    local selected,plate,match,originalRecipient
    if unit~='player' and unit~='target' then
        plate=getPlate(unit)
        selected=getPlate('target')
    elseif unit=='target' and GrinHitsDB.personalOnly then
        plate=getPlate(unit)
        selected=plate
    end
    local alias=unit~='target' and plate and plate==selected
    if GrinHitsDB.personalOnly and plate then
        if pending and plate==pending.plate then match=pending
        elseif departing and plate==departing.plate and GetTime()<=departing.departureDeadline then match=departing end
        -- A killing blow can be delivered on the original token after the target
        -- alias or hostility flag clears. Only a still-identifiable player action qualifies.
        originalRecipient=match and GetTime()<=match.expires
            and (unit=='target' or alias or (unit==match.token and not selected))
        if originalRecipient then category='enemy' end
    end
    local dot=plate and GrinHitsDB.personalOnly and painByPlate[plate]
    if dot and H.IsActive() and GrinHitsDB.target~='off' and (unit=='target' or unit==dot.token or alias) then
        local kind,display,crit=H.Feedback(action,flags,amount,GrinHitsDB.healing)
        if painImpact(dot,plate,unit,kind,display,crit,H.Plain(schoolMask)) then return end
    end
    if not category then return end
    if alias and not (category=='enemy' and GrinHitsDB.personalOnly) then return end
    local kind,display,crit=H.Feedback(action,flags,amount,GrinHitsDB.healing)
    if not kind then return end
    if category=='enemy' and kind~='heal' and GrinHitsDB.personalOnly then
        if unit=='target' or alias or originalRecipient then
            recordImpact(unit,kind,display,crit,H.Plain(schoolMask),plate,match)
        end
        return
    end
    if alias then return end
    if unit~='player' and kind~='heal' and not GrinHitsDB.otherFights and not isOurFight(unit,category) then
        return
    end
    if not lanes[unit] then createLane(unit,0,0,'') end
    show(unit,kind,display,crit,false,schoolMask)
end
local listeners={}
local function watchPlate(unit)
    if not unit or not unit:match('^nameplate%d+$') then return end
    if not listeners[unit] then
        listeners[unit]=CreateFrame('Frame')
        listeners[unit]:SetScript('OnEvent',combatEvent)
    end
    listeners[unit]:RegisterUnitEvent('UNIT_COMBAT',unit)
end
local events=CreateFrame('Frame')
local function initializeSettings()
    GrinHitsDB=GrinHitsDB or {}
    -- An existing grouped enemy profile opted in to both party and raid feedback.
    if GrinHitsDB.useParty==nil and GrinHitsDB.useRaid==nil and GrinHitsDB.target then
        local grouped=GrinHitsDB.target~='solo'
        GrinHitsDB.useParty,GrinHitsDB.useRaid=grouped,grouped
        if not grouped then GrinHitsDB.target='all' end
    end
    for key,value in pairs(defaults) do
        if GrinHitsDB[key]==nil then GrinHitsDB[key]=value end
    end
    if GrinHitsDB.target=='solo' then GrinHitsDB.target='all' end
    GrinHitsDB.enemyMode=nil
    if type(GrinHitsDB.positions)~='table' then GrinHitsDB.positions={} end
    if type(GrinHitsDB.palette)~='table' then GrinHitsDB.palette={} end
    loadPalette()
    H.SetStyle(GrinHitsDB.style)
    H.SetScale(GrinHitsDB.scale)
    H.SetCritSize(GrinHitsDB.largeCrits,GrinHitsDB.critScale)
end

function H.ResetSettings()
    H.SetTestMode(false)
    lock(false)
    clearAll()
    GrinHitsDB={blizzardTextBackup=GrinHitsDB.blizzardTextBackup,nativeDamageBackup=GrinHitsDB.nativeDamageBackup}
    initializeSettings()
    local sample=lanes.panelSample
    if sample then
        sample:ClearAllPoints()
        sample:SetPoint('CENTER',sample.fixedAnchor,'CENTER',0,clusterDrop)
    end
    updateContext()
end

events:RegisterEvent('ADDON_LOADED')
events:SetScript('OnEvent',function(self,event,...)
    if event=='ADDON_LOADED' then
        if ...~='GrinHits' then H.HookPortraitText(); return end
        initializeSettings()
        H.groupKey=H.GroupKey()
        createLane('player',-130,-90,'Preview · incoming')
        createLane('target',130,60,'Preview · target, all sources')
        self:RegisterUnitEvent('UNIT_COMBAT','player','target')
        self:RegisterEvent('PLAYER_SWING')
        self:RegisterUnitEvent('UNIT_SPELLCAST_SENT','player')
        self:RegisterUnitEvent('UNIT_SPELLCAST_SUCCEEDED','player')
        self:RegisterEvent('PLAYER_TARGET_CHANGED'); self:RegisterEvent('GROUP_ROSTER_UPDATE')
        self:RegisterEvent('PLAYER_ENTERING_WORLD')
        self:RegisterEvent('NAME_PLATE_UNIT_REMOVED')
        self:RegisterEvent('NAME_PLATE_UNIT_ADDED')
        self:RegisterEvent('PLAYER_LOGOUT')
        H.HookPortraitText()
        if H.CreateSettings then H.CreateSettings() end
    elseif event=='UNIT_COMBAT' then
        combatEvent(self,event,...)
    elseif event=='PLAYER_SWING' or event=='UNIT_SPELLCAST_SENT' or event=='UNIT_SPELLCAST_SUCCEEDED' then
        personalAction(event,...)
    elseif event=='PLAYER_LOGOUT' then
        painByPlate={}
        clearMatches(); H.SetTestMode(false); H.RestoreBlizzardText()
    elseif event=='GROUP_ROSTER_UPDATE' then
        if H.GroupKey()~=H.groupKey then
            updateContext()
            if H.RefreshGroupSettings then H.RefreshGroupSettings() end
        end
    elseif event=='PLAYER_ENTERING_WORLD' then
        updateContext(); H.HookPortraitText()
        if C_NamePlate and C_NamePlate.GetNamePlates then
            for _,plate in ipairs(C_NamePlate.GetNamePlates()) do
                if not plate:IsForbidden() then watchPlate(plateUnit(plate)) end
            end
        end
    elseif event=='NAME_PLATE_UNIT_REMOVED' then
        local removed=H.Plain(...)
        if removed then
            for plate,dot in pairs(painByPlate) do
                if dot.token==removed then finishPainHit(dot,true); painByPlate[plate]=nil end
            end
            if departing and (departing.token==removed or (departing.hit and departing.hit.token==removed)) then
                confirmCandidate(departing,true); departing=nil
            end
            if pending and (pending.token==removed or (pending.hit and pending.hit.token==removed)) then
                confirmCandidate(pending,true); clearMatches(true)
            elseif (latestHit and latestHit.token==removed) or (cast and plateUnit(cast.plate)==removed) then
                clearMatches(true)
            end
        end
        if removed and listeners[removed] then listeners[removed]:UnregisterEvent('UNIT_COMBAT') end
        for _,lane in pairs(lanes) do
            if lane.plate and removed and lane.plateToken==removed then
                finishLane(lane)
            end
        end
    elseif event=='NAME_PLATE_UNIT_ADDED' then
        local unit=H.Plain(...)
        watchPlate(unit)
        local plate=unit and C_NamePlate.GetNamePlateForUnit(unit)
        for tracked,dot in pairs(painByPlate) do
            if tracked==plate or dot.token==unit then painByPlate[tracked]=nil end
        end
        if departing and (plate==departing.plate or unit==departing.token
            or (departing.hit and unit==departing.hit.token)) then departing=nil end
        for _,activeLane in pairs(lanes) do
            if activeLane.plate and (activeLane.plate==plate or (not plate and activeLane.plateToken==unit)) then clear(activeLane) end
        end
        if plate and ((pending and (pending.plate==plate or pending.token==unit))
            or (latestHit and (latestHit.plate==plate or latestHit.token==unit))
            or (cast and cast.plate==plate)) then clearMatches(true) end
    elseif event=='PLAYER_TARGET_CHANGED' then
        if pending and (pending.count==1 or (pending.count==0 and pending.token and not getPlate('target')
            and GetTime()<=pending.expires)) then
            departing=pending
            departing.departureDeadline=GetTime()+positionLifetime
            local original=departing
            C_Timer.After(positionLifetime,function() if departing==original then departing=nil end end)
        end
        clearMatches(true)
        if lanes.target.plate then lanes.target.lingering=true end
    else clearAll() end
end)
SLASH_GRINHITS1='/grinsplats'
SLASH_GRINHITS2='/grinhits'
SLASH_GRINHITS3='/grinhitsplats'
SlashCmdList.GRINHITS=function(input)
    local cmd,arg=input:lower():match('^%s*(%S*)%s*(.-)%s*$')
    if cmd=='' or cmd=='settings' then H.OpenSettings()
    elseif cmd=='test' and (arg=='on' or arg=='off') then H.SetTestMode(arg=='on')
    elseif cmd=='test' then preview()
    elseif cmd=='unlock' then say('Live hits follow nameplates now. Use /grinsplats offset -32 to adjust height.')
    elseif cmd=='lock' then lock(false)
    elseif cmd=='on' or cmd=='off' then H.SetDisplayOption('enabled',cmd=='on'); if H.RefreshGroupSettings then H.RefreshGroupSettings() end; say(cmd)
    elseif cmd=='scale' and tonumber(arg) then
        H.SetScale(arg)
        preview()
    elseif cmd=='offset' and tonumber(arg) then
        GrinHitsDB.plateOffset=math.max(-150,math.min(150,tonumber(arg))); clearAll()
        say('Nameplate vertical offset: '..GrinHitsDB.plateOffset)
    elseif cmd=='target' and (arg=='on' or arg=='all' or arg=='off' or arg=='solo') then
        H.SetDisplayOption('enemy',arg~='off')
        say(arg=='off' and 'Enemy hitsplats off.' or 'Enemy hitsplats on in every enabled mode.')
    elseif (cmd=='player' or cmd=='healing') and (arg=='on' or arg=='off') then
        GrinHitsDB[cmd]=arg=='on'; clearAll(); say(cmd..': '..arg)
    else
        say('test | scale 0.6–2 | offset -32 | on | off')
        say('target on/off | player on/off | healing on/off')
        say('Visibility controls damage in other players\' fights. Shared enemies can show hits from any attacker.')
        say('Enable enemy nameplates and Personal Resource Display. No visible plate means no live splat.')
    end
end
