"""Read-only HID input learning; no simulated keypresses."""
import threading
class InputState:
 def __init__(self):
  self.lock=threading.Lock();self.reports={};self.edges={};self.last={}
 def feed(self,data,interface=0):
  data=bytes(data)
  if not data:return
  with self.lock:
   rid=interface*256+data[0]
   old=self.reports.get(rid);self.reports[rid]=data
   if old and len(old)==len(data):
    for i in range(1,len(data)):
     for bit in range(8):
      mask=1<<bit
      if (old[i]^data[i])&mask:
       k=(rid,i,bit);self.edges[k]=self.edges.get(k,0)+1;self.last[k]=bool(data[i]&mask)
 def snapshot(self):
  with self.lock:return dict(self.reports),dict(self.edges),dict(self.last)
class PhysicalRules:
 def __init__(self):self.memory={}
 def reset(self):self.memory.clear()
 def apply(self,state,mapping,snapshot,now):
  reports,edges,_=snapshot
  for lamp,c in mapping.items():
   if lamp not in state or lamp.startswith('GEAR_') or not isinstance(c,dict):continue
   try:
    rid,i,b=map(int,c['key']);mode=c['mode'];data=reports.get(rid,b'');assert 0<i<len(data) and 0<=b<8
   except (KeyError,ValueError,TypeError,AssertionError):state[lamp]=False;continue
   active=bool(data[i]&(1<<b))==bool(c.get('active',True));count=edges.get((rid,i,b),0)
   prev,latched,until,lastcount=self.memory.get(lamp,(active,False,0,count))
   delta=max(0,count-lastcount)
   presses=(delta+int(active)-int(prev))//2
   if presses:
    if presses%2:latched=not latched
    until=now+1
   self.memory[lamp]=(active,latched,until,count)
   output={'Momentané':active,'Position':active,'Impulsion':now<until,'Bascule':latched,'Clignotant':latched and int(now*4)%2==0}.get(mode,False)
   state[lamp]=not output if c.get('invert') is True else output
  return state
