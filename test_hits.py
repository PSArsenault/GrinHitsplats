from pathlib import Path
from lupa.lua54 import LuaRuntime
root=Path(__file__).resolve().parent
lua=LuaRuntime(unpack_returned_tuples=True)
ns=lua.table()
lua.execute((root/'GrinHits/Logic.lua').read_text(),'GrinHits',ns)
lua.execute((root/'GrinHits/Pain.lua').read_text(),'GrinHits',ns)
lua.globals().H=ns
lua.execute('''
local k,n,c=H.Feedback('WOUND','CRITICAL',123,false)
assert(k=='hit' and n==123 and c)
assert(H.Feedback('HEAL','',10,false)==nil)
assert(H.Feedback('HEAL','',10,true)=='heal')
assert(H.Feedback('ENERGIZE','',20,true)==nil)
local k,n=H.Feedback('WOUND','ABSORB',0,false); assert(k=='avoid' and n=='Absorb')
assert(H.Feedback('MISS','',0,false)=='avoid')
assert(H.Feedback('WOUND','',-1,false)==nil)
assert(H.Feedback('WOUND','',0/0,false)==nil)
local secret=setmetatable({}, {__tostring=function() error('secret formatting') end,
 __lt=function() error('secret comparison') end, __add=function() error('secret math') end})
function issecretvalue(v) return rawequal(v,secret) end
local k,n,c=H.Feedback('WOUND','CRITICAL',secret,false)
assert(k=='hit' and rawequal(n,secret) and c)
local _,_,hiddenCrit=H.Feedback('WOUND',secret,secret,false); assert(not hiddenCrit)
assert(H.Feedback(secret,'',1,false)==nil)
assert(H.Alpha(0)==0 and H.Alpha(.5)==1 and H.Alpha(1.3)==0)
''')
# UI smoke test: synthetic events only; never connect to or operate the game.
lua.execute('''
frames={}; fontCalls={}; timerQueue={}; SlashCmdList={}; now=0
local M={}
function M:SetScript(k,f) self.scripts[k]=f end
function M:HookScript(k,f)
 local previous=self.scripts[k]
 self.scripts[k]=function(...) if previous then previous(...) end; f(...) end
end
function M:SetScrollChild(child) self.scrollChild=child end
function M:SetPoint(...) self.anchor={...} end
function M:GetCenter() error('restricted frame measurement') end
function M:SetAlpha(value) self.alpha=value end
function M:SetScale(value) self.scale=value end
function M:SetFrameLevel(value) self.level=value end
function M:SetText(value) self.title=value end
function M:SetColorRGB(r,g,b) self.rgb={r,g,b} end
function M:SetEnabled(value) self.enabled=value end
function M:SetChecked(value) self.checked=value end
function M:GetChecked() return self.checked end
function M:SetValue(value)
 if rawget(self,'value')~=value then
  self.value=value
  if self.scripts.OnValueChanged then self.scripts.OnValueChanged(self,value) end
 end
end
function M:SetShown(value) self.hidden=not value end
function M:Hide() self.hidden=true end
function M:Show() self.hidden=false end
function M:CreateFontString()
 local f={SetText=function(self,v) self.value=v; fontCalls[#fontCalls+1]=v end,
          GetStringWidth=function(self) return #self.value*7 end}
 return setmetatable(f,{__index=function() return function() end end})
end
function M:CreateTexture()
 return setmetatable({SetColorTexture=function(self,...) self.color={...} end,SetVertexColor=function(self,...) self.color={...} end},{__index=function() return function() end end})
end
setmetatable(M,{__index=function(_,key)
 if key=='rank' or key=='position' or key=='plate' or key=='plateToken' then return nil end
 return function() end
end})
function CreateFrame(kind,_,parent,template)
 local f=setmetatable({scripts={},Low=false,High=false,parent=parent}, {__index=M})
 if template=='UICheckButtonTemplate' then f.Text=f:CreateFontString() end
 if template=='ScrollFrameTemplate' then
  f.ScrollBar={SetHideIfUnscrollable=function(self,value) self.autoHide=value end}
 end
 frames[#frames+1]=f; return f
end
function GetTime() return now end
function IsInGroup() return grouped or false end
function IsInRaid() return raid or false end
function UnitCanAttack() return true end
function UnitIsUnit(a,b) return a==b end
function UnitCanAssist() return false end
threat={player={target=1},pet={}}
function UnitThreatSituation(who,unit) return threat[who][unit] end
function UnitAffectingCombat(unit) return unit=='target' or unit=='nameplate8' end
function UnitExists(unit) return unit=='pet' and hasPet==true end
function UnitPlayerOrPetInParty(unit) return unit==partyUnit end
function UnitPlayerOrPetInRaid(unit) return unit==raidUnit end
C_Timer={After=function(_,f) timerQueue[#timerQueue+1]=f end}
UIParent={GetEffectiveScale=function() return .8 end}
local function plate(token)
 return {namePlateUnitToken=token,IsForbidden=function() return false end,IsShown=function() return true end}
end
plates={player=plate('nameplate2'),target=plate('nameplate1')}
C_NamePlate={GetNamePlateForUnit=function(unit) return plates[unit] end}
''')
lua.execute((root/'GrinHits/BlizzardText.lua').read_text(),'GrinHits',ns)
lua.execute('''
values={floatingCombatTextCombatDamage_v2='1',floatingCombatTextCombatHealing_v2='0',enableFloatingCombatText='1'}
C_CVar={GetCVar=function(k) return values[k] end,SetCVar=function(k,v) values[k]=v end}
GrinHitsDB={enabled=true}
H.SyncBlizzardText(); assert(values.floatingCombatTextCombatDamage_v2=='0')
H.SyncBlizzardText(); assert(GrinHitsDB.blizzardTextBackup.floatingCombatTextCombatDamage_v2=='1')
H.RestoreBlizzardText()
assert(values.floatingCombatTextCombatDamage_v2=='1' and values.floatingCombatTextCombatHealing_v2=='0')
assert(GrinHitsDB.blizzardTextBackup==nil)
H.SyncBlizzardText(); values.enableFloatingCombatText='1'; GrinHitsDB.enabled=false; H.SyncBlizzardText()
assert(values.enableFloatingCombatText=='1' and values.floatingCombatTextCombatDamage_v2=='1')
GrinHitsDB=nil
''')
lua.execute((root/'GrinHits/GrinHits.lua').read_text(),'GrinHits',ns)
lua.execute('''
local dispatch=frames[1].scripts.OnEvent
dispatch(frames[1],'ADDON_LOADED','GrinHits')
assert(GrinHitsDB.style=='Splat')
assert(GrinHitsDB.otherFights==false)
dispatch(frames[1],'PLAYER_ENTERING_WORLD')
assert(values.floatingCombatTextCombatDamage_v2=='0')
dispatch(frames[1],'PLAYER_LOGOUT')
assert(values.floatingCombatTextCombatDamage_v2=='1')
dispatch(frames[1],'PLAYER_ENTERING_WORLD')
assert(values.floatingCombatTextCombatDamage_v2=='0')
local count=#frames
assert(count==11) -- event frame, two lanes, eight reusable splats
for i=1,100 do dispatch(frames[1],'UNIT_COMBAT','target','WOUND','',i,1) end
assert(#frames==count and fontCalls[#fontCalls]==100)
dispatch(frames[1],'UNIT_COMBAT','target','WOUND','CRITICAL',200,1)
assert(frames[8].border[1].color[1]==1 and frames[8].border[1].color[2]==.78)
local beforeSmall=#fontCalls
dispatch(frames[1],'UNIT_COMBAT','target','WOUND','',1,1)
assert(#fontCalls==beforeSmall) -- keep four larger active hits
assert(frames[8].level==30 and frames[9].level==20)
H.SetCritSize(true,1.5); assert(frames[8].scale==1.5 and frames[9].scale==1)
H.SetCritSize(false,1.5); assert(frames[8].scale==1)
for i=1,4 do dispatch(frames[1],'UNIT_COMBAT','target','WOUND','',200+i,1) end
assert(frames[8].border[1].color[1]==.04) -- reused splat must lose crit trim
assert(frames[7].anchor[2]==plates.target) -- target lane follows target's plate
assert(frames[7].anchor[5]==GrinHitsDB.plateOffset)
local saved=plates.target
plates.target=nil
local beforeMissing=#fontCalls
dispatch(frames[1],'UNIT_COMBAT','target','WOUND','',101,1)
assert(#fontCalls==beforeMissing) -- no screen-centre fallback
plates.target=saved
dispatch(frames[1],'UNIT_COMBAT','target','WOUND','',102,1)
dispatch(frames[1],'NAME_PLATE_UNIT_REMOVED','nameplate1')
assert(frames[7].scripts.OnUpdate and frames[7].finishing)
local before=#fontCalls; grouped=true
dispatch(frames[1],'GROUP_ROSTER_UPDATE')
dispatch(frames[1],'UNIT_COMBAT','target','WOUND','',999,1)
assert(#fontCalls==before)
dispatch(frames[1],'UNIT_COMBAT','player','WOUND','',22,1)
assert(#fontCalls==before and values.floatingCombatTextCombatDamage_v2=='1')
H.SetDisplayOption('useParty',true)
dispatch(frames[1],'UNIT_COMBAT','player','WOUND','',23,1)
assert(fontCalls[#fontCalls]==23)
assert(frames[2].anchor[2]==plates.player)
now=2
for _,f in ipairs(frames) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f) end end
for _,f in ipairs(frames) do assert(not f.scripts.OnUpdate) end
SlashCmdList.GRINHITS('off'); before=#fontCalls
assert(values.floatingCombatTextCombatDamage_v2=='1')
dispatch(frames[1],'UNIT_COMBAT','player','WOUND','',24,1)
assert(#fontCalls==before)
''')
lua.execute('''
GrinHitsDB.enabled=true; grouped=false
local dispatch=frames[1].scripts.OnEvent
dispatch(frames[1],'GROUP_ROSTER_UPDATE')
-- Every frame measurement throws in this mock, matching the live client.
dispatch(frames[1],'UNIT_COMBAT','target','WOUND','',50,1)
assert(frames[8].active)
dispatch(frames[1],'NAME_PLATE_UNIT_REMOVED','nameplate1')
dispatch(frames[1],'PLAYER_TARGET_CHANGED')
assert(frames[8].active and frames[7].finishing)
plates.nameplate3=plates.target
dispatch(frames[1],'NAME_PLATE_UNIT_ADDED','nameplate3')
assert(not frames[7].scripts.OnUpdate and not frames[8].active)
local slots={{active=true,started=1,rank=10},{active=true,started=1.1,rank=30},
 {active=true,started=1.2,rank=20},{active=true,started=1.3,rank=40}}
assert(H.ChooseSlot(slots,5,1.4,1)==nil)
assert(H.ChooseSlot(slots,25,1.4,1)==1)
slots[2].rank=nil; assert(H.ChooseSlot(slots,5,1.4,1)==1)
assert(H.ChooseSlot(slots,5,3,3)==3)
function UnitIsPlayer() return false end
plates.nameplate1=plates.target
C_NamePlate.GetNamePlates=function() return {plates.target} end
C_Timer.NewTicker=function(_,callback)
 ticker={callback=callback,Cancel=function(self) self.cancelled=true end}; return ticker
end
local beforePreview=#frames
H.SetTestMode(true)
local count=#frames
assert(count==beforePreview+10 and H.testMode)
for i=1,20 do ticker.callback() end
assert(#frames==count) -- reuse the nearby preview pool
H.SetTestMode(false); assert(ticker.cancelled and not H.testMode)
for _,f in ipairs(frames) do assert(not f.scripts.OnUpdate) end
''')
lua.execute((root/'GrinHits/Settings.lua').read_text(),'GrinHits',ns)
lua.execute('''
Settings={RegisterCanvasLayoutCategory=function(panel) settingsPanel=panel; return {GetID=function() return 42 end} end,
 RegisterAddOnCategory=function() end,OpenToCategory=function(id) assert(id==42) end}
StaticPopupDialogs={}
function StaticPopup_Show(id) shownDialog=id end
function StaticPopup_Hide(id) if shownDialog==id then shownDialog=nil end end
ColorPickerFrame={
 SetupColorPickerAndShow=function(self,info)
  self.info=info; self.shown=true; self.cancelFunc=info.cancelFunc
  self.r,self.g,self.b=info.r,info.g,info.b; info.swatchFunc()
 end,
 IsShown=function(self) return self.shown end,
 Hide=function(self) self.shown=false end,
 GetExtraInfo=function(self) return self.info.extraInfo end,
 GetColorRGB=function(self) return self.r,self.g,self.b end,
}
H.CreateSettings(); H.OpenSettings()
local controls,sliders={},{}
for _,frame in ipairs(frames) do
 local title=rawget(frame,'title') or (rawget(frame,'Text') and frame.Text.value)
 if title then controls[title]=frame end
 if frame.scripts.OnValueChanged then sliders[#sliders+1]=frame end
end
local function click(title)
 local control=assert(controls[title],title)
 control.scripts.OnClick(control)
end
settingsPanel.scripts.OnShow()
local function panelSample()
 for _,frame in ipairs(frames) do
  if rawget(frame,'unit')=='panelSample' then return frame end
 end
end
local sample=assert(panelSample())
local sidebar=sample.fixedAnchor.parent
settingsCanvas=sample.fixedAnchor
assert(sidebar.parent==settingsPanel and controls['Replay sample'].parent==sidebar)
assert(controls['Test once'].parent==sidebar and sample.scripts.OnUpdate)
assert(sample.slots[1].active and not sample.slots[1].isCrit and type(sample.slots[1].rank)=='number')
now=now+.45; table.remove(timerQueue,1)()
assert(sample.slots[2].active and sample.slots[2].isCrit)
click('Replay sample'); assert(sample.scripts.OnUpdate)
local zeros=controls['Show 0 for misses and avoids']
assert(not zeros.checked)
zeros:SetChecked(true); click('Show 0 for misses and avoids')
assert(GrinHitsDB.zeroAvoids and sample.slots[1].number.value=='0')
zeros:SetChecked(false); click('Show 0 for misses and avoids')
assert(({Miss=true,Dodge=true,Resist=true})[sample.slots[1].number.value])
click('Test once'); assert(not sample.scripts.OnUpdate)
sliders[1].scripts.OnMouseUp(sliders[1]); assert(sample.scripts.OnUpdate)
assert(#sliders==2 and sliders[1].enabled and not sliders[2].enabled)
local larger=controls['Enlarge critical hits']
larger:SetChecked(true); click('Enlarge critical hits')
assert(sliders[2].enabled)
sliders[2]:SetValue(1.75); assert(GrinHitsDB.critScale==1.75)
larger:SetChecked(false); click('Enlarge critical hits')
assert(not sliders[2].enabled and GrinHitsDB.critScale==1.75)
local colorCheck=controls['Color all damage by spell school']
local options=colorCheck.parent
assert(options.parent.scrollChild==options and options.parent.ScrollBar.autoHide)
assert(not colorCheck.checked)
colorCheck:SetChecked(true); click('Color all damage by spell school')
assert(GrinHitsDB.schoolColors)
local picker=ColorPickerFrame
local function setPicker(r,g,b)
 picker.r,picker.g,picker.b=r,g,b
 picker.info.swatchFunc()
end
for _,school in ipairs(H.schools) do
 click(school.name)
 assert(picker.shown and picker.info.r==school.color[1] and sample.slots[1].damageSchool==school.mask)
 setPicker(.11,.22,.33)
 assert(H.GetPaletteColor(school.mask)[2]==.22 and controls[school.name].rgb[3]==.33)
 assert(sample.slots[1].fill[1].color[2]==.22)
 picker.cancelFunc(); picker:Hide()
 assert(not GrinHitsDB.palette[school.mask] and controls[school.name].rgb[3]==school.color[3])
end
local initialBlend=H.GetPaletteColor(20)
click('Fire'); setPicker(.2,.3,.4); picker:Hide() -- accept
assert(H.GetPaletteColor(20)[1]==(.2+.10)/2 and H.GetPaletteColor(20)~=initialBlend)
click('Fire'); setPicker(0,0,0); picker.cancelFunc(); picker:Hide()
assert(GrinHitsDB.palette[4][1]==.2)
colorCheck:SetChecked(false); click('Color all damage by spell school')
click('Crit border')
assert(sample.slots[1].isCrit and picker.info.r==1 and picker.info.g==.78)
setPicker(.4,.5,.7)
assert(sample.slots[1].border[1].color[3]==.7 and sample.slots[1].fill[1].color[1]==.62)
picker:Hide()
click('Crit border'); setPicker(1,1,1); picker.cancelFunc(); picker:Hide()
assert(GrinHitsDB.palette.critBorder[3]==.7 and controls['Crit border'].rgb[2]==.5)
colorCheck:SetChecked(true); click('Color all damage by spell school')
click('Default')
assert(not next(GrinHitsDB.palette) and H.GetPaletteColor(20)[1]==initialBlend[1])
assert(controls.Fire.rgb[1]==.94 and controls.Fire.rgb[2]==.47 and controls.Fire.rgb[3]==.04)
assert(GrinHitsDB.schoolColors and GrinHitsDB.critScale==1.75)
assert(controls['Crit border'].rgb[2]==.78)
local enemies=controls['Enemies']
local scrolling=assert(controls['Keep scrolling combat text'])
assert(not scrolling.checked and not GrinHitsDB.keepScrollingText)
scrolling:SetChecked(true); click('Keep scrolling combat text')
assert(GrinHitsDB.keepScrollingText and not GrinHitsDB.blizzardTextBackup)
assert(values.enableFloatingCombatText=='1' and values.floatingCombatTextCombatHealing_v2=='0')
assert(values.floatingCombatTextCombatDamage_v2=='1' and H.IsActive())
scrolling:SetChecked(false); click('Keep scrolling combat text')
assert(values.enableFloatingCombatText=='0' and values.floatingCombatTextCombatDamage_v2=='0')
local filter=controls['Only my outgoing damage (experimental)']
filter:SetChecked(true); click('Only my outgoing damage (experimental)')
assert(GrinHitsDB.personalOnly)
filter:SetChecked(false); click('Only my outgoing damage (experimental)')
for title,key in pairs({Solo='useSolo',Party='useParty',Raid='useRaid'}) do
 local previous=GrinHitsDB[key]
 controls[title]:SetChecked(not previous); click(title)
 assert(GrinHitsDB[key]~=previous)
 controls[title]:SetChecked(previous); click(title)
end
local otherFights=controls["Show damage in other players' fights"]
assert(not otherFights.checked)
otherFights:SetChecked(true); click("Show damage in other players' fights")
assert(GrinHitsDB.otherFights)
assert(enemies.parent.parent==options and enemies.checked and sample.scripts.OnUpdate)
enemies:SetChecked(false); click('Enemies')
assert(not controls['Include enemies in groups'] and GrinHitsDB.target=='off')
enemies:SetChecked(true); click('Enemies')
assert(GrinHitsDB.target=='all')
local repeatPreview=controls['Repeat until settings close']
assert(repeatPreview.parent==sidebar)
repeatPreview:SetChecked(true); click('Repeat until settings close')
sliders[1].scripts.OnMouseUp(sliders[1])
assert(H.testMode and not sample.scripts.OnUpdate); settingsPanel.scripts.OnHide()
assert(not H.testMode and ticker.cancelled)
settingsPanel.scripts.OnShow(); assert(not repeatPreview.checked)
assert(colorCheck.checked and sample.scripts.OnUpdate)
colorCheck:SetChecked(false); click('Color all damage by spell school')
for _,entry in ipairs(H.styles) do
 local found=false
 for _,button in ipairs(frames) do
  if rawget(button,'caption') then
   button.scripts.OnClick(button)
   if GrinHitsDB.style==entry[1] then found=true; break end
  end
 end
 assert(found)
 frames[1].scripts.OnEvent(frames[1],'PLAYER_TARGET_CHANGED')
 now=now+2
 frames[1].scripts.OnEvent(frames[1],'UNIT_COMBAT','target','WOUND','CRITICAL',1248,1)
 local rendered=false
 for _,slot in ipairs(frames[7].slots) do
  if slot.active and slot.started==now and slot.artStyle==entry[1] and slot.isCrit then rendered=true end
 end
 assert(rendered)
end
H.SetStyle('unknown'); assert(GrinHitsDB.style=='Splat')
H.SetStyle('Star'); H.SetScale(1.8); H.SetCritSize(true,1.6)
H.SetDisplayOption('schoolColors',true); click('Fire'); setPicker(.22,.44,.66); picker:Hide()
click('Crit border'); setPicker(.1,.2,.3); picker:Hide()
GrinHitsDB.positions.player={x=17,y=29}; GrinHitsDB.plateOffset=-60; GrinHitsDB.enemyMode='all'
H.SyncBlizzardText()
local backup=assert(GrinHitsDB.blizzardTextBackup)
click('Reset settings'); assert(shownDialog and GrinHitsDB.scale==1.8)
StaticPopup_Hide(shownDialog); assert(GrinHitsDB.style=='Star' and H.GetPaletteColor(4)[1]==.22)
repeatPreview:SetChecked(true); click('Repeat until settings close')
click('Reset settings'); StaticPopupDialogs[shownDialog].OnAccept(); StaticPopup_Hide(shownDialog)
assert(not H.testMode and ticker.cancelled and not repeatPreview.checked)
assert(GrinHitsDB.style=='Splat' and GrinHitsDB.scale==1 and not GrinHitsDB.largeCrits and GrinHitsDB.critScale==1.3)
assert(GrinHitsDB.target=='all' and GrinHitsDB.enemyMode==nil and GrinHitsDB.plateOffset==-32 and not next(GrinHitsDB.positions))
assert(not GrinHitsDB.otherFights and not otherFights.checked)
assert(GrinHitsDB.blizzardTextBackup==backup and not next(GrinHitsDB.palette) and H.GetPaletteColor(4)[1]==.94)
assert(controls['Crit border'].rgb[2]==.78)
assert(not colorCheck.checked and sliders[1].value==1 and not sliders[2].enabled)
settingsPanel.scripts.OnHide()
local before=#fontCalls
while #timerQueue>0 do table.remove(timerQueue,1)() end
assert(#fontCalls==before and not sample.scripts.OnUpdate)
''')
lua.execute('''
local dispatch=frames[1].scripts.OnEvent
local portrait={IsVisible=function() return true end}
PlayerFrame={IsVisible=function() return true end,PlayerFrameContainer={PlayerPortrait=portrait}}
plates.player=nil
GrinHitsDB.healing=true
H.SetDisplayOption('enemy',false)
dispatch(frames[1],'UNIT_COMBAT','player','HEAL','',71)
assert(frames[2].anchor[2]==portrait and fontCalls[#fontCalls]==71)
assert(frames[2].anchor[5]+frames[2].slots[2].anchor[3]==0) -- diamond's middle row is at the portrait center
H.SetDisplayOption('body',true)
dispatch(frames[1],'UNIT_COMBAT','player','WOUND','',72)
assert(frames[2].anchor[2]==portrait and fontCalls[#fontCalls]==72)
assert(frames[2].anchor[5]==20)
H.SetDisplayOption('player',false)
local before=#fontCalls
dispatch(frames[1],'UNIT_COMBAT','player','HEAL','',73)
assert(#fontCalls==before)
plates.nameplate4={IsShown=function() return true end,IsForbidden=function() return false end,namePlateUnitToken='nameplate4'}
dispatch(frames[1],'NAME_PLATE_UNIT_ADDED','nameplate4')
local watcher=frames[#frames]
function UnitCanAttack() return false end
function UnitCanAssist() return true end
watcher.scripts.OnEvent(watcher,'UNIT_COMBAT','nameplate4','HEAL','',74)
assert(fontCalls[#fontCalls]==74)
before=#fontCalls
plates.target=plates.nameplate4
watcher.scripts.OnEvent(watcher,'UNIT_COMBAT','nameplate4','HEAL','',75)
assert(#fontCalls==before)
dispatch(frames[1],'UNIT_COMBAT','target','HEAL','',75)
assert(#fontCalls==before+1 and fontCalls[#fontCalls]==75)
H.SetDisplayOption('friendly',false)
dispatch(frames[1],'UNIT_COMBAT','target','HEAL','',76)
assert(#fontCalls==before+1)
''')
lua.execute('''
local dispatch=frames[1].scripts.OnEvent
GrinHitsDB.player=true
local function color(action,school)
    now=now+2
    dispatch(frames[1],'UNIT_COMBAT','player',action,'',47,school)
    for _,slot in ipairs(frames[2].slots) do
        if slot.active and slot.started==now then return slot.fill[1].color end
    end
    error('expected a splat')
end
assert(not GrinHitsDB.schoolColors and color('WOUND',8)[1]==.62)
H.SetDisplayOption('schoolColors',true)
for mask,red in pairs({[1]=.62,[2]=.76,[4]=.94,[8]=.16,[16]=.10,[32]=.27,[64]=.69}) do
    assert(color('WOUND',mask)[1]==red)
end
local blended=color('WOUND',20) -- Frostfire
assert(blended[1]==(.94+.10)/2 and blended[2]==(.47+.56)/2 and blended[3]==(.04+.67)/2)
for _,mask in ipairs({0,128,4.5}) do assert(color('WOUND',mask)[1]==.62) end
assert(color('WOUND',nil)[1]==.62)
local hidden={}
function issecretvalue(v) return rawequal(v,hidden) end
assert(color('WOUND',hidden)[1]==.62)
assert(color('HEAL',4)[1]==.55 and color('DODGE',4)[1]==.08)
H.SetDisplayOption('schoolColors',false)
assert(color('WOUND',4)[1]==.62)
H.SetPaletteColor('critBorder',.15,.25,.35)
for _,action in ipairs({'WOUND','HEAL','DODGE'}) do
    now=now+2
    dispatch(frames[1],'UNIT_COMBAT','player',action,'CRITICAL',82,4)
    local slot
    for _,s in ipairs(frames[2].slots) do if s.active and s.started==now then slot=s end end
    assert(slot and slot.border[1].color[2]==(action=='DODGE' and .025 or .25))
end
H.ResetColors()
''')
lua.execute('''
local function previewColors(enabled)
    H.SetDisplayOption('schoolColors',enabled)
    local seen,crits={},0
    local start=#fontCalls
    SlashCmdList.GRINHITS('test')
    for i=1,9 do
        for _,lane in ipairs(frames) do
            if lane.preview==true then
                for _,slot in ipairs(lane.slots) do
                    if slot.active and slot.started==now then
                        local red=slot.fill[1].color[1]
                        seen[red]=(seen[red] or 0)+1
                        if slot.isCrit then crits=crits+1 end
                    end
                end
            end
        end
        if i<9 then now=now+.45; table.remove(timerQueue,1)() end
    end
    assert(#timerQueue==0 and crits==1 and seen[.55]==1 and seen[.08]==1)
    return seen
end
local seen=previewColors(true)
for _,red in ipairs({.62,.76,.94,.16,.10,.27,.69}) do assert(seen[red]==1) end
assert(previewColors(false)[.62]==7)
SlashCmdList.GRINHITS('test'); H.StopQuickPreview()
local before=#fontCalls; table.remove(timerQueue,1)()
assert(#fontCalls==before and #timerQueue==0)
''')
lua.execute('''
local function plate(unit)
 return {GetUnit=function() return unit end,IsShown=function() return true end,IsForbidden=function() return false end}
end
local enemy,friend,own=plate('nameplate5'),plate('nameplate6'),plate('nameplate7')
plates.nameplate5=enemy; plates.nameplate6=friend; plates.nameplate7=own; plates.player=own
C_NamePlate.GetNamePlates=function() return {own,friend,enemy} end
function UnitCanAttack(_,u) return u=='nameplate5' end
function UnitCanAssist(_,u) return u=='nameplate6' or u=='nameplate7' end
local portrait=PlayerFrame.PlayerFrameContainer.PlayerPortrait
local function anchors()
 local result={}
 for _,lane in ipairs(frames) do
  if lane.preview==true and lane.scripts.OnUpdate then result[lane.anchor[2]]=(result[lane.anchor[2]] or 0)+1 end
 end
 return result
end
GrinHitsDB.player=true; GrinHitsDB.friendly=true; GrinHitsDB.target='solo'
GrinHitsDB.selfAnchor='portrait'; GrinHitsDB.healing=false; grouped=false
SlashCmdList.GRINHITS('test')
local hits=anchors()
assert(hits[portrait]==1 and hits[friend]==1 and hits[enemy]==1 and not hits[own])
local steps=1
while #timerQueue>0 do now=now+.45; table.remove(timerQueue,1)(); steps=steps+1 end
assert(steps==8) -- deck omits the healing sample
grouped=true; GrinHitsDB.selfAnchor='body'
H.SetDisplayOption('useParty',true)
frames[1].scripts.OnEvent(frames[1],'GROUP_ROSTER_UPDATE')
H.SetTestMode(true); hits=anchors()
assert(hits[own]==1 and hits[friend]==1 and hits[enemy]==1 and not hits[portrait])
H.SetDisplayOption('friendly',false); H.SetDisplayOption('player',false)
H.SetDisplayOption('enemy',false)
ticker.callback(); assert(not next(anchors()))
H.SetDisplayOption('enemy',true); ticker.callback()
assert(anchors()[enemy]==1)
H.SetTestMode(false); assert(not next(anchors()))
-- The in-panel preview works without any portrait or visible nameplates.
PlayerFrame=nil; plates={}; C_NamePlate.GetNamePlates=function() return {} end
local canvas=settingsCanvas
H.PreviewInPanel(canvas)
local panelLane
for _,f in ipairs(frames) do if f.fixedAnchor==canvas then panelLane=f end end
assert(panelLane and panelLane.anchor[2]==canvas and panelLane.scripts.OnUpdate)
now=now+.1; panelLane.scripts.OnUpdate(panelLane)
assert(panelLane.scripts.OnUpdate)
H.StopQuickPreview(); assert(not panelLane.scripts.OnUpdate)
local before=#fontCalls; table.remove(timerQueue,1)()
assert(#fontCalls==before)
''')
lua.execute('''
-- A spectator can watch or select somebody else's mob without participating.
local events=frames[1]
function UnitCanAttack(_,unit) return unit~='nameplate9' end
function UnitCanAssist(_,unit) return unit=='nameplate9' end
local mobVictim
function UnitIsUnit(unit,other)
 if unit=='nameplate8target' then return other==mobVictim end
 return unit==other
end
local function watch(unit)
 plates[unit]={namePlateUnitToken=unit,IsShown=function() return true end,IsForbidden=function() return false end}
 events.scripts.OnEvent(events,'NAME_PLATE_UNIT_ADDED',unit)
 return frames[#frames]
end
local strangerMob=watch('nameplate8')
local strangerPet=watch('nameplate9')
local function displayed(frame,unit,action)
 now=now+2
 local before=#fontCalls
 frame.scripts.OnEvent(frame,'UNIT_COMBAT',unit,action or 'WOUND','',56,1)
 return #fontCalls>before
end
GrinHitsDB.friendly=true; GrinHitsDB.healing=true; GrinHitsDB.target='all'
GrinHitsDB.otherFights=false
assert(not displayed(strangerMob,'nameplate8'))
plates.target=plates.nameplate8; threat.player.target=nil
assert(not displayed(events,'target')) -- selecting a stranger's mob does not include it
plates.target=nil
local restricted={}
function issecretvalue(value) return rawequal(value,restricted) end
threat.player.nameplate8=restricted
assert(not displayed(strangerMob,'nameplate8'))
threat.player.nameplate8=0; assert(displayed(strangerMob,'nameplate8')) -- on its threat table
threat.player.nameplate8=nil; hasPet=true
threat.pet.nameplate8=1; assert(displayed(strangerMob,'nameplate8'))
threat.pet.nameplate8=nil; mobVictim='player'; assert(displayed(strangerMob,'nameplate8'))
mobVictim='pet'; assert(displayed(strangerMob,'nameplate8'))
mobVictim='other'; assert(not displayed(strangerMob,'nameplate8'))
assert(not displayed(strangerPet,'nameplate9'))
partyUnit='nameplate9'; assert(displayed(strangerPet,'nameplate9'))
partyUnit=nil; raidUnit='nameplate9'; assert(displayed(strangerPet,'nameplate9'))
raidUnit=nil; assert(displayed(strangerPet,'nameplate9','HEAL'))
H.SetDisplayOption('otherFights',true)
assert(displayed(strangerMob,'nameplate8') and displayed(strangerPet,'nameplate9'))
GrinHitsDB.target='off'; grouped=true
assert(not displayed(strangerMob,'nameplate8'))
H.SetDisplayOption('otherFights',false)
assert(not displayed(strangerPet,'nameplate9'))
''')
lua.execute('''
local events=frames[1]
local function event(name,...) events.scripts.OnEvent(events,name,...) end
local function drain()
 now=now+1
 while #timerQueue>0 do table.remove(timerQueue,1)() end
end
local function hit(action,amount,flags)
 event('UNIT_COMBAT','target',action or 'WOUND',flags or '',amount or 172,1)
end
local function swing() event('PLAYER_SWING',2.5,0) end
local function counts(callback,expected)
 now=now+2
 local start=#fontCalls
 callback()
 drain()
 assert(#fontCalls-start==expected,'expected '..expected..' splats, saw '..(#fontCalls-start))
end
grouped=false; raid=false
event('GROUP_ROSTER_UPDATE')
H.SetDisplayOption('enemy',true)
H.SetDisplayOption('personalOnly',true)
plates.target=plates.nameplate8
function UnitName(unit) if unit=='target' then return 'Wolf' end end
C_Spell={IsSpellHarmful=function(spell) return spell==123 end}
drain()
counts(function() hit() end,0)
counts(function() swing(); now=now+.05; hit() end,1)
assert(fontCalls[#fontCalls]==172)
counts(function() hit(); now=now+.05; swing() end,1)
counts(function() swing(); hit(); hit() end,0)
counts(function() hit(); hit(); swing() end,0)
counts(function() swing(); hit(); swing() end,0)
counts(function() swing(); now=now+.2; hit() end,0)
counts(function() swing(); hit(); event('PLAYER_TARGET_CHANGED') end,1)
counts(function() swing(); hit(); H.SetDisplayOption('personalOnly',false) end,0)
H.SetDisplayOption('personalOnly',true)
local function cast(target,spell)
 event('UNIT_SPELLCAST_SENT','player',target,'cast1',spell)
 event('UNIT_SPELLCAST_SUCCEEDED','player','cast1',spell)
end
counts(function() cast('Wolf',123); hit() end,1)
counts(function() cast('Wolf',123); now=now+.85; hit() end,1)
-- Advance a real deadline-ordered mock clock. A projectile displays after
-- the current event batch, without an impact delay or fade-in.
local originalAfter=C_Timer.After
local timers={}
C_Timer.After=function(delay,callback) timers[#timers+1]={at=now+delay,callback=callback} end
local function advance(delay)
 local finish=now+delay
 while true do
  table.sort(timers,function(a,b) return a.at<b.at end)
  if not timers[1] or timers[1].at>finish then break end
  local timer=table.remove(timers,1); now=timer.at; timer.callback()
 end
 now=finish
end
advance(2)
local rendered=#fontCalls
cast('Wolf',123); advance(.8); hit()
assert(#fontCalls==rendered)
advance(.016); assert(#fontCalls==rendered+1)
local slot=frames[7].slots[(frames[7].next+2)%4+1]
assert(slot.alpha==1)
advance(3); assert(#fontCalls==rendered+1 and #timers==0)
-- The reported solo fight: the first shot generates a cast and a swing at
-- exactly .500. The closing impact and target/nameplate loss share a frame.
local oldPlate=plates.target
local opaque={}
function issecretvalue(v) return rawequal(v,opaque) end
local function impactPair()
 event('UNIT_COMBAT','nameplate8','WOUND','',opaque,1)
 event('UNIT_COMBAT','target','WOUND','',opaque,1)
end
local function renderedHits(start)
 local count=0
 for i=start+1,#fontCalls do if rawequal(fontCalls[i],opaque) then count=count+1 end end
 return count
end
local function replaySoloFight(castTime,firstFlight,nextSwing,secondFlight,secondTargetChange,removalDelay,readable)
 local start=#fontCalls
 event('UNIT_SPELLCAST_SENT','player','Wolf','shot1',123)
 advance(castTime)
 event('UNIT_SPELLCAST_SUCCEEDED','player','shot1',123); event('PLAYER_SWING',1.75,2)
 advance(firstFlight); impactPair(); advance(nextSwing)
 event('UNIT_SPELLCAST_SUCCEEDED','player','shot2',123); event('PLAYER_SWING',1.75,2)
 advance(secondFlight)
 assert(renderedHits(start)==1,'first solo shot was dropped or duplicated')
 impactPair()
 plates.target=nil; plates.nameplate8=nil
 event('PLAYER_TARGET_CHANGED')
 if secondTargetChange then advance(secondTargetChange); event('PLAYER_TARGET_CHANGED') end
 advance(removalDelay); event('NAME_PLATE_UNIT_REMOVED','nameplate8')
 advance(.31)
 local lane=frames[7]
 if readable then
  assert(renderedHits(start)==2 and lane.scripts.OnUpdate)
  local anchor=lane.anchor
  assert(anchor[2]==UIParent and anchor[3]=='BOTTOMLEFT')
  assert(anchor[4]==360*.6/(.8*GrinHitsDB.scale))
  assert(anchor[5]==200*.6/(.8*GrinHitsDB.scale)+GrinHitsDB.plateOffset)
  advance(.1); lane.scripts.OnUpdate(lane)
 else
  assert(renderedHits(start)==1 and not lane.scripts.OnUpdate)
 end
 plates.target=oldPlate; plates.nameplate8=oldPlate
 event('NAME_PLATE_UNIT_ADDED','nameplate8'); advance(1.5)
 if lane.scripts.OnUpdate then lane.scripts.OnUpdate(lane) end
 assert(not lane.scripts.OnUpdate)
end
local reads=0
oldPlate.GetCenter=function() reads=reads+1; return 360,200 end
oldPlate.GetEffectiveScale=function() return .6 end
oldPlate.IsAnchoringRestricted=function() return true end
oldPlate.IsAnchoringSecret=function() return false end
replaySoloFight(.500,.987,.764,.621,nil,0)
oldPlate.IsAnchoringRestricted=function() return false end
oldPlate.IsAnchoringSecret=function() return opaque end
replaySoloFight(.447,1.553,.212,1.527,.077,.134)
assert(reads==0,'restricted geometry was measured')
oldPlate.IsAnchoringSecret=function() return false end
replaySoloFight(.500,.987,.764,.621,nil,0,true)
replaySoloFight(.447,1.553,.212,1.527,.077,.134,true)
-- Two observed removal delays exceeded the 250 ms position lifetime.
replaySoloFight(.500,.987,.764,1.419,nil,.273,true)
replaySoloFight(.500,.987,.764,1.146,.073,.200,true)
assert(reads>0)
-- The last impact can arrive on the mob's own plate after losing the target.
-- The matched splat follows that plate and then detaches with the normal fade.
local function latePlateHit(inGroup)
 H.SetDisplayOption('useParty',true)
 grouped=inGroup; event('GROUP_ROSTER_UPDATE')
 local start=#fontCalls
 advance(2); swing(); advance(.04)
 plates.target=nil; event('PLAYER_TARGET_CHANGED')
 local canAttack=UnitCanAttack
 UnitCanAttack=function() return false end
 event('UNIT_COMBAT','nameplate9','WOUND','',opaque,1)
 event('UNIT_COMBAT','nameplate8','WOUND','',opaque,1)
 UnitCanAttack=canAttack
 advance(.016)
 assert(renderedHits(start)==1,'original plate impact after target loss')
 local lane
 for _,f in ipairs(frames) do if rawget(f,'unit')=='nameplate8' then lane=f end end
 assert(lane and lane.anchor[2]==oldPlate)
 advance(.15); lane.scripts.OnUpdate(lane)
 plates.nameplate8=nil; event('NAME_PLATE_UNIT_REMOVED','nameplate8')
 assert(lane.scripts.OnUpdate and lane.anchor[2]==UIParent and lane.anchor[3]=='BOTTOMLEFT')
 advance(1.4); lane.scripts.OnUpdate(lane)
 assert(not lane.scripts.OnUpdate and renderedHits(start)==1)
 plates.target=oldPlate; plates.nameplate8=oldPlate; event('NAME_PLATE_UNIT_ADDED','nameplate8')
end
latePlateHit(false); latePlateHit(true)
grouped=false; event('GROUP_ROSTER_UPDATE')
-- The next-frame timer may run after losing both aliases, before either event.
advance(2); local start=#fontCalls
swing(); impactPair(); plates.target=nil; plates.nameplate8=nil; advance(.016)
assert(renderedHits(start)==1)
event('PLAYER_TARGET_CHANGED'); advance(.273); event('NAME_PLATE_UNIT_REMOVED','nameplate8')
assert(renderedHits(start)==1)
plates.target=oldPlate; plates.nameplate8=oldPlate; event('NAME_PLATE_UNIT_ADDED','nameplate8')
-- A reused token cannot receive the dying mob's outstanding action.
advance(2); start=#fontCalls; swing(); plates.target=nil; event('PLAYER_TARGET_CHANGED')
plates.nameplate8=plates.nameplate9; event('NAME_PLATE_UNIT_ADDED','nameplate8')
event('UNIT_COMBAT','nameplate8','WOUND','',opaque,1); advance(.3)
assert(renderedHits(start)==0)
plates.target=oldPlate; plates.nameplate8=oldPlate; event('NAME_PLATE_UNIT_ADDED','nameplate8')
-- A moving plate is sampled while attached. Removing it preserves the last
-- readable position, slot, and original fade time, even after reuse.
local lane=frames[7]
advance(2); cast('Wolf',123); advance(.4); hit(); advance(.016)
local liveSlot=lane.slots[(lane.next+2)%4+1]
local started=liveSlot.started
oldPlate.GetCenter=function() return 410,220 end
advance(.1); lane.scripts.OnUpdate(lane)
event('NAME_PLATE_UNIT_REMOVED','nameplate8')
assert(lane.anchor[3]=='BOTTOMLEFT' and lane.anchor[4]==410*.6/(.8*GrinHitsDB.scale))
event('NAME_PLATE_UNIT_ADDED','nameplate8')
assert(liveSlot.active and liveSlot.started==started)
advance(1.1); lane.scripts.OnUpdate(lane); assert(liveSlot.active and liveSlot.alpha>0 and liveSlot.alpha<1)
advance(.35); lane.scripts.OnUpdate(lane); assert(not liveSlot.active)
-- Unreadable or stale points leave the splat attached to its original plate until reuse.
for _,scenario in ipairs({'stale','became restricted','secret coordinates'}) do
 advance(2); oldPlate.IsAnchoringRestricted=function() return false end
 oldPlate.GetCenter=function() if scenario=='secret coordinates' then return opaque,220 end; return 410,220 end
 cast('Wolf',123); advance(.4); hit(); advance(.016)
 if scenario=='stale' then advance(.3)
 elseif scenario=='became restricted' then oldPlate.IsAnchoringRestricted=function() return true end end
 event('NAME_PLATE_UNIT_REMOVED','nameplate8')
 assert(lane.scripts.OnUpdate and lane.finishing and lane.anchor[2]==oldPlate,scenario)
 event('NAME_PLATE_UNIT_ADDED','nameplate8')
 assert(not lane.scripts.OnUpdate,scenario)
end
oldPlate.IsAnchoringRestricted=function() return true end
-- The live wand trace lost its last displayed splat 228 ms after display.
-- Hold it on the original unreadable frame, then fade without measuring or moving it.
advance(2); swing(); hit(); advance(.016)
local final=lane.lastSlot
advance(.228); plates.target=nil; plates.nameplate8=nil
event('NAME_PLATE_UNIT_REMOVED','nameplate8')
local nextMob={namePlateUnitToken='nameplate6',IsShown=function() return true end,IsForbidden=function() return false end}
plates.nameplate6=nextMob; plates.target=nextMob
event('NAME_PLATE_UNIT_ADDED','nameplate6'); event('PLAYER_TARGET_CHANGED')
swing(); hit(); advance(.016)
assert(final.active and lane.anchor[2]==oldPlate and fontCalls[#fontCalls]==172)
advance(.85); lane.scripts.OnUpdate(lane)
assert(final.active and final.alpha==1 and lane.anchor[2]==oldPlate)
advance(.25); lane.scripts.OnUpdate(lane)
assert(final.active and final.alpha>0 and final.alpha<1 and lane.anchor[2]==oldPlate)
advance(.25); lane.scripts.OnUpdate(lane); assert(not final.active)
plates.target=oldPlate; plates.nameplate8=oldPlate; event('NAME_PLATE_UNIT_ADDED','nameplate8')

-- Two Pain casts with a target switch, reproducing the 3.06 and 2.98 second
-- gaps from the saved trace. Both unit aliases report the second mob's tick.
local other={namePlateUnitToken='nameplate7',IsShown=function() return true end,IsForbidden=function() return false end}
plates.nameplate7=other; event('NAME_PLATE_UNIT_ADDED','nameplate7')
local originalHarmful=C_Spell.IsSpellHarmful
C_Spell.IsSpellHarmful=function(id) return H.painRanks[id] or originalHarmful(id) end
local function tickHit(unit,school)
 event('UNIT_COMBAT',unit,'WOUND','CRITICAL',opaque,school or 32)
end
advance(2); start=#fontCalls; cast('Wolf',589)
advance(1.309); plates.target=other; event('PLAYER_TARGET_CHANGED'); cast('Wolf',10894)
advance(1.751); tickHit('nameplate8'); advance(.02)
assert(renderedHits(start)==1)
advance(1.208); tickHit('target'); tickHit('nameplate7'); advance(.02)
assert(renderedHits(start)==2)
advance(1.712); tickHit('nameplate8',4); advance(.01)
assert(renderedHits(start)==2,'a fire impact was treated as Pain')
tickHit('nameplate8'); advance(.02); assert(renderedHits(start)==3)
advance(1.28); tickHit('target'); tickHit('target'); tickHit('nameplate7'); advance(.02)
assert(renderedHits(start)==3,'two shadow impacts in one batch were attributed to Pain')
advance(3); assert(renderedHits(start)==3,'invented a tick without an impact')
-- Reapplication restarts the cadence. Recycled tokens and resisted casts stop matching.
cast('Wolf',594); advance(1.3); tickHit('nameplate7'); advance(.02)
assert(renderedHits(start)==3)
advance(1.68); tickHit('nameplate7'); advance(.02); assert(renderedHits(start)==4)
event('NAME_PLATE_UNIT_REMOVED','nameplate7'); event('NAME_PLATE_UNIT_ADDED','nameplate7')
advance(2.98); tickHit('nameplate7'); advance(.02); assert(renderedHits(start)==4)
cast('Wolf',970); event('UNIT_COMBAT','target','RESIST','',0,32); advance(.02)
advance(2.98); tickHit('target'); advance(.02); assert(renderedHits(start)==4)
plates.target=oldPlate; event('PLAYER_TARGET_CHANGED')
advance(25); tickHit('target'); advance(.02); assert(renderedHits(start)==4)
C_Spell.IsSpellHarmful=originalHarmful
C_ClassTalents={GetActiveConfigID=function() return 42 end}
local rank=1
C_Traits={GetConfigInfo=function() return {treeIDs={7}} end,GetTreeNodes=function() return {8} end,
 GetNodeInfo=function() return {entryIDs={9},activeRank=rank} end,
 GetEntryInfo=function() return {definitionID=10} end,GetDefinitionInfo=function() return {spellID=15275} end}
assert(H.PainTicks()==7); rank=2; assert(H.PainTicks()==8); rank=0; assert(H.PainTicks()==6)
C_ClassTalents=nil; C_Traits=nil
C_Timer.After=originalAfter
counts(function() swing(); cast('Wolf',123); now=now+.8; hit() end,1)
counts(function() cast('Wolf',123); swing(); swing(); now=now+.8; hit() end,0)
counts(function() cast('Wolf',123); swing(); now=now+.8; hit(); hit() end,0)
counts(function() swing(); hit(); event('NAME_PLATE_UNIT_REMOVED','nameplate8'); event('PLAYER_TARGET_CHANGED') end,0)
counts(function() swing(); hit(); event('PLAYER_TARGET_CHANGED'); event('NAME_PLATE_UNIT_REMOVED','nameplate9') end,1)
counts(function()
 swing(); hit(); event('PLAYER_TARGET_CHANGED'); event('NAME_PLATE_UNIT_ADDED','nameplate8')
 event('NAME_PLATE_UNIT_REMOVED','nameplate8')
end,0)
counts(function()
 swing(); hit(); event('PLAYER_TARGET_CHANGED'); H.SetDisplayOption('personalOnly',false)
 event('NAME_PLATE_UNIT_REMOVED','nameplate8')
end,0)
H.SetDisplayOption('personalOnly',true)
counts(function() event('PLAYER_SWING',2.5,2); now=now+.65; hit() end,1)
counts(function() cast('Wolf',123); now=now+1.6; hit() end,1)
counts(function() cast('Wolf',123); now=now+2.3; hit() end,0)
counts(function() event('PLAYER_SWING',2.8,2); now=now+2.7; hit() end,1)
counts(function() event('PLAYER_SWING',4,2); now=now+3.1; hit() end,0)
counts(function() cast('Wolf',123); now=now+1.55; hit(); now=now+.1; swing() end,0)
counts(function() cast('Wolf',123); now=now+.75; hit(); hit() end,0)
counts(function() cast('Wolf',123); now=now+.6; swing(); hit() end,0)
counts(function() cast('Wolf',9); hit() end,0)
counts(function() cast('Other mob',123); hit() end,0)
counts(function() hit(); event('UNIT_SPELLCAST_SUCCEEDED','player','cast1',123) end,0)
local secret=setmetatable({}, {__tostring=function() error('formatted secret') end,
 __lt=function() error('compared secret') end,__add=function() error('added secret') end})
function issecretvalue(v) return rawequal(v,secret) end
counts(function() cast(secret,123); hit() end,0)
counts(function() swing(); hit('WOUND',secret,secret) end,1)
assert(rawequal(fontCalls[#fontCalls],secret))
local function plateHit()
 event('UNIT_COMBAT','nameplate8','WOUND',secret,secret,secret)
end
counts(function() swing(); plateHit() end,1)
counts(function() swing(); hit('WOUND',secret); plateHit() end,1)
counts(function() swing(); plateHit(); hit('WOUND',secret) end,1)
counts(function() swing(); plateHit(); plateHit(); hit(); hit() end,0)
counts(function() cast('Wolf',123); now=now+.9; plateHit() end,1)
assert(rawequal(fontCalls[#fontCalls],secret))
threat.player.target=1
counts(function() cast('',123); now=now+.4; hit() end,1)
counts(function() cast('different mob',123); hit() end,0)
threat.player.target=nil
counts(function() cast('',123); hit() end,0)
H.SetDisplayOption('zeroAvoids',true)
counts(function() swing(); hit('RESIST',0) end,1)
assert(fontCalls[#fontCalls]=='0')
H.SetDisplayOption('zeroAvoids',false)
counts(function() swing(); hit('WOUND',0,'DODGE') end,1)
assert(fontCalls[#fontCalls]=='Dodge')
H.SetDisplayOption('useParty',true); H.SetDisplayOption('useRaid',false)
counts(function() swing(); hit(); grouped=true; raid=true; event('GROUP_ROSTER_UPDATE') end,0)
assert(H.groupKey=='useRaid' and not H.IsActive() and values.floatingCombatTextCombatDamage_v2=='1')
counts(function() event('UNIT_COMBAT','player','WOUND','',67,1); swing(); hit() end,0)
H.SetTestMode(true); assert(not H.testMode)
raid=false; event('GROUP_ROSTER_UPDATE')
assert(H.groupKey=='useParty' and H.IsActive() and values.floatingCombatTextCombatDamage_v2=='0')
counts(function() cast('Wolf',123); swing(); hit() end,0)
counts(function() cast('Wolf',123); now=now+.8; hit() end,0)
counts(function() cast('Wolf',123); hit('WOUND',secret) end,1)
H.SetDisplayOption('useParty',false)
assert(not H.IsActive() and values.floatingCombatTextCombatDamage_v2=='1')
grouped=false; event('GROUP_ROSTER_UPDATE')
assert(H.IsActive() and values.floatingCombatTextCombatDamage_v2=='0')
H.SetDisplayOption('useSolo',false)
assert(not H.IsActive() and values.floatingCombatTextCombatDamage_v2=='1')
-- An originally disabled native damage CVar is enabled for the inactive
-- context and restored when the addon releases control on logout.
event('PLAYER_LOGOUT')
values.floatingCombatTextCombatDamage_v2='0'
event('PLAYER_ENTERING_WORLD')
assert(values.floatingCombatTextCombatDamage_v2=='1')
event('PLAYER_LOGOUT')
assert(values.floatingCombatTextCombatDamage_v2=='0')
''')
lua.execute('''
-- Load a saved palette, including an invalid entry from a hand-edited profile.
GrinHitsDB={schoolColors=true,palette={[4]={0,1,.25},[8]={.1,'bad',.2},critBorder={.6,.1,.2}}}
frames[1].scripts.OnEvent(frames[1],'ADDON_LOADED','GrinHits')
assert(GrinHitsDB.otherFights==false)
assert(H.GetPaletteColor(4)[1]==0 and H.GetPaletteColor(4)[2]==1)
assert(H.GetPaletteColor(8)[1]==.16 and not GrinHitsDB.palette[8])
assert(H.GetPaletteColor(20)[2]==(1+.56)/2)
assert(H.GetPaletteColor('critBorder')[1]==.6)
-- Legacy target visibility seeds the new group controls only once.
for mode,expected in pairs({solo=false,all=true}) do
 GrinHitsDB={target=mode}
 frames[1].scripts.OnEvent(frames[1],'ADDON_LOADED','GrinHits')
 assert(GrinHitsDB.target=='all' and GrinHitsDB.useSolo)
 assert(GrinHitsDB.useParty==expected and GrinHitsDB.useRaid==expected)
 GrinHitsDB.zeroAvoids=true; GrinHitsDB.useRaid=not expected
 frames[1].scripts.OnEvent(frames[1],'ADDON_LOADED','GrinHits')
 assert(GrinHitsDB.zeroAvoids and GrinHitsDB.useRaid~=expected)
end
for _,setting in ipairs({'off','solo','all'}) do
 GrinHitsDB={target=setting,enemyMode='solo',useSolo=false,useParty=true,useRaid=false}
 frames[1].scripts.OnEvent(frames[1],'ADDON_LOADED','GrinHits')
 assert(GrinHitsDB.target==(setting=='off' and 'off' or 'all') and not GrinHitsDB.enemyMode)
 assert(not GrinHitsDB.useSolo and GrinHitsDB.useParty and not GrinHitsDB.useRaid)
end
''')
lua.execute('''
-- Let a scrolling renderer own its settings, including deliberate changes
-- made while hitsplats are enabled or while the player is in a disabled raid.
local portraitHook
function CombatFeedback_OnCombatEvent() end
function hooksecurefunc(name,callback) assert(name=='CombatFeedback_OnCombatEvent'); portraitHook=callback end
H.HookPortraitText()
local portrait={feedbackText=CreateFrame('Frame')}
local dispatch=frames[1].scripts.OnEvent
grouped=false; raid=false; GrinHitsDB={keepScrollingText=true}
dispatch(frames[1],'ADDON_LOADED','GrinHits')
local writes=0
C_CVar.SetCVar=function(k,v) writes=writes+1; values[k]=v end
values.enableFloatingCombatText='1'; values.floatingCombatTextCombatDamage_v2='0'
dispatch(frames[1],'PLAYER_ENTERING_WORLD')
portrait.feedbackText:Show(); portraitHook(portrait); assert(not portrait.feedbackText.hidden)
local function splat(amount)
 now=now+2; plates.target=plates.nameplate8; threat.player.target=1
 dispatch(frames[1],'UNIT_COMBAT','target','WOUND','',amount,1)
 assert(fontCalls[#fontCalls]==amount)
end
splat(267)
values.floatingCombatTextCombatHealing_v2='1'
raid=true; dispatch(frames[1],'GROUP_ROSTER_UPDATE')
assert(not H.IsActive() and values.floatingCombatTextCombatDamage_v2=='0')
dispatch(frames[1],'PLAYER_LOGOUT'); dispatch(frames[1],'PLAYER_ENTERING_WORLD')
raid=false; dispatch(frames[1],'GROUP_ROSTER_UPDATE')
assert(writes==0 and H.IsActive() and values.floatingCombatTextCombatHealing_v2=='1')
H.SetDisplayOption('keepScrollingText',false)
assert(values.enableFloatingCombatText=='0' and values.floatingCombatTextCombatHealing_v2=='0')
portraitHook(portrait); assert(portrait.feedbackText.hidden)
H.SetDisplayOption('keepScrollingText',true)
assert(values.enableFloatingCombatText=='1' and values.floatingCombatTextCombatHealing_v2=='1')
assert(values.floatingCombatTextCombatDamage_v2=='0')
H.ResetSettings()
assert(not GrinHitsDB.keepScrollingText and values.enableFloatingCombatText=='0')
raid=true; dispatch(frames[1],'GROUP_ROSTER_UPDATE')
assert(values.floatingCombatTextCombatDamage_v2=='1' and GrinHitsDB.nativeDamageBackup=='0')
H.SetDisplayOption('keepScrollingText',true)
assert(values.floatingCombatTextCombatDamage_v2=='0' and not GrinHitsDB.nativeDamageBackup)
''')
print('PASS: scrolling combat text coexistence, final-hit replays, group modes, rendering and settings')

lua.execute("assert(SLASH_GRINHITS1 == '/grinsplats' and SLASH_GRINHITS3 == '/grinhitsplats')")
