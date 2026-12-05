"""Offline checks of recipient binding, timing, aura ownership and channel lifetime."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "test-runtime"))
from lupa.lua51 import LuaRuntime

lua = LuaRuntime(unpack_returned_tuples=True)
ns = lua.table()
lua.globals().H = ns
lua.execute((root / "GrinHits" / "Logic.lua").read_text(), "GrinHits", ns)
lua.execute((root / "GrinHits" / "Pain.lua").read_text(), "GrinHits", ns)
lua.execute((root / "GrinHits" / "Periodic.lua").read_text(encoding="utf-8"), "GrinHits", ns)
lua.execute("""
now=0; function GetTime() return now end
local work={}
C_Timer={After=function(delay,fn) work[#work+1]={now+delay,fn} end}
local function advance(t)
    now=t
    for i=#work,1,-1 do if work[i][1]<=now then table.remove(work,i)[2]() end end
end
function H.Trace() end
H.groupKey='useSolo'
local damage,position={},{}
local enemy1={unit='nameplate1'}
local enemy2={unit='nameplate2'}
local h=H.NewPeriodicTracker(function(p) return p.unit end,function() return position end,
  function(hit,removed) damage[#damage+1]={at=hit.at,plate=hit.plate,amount=hit.amount,removed=removed} end)
local function hit(p,unit,school,amount) return h:Impact(p,unit,true,'hit',amount or 42,false,school) end
H.periodicSpells={
    [19280]={school=32,period=3,duration=24}, [1111]={school=4,period=2,duration=8,direct=true},
    [2222]={school=16,period=1,duration=4,channel=true}, [3333]={school=8,period=2,duration=12,auraOnly=true}
}
-- Matches the player's real Plague recording at +3.105 and +6.107, also on
-- the original plate after retargeting. Never creates a hit from a timer.
assert(h:Bind(enemy1,19280,'A'))
advance(3.105); assert(hit(enemy1,'nameplate1',32,179)); hit(enemy1,'target',32,179)
advance(3.12); advance(6.107); assert(hit(enemy1,'nameplate1',32,197))
h:Remove('nameplate1',nil,true); assert(#damage==2 and damage[2].amount==197 and damage[2].removed)
advance(12); assert(#damage==2)
-- Overlapping different spells share no state. Hybrid application hits remain
-- eligible for the direct matcher; their later ticks use the periodic path.
assert(not h:Bind(enemy1,1111,'B')); advance(12.4); assert(h:Bind(enemy1,19280,'C'))
advance(14); assert(hit(enemy1,'target',4)); advance(14.1)
advance(15.4); assert(hit(enemy1,'nameplate1',32)); advance(15.5); assert(#damage==4)
h:Clear()
-- A harmful periodic aura can establish its own recipient, but a debuff owned
-- by someone else, other schools, and restricted fields cannot.
local aura,secret,reads=nil,false,0
C_Secrets={ShouldAurasBeSecret=function() return secret end, ShouldSpellAuraBeSecret=function() return false end}
canaccesstable=function() return true end
C_UnitAuras={GetUnitAuraBySpellID=function() assert(not secret); reads=reads+1; return aura end}
H.groupKey='useParty'; h:Remember(3333); local start=now
aura={spellId=3333,sourceUnit='party1',duration=12,expirationTime=start+12,timeMod=1}
advance(start+2); assert(not hit(enemy2,'nameplate2',8))
aura.sourceUnit='player'; assert(not hit(enemy2,'nameplate2',4)); secret=true
local previous=reads; assert(not hit(enemy2,'nameplate2',8) and reads==previous); secret=false
assert(hit(enemy2,'nameplate2',8)); advance(start+2.11); hit(enemy2,'nameplate2',8)
advance(start+2.3); assert(#damage==4,'ambiguous impacts attributed in party')
advance(start+4); hit(enemy2,'nameplate2',8); advance(start+4.3); assert(#damage==5)
aura=nil; advance(start+6); assert(not hit(enemy2,'nameplate2',8))
-- Channel ticks use the actual player cast interval. When interrupted,
-- subsequent ticks cannot match on a previously observed target.
h:Clear(); H.groupKey='useSolo'; start=now
UnitChannelInfo=function() return 'channel',nil,nil,start*1000,(start+3)*1000,false,false,2222 end
assert(h:Bind(enemy2,2222,'chan')); h:Channel('UNIT_SPELLCAST_CHANNEL_START','chan',2222,nil)
advance(start+.75); assert(hit(enemy2,'target',16)); advance(start+.8); assert(#damage==6)
h:Channel('UNIT_SPELLCAST_CHANNEL_STOP','chan',2222,nil)
advance(start+1.5); assert(not hit(enemy2,'target',16))
-- A future spell with explicit public damage school/cadence is still
-- eligible, and requires an actual player-owned aura at the destination.
h:Clear(); start=now; C_Spell={GetSpellDescription=function() return 'Deals 25 Fire damage every 2 sec.' end}
assert(not h:Bind(enemy1,55555,'new')); advance(start+2); assert(not hit(enemy1,'target',4))
aura={spellId=55555,sourceUnit='player',duration=10,expirationTime=start+10,timeMod=1}
assert(hit(enemy1,'target',4)); advance(start+2.1); assert(#damage==7)
h:Clear()
local reads=0
C_Spell.GetSpellDescription=function()
    reads=reads+1
    if reads==1 then return nil end
    return 'Inflige des dégâts d’ombre toutes les 3 secondes.'
end
assert(not h:Bind(enemy2,55556,'fr')); assert(not h:Bind(enemy2,55556,'fr') and reads==1)
advance(now+2.1); start=now
assert(not h:Bind(enemy2,55556,'fr'))
aura={spellId=55556,sourceUnit='player',duration=12,expirationTime=start+12,timeMod=1}
advance(start+3); assert(hit(enemy2,'nameplate2',32)); advance(start+3.1)
assert(reads==2 and #damage==8,'retry unloaded descriptions, then cache explicit French timing')
h:Clear(); start=now
H.periodicSpells[55557]={school=36,period=2,duration=10}
h:Bind(enemy1,55557,'composite')
advance(start+2); assert(not hit(enemy1,'target',8) and hit(enemy1,'target',4))
advance(start+2.1); advance(start+4); assert(hit(enemy1,'target',32))
advance(start+4.1); assert(#damage==10)
""")
print("PASS: periodic binding, recorded Plague ticks, hybrid spells, aliasing, owned auras, channels and unknown spell metadata")
