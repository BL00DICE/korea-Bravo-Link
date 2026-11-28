from bravo_advanced import *
from telemetry import Data
import json,base64,time
w={'LEFT':1,'NOSE':.5,'RIGHT':0}
s=commands({0:(500,),11:(.5,),12:(.5,)},w,True)
assert len(s)==28 and s['GEAR_LEFT_GREEN'] and s['GEAR_NOSE_RED'] and not s['GEAR_RIGHT_RED']
assert all(s[k] for k in ('NAV','REV','VACUUM','HDG')) and not s['APR']
assert not any(commands({},w,False).values())
assert not any(commands({}, {},True,mapping={}).values())
assert commands({6:(100,),10:(100,),14:(-20,)},{k:0 for k in w},True,mapping={'ALT':'Altitude basse en vol','VS':'Descente rapide'})['ALT']
assert not commands({6:(100,),10:(100,)},{k:0 for k in w},True,mapping={'ALT':'Altitude basse en vol'},blink=True,now=.25)['ALT']
d=Data();seen=set()
with open('replay.jsonl') as f:
 for line in f:
  d.feed(base64.b64decode(json.loads(line)['data']));s=commands(d.v,d.wheels(),bool(d.tele),d.rpm);seen.update(k for k,v in s.items() if v)
assert d.errors==0
print('Replay:',d.count,'paquets,',d.errors,'erreurs; LED actives:',sorted(seen))
