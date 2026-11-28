import struct, time, math, collections
class Data:
 def __init__(self):
  self.v={}; self.gear={}; self.name='En attente'; self.rpm=0; self.att=(0,0,0); self.last=0; self.motion=0; self.tele=0; self.count=0; self.errors=0; self.events=collections.deque(maxlen=12)
  self.shots=0; self.rockets=0; self.bombs=0; self.stock=None; self.since=time.time(); self.guns=set(); self.tick=None
 def feed(self,b):
  try:
   kind=struct.unpack_from('<I',b)[0]; now=time.monotonic()
   if kind==0x494c0100:
    y,p,r=struct.unpack_from('<3f',b,8); self.att=(-math.degrees(y)%360,math.degrees(p),math.degrees(r)); self.motion=now
   elif kind==0x54000101:
    tick=struct.unpack_from("<I",b,6)[0]
    if self.tick is not None and tick+100<self.tick:
     self.shots=self.rockets=self.bombs=0; self.stock=None; self.guns.clear(); self.since=time.time(); self.name="En attente"
    self.tick=tick
    pos=11; values={}
    for _ in range(b[10]):
     i,n=struct.unpack_from('<HB',b,pos); pos+=3; values[i]=struct.unpack_from('<'+str(n)+'f',b,pos); pos+=4*n
    events=b[pos]; pos+=1
    for _ in range(events):
     i,n=struct.unpack_from('<HB',b,pos); pos+=3; d=b[pos:pos+n]; pos+=n
     if i==0:
      name=d[1:1+d[0]].decode('ascii','replace').strip('\x00')
      if name!=self.name:
       self.shots=self.rockets=self.bombs=0; self.stock=None; self.guns.clear(); self.since=time.time()
       self.v.clear(); self.gear.clear(); self.rpm=0; self.events.append("Appareil : "+name)
      self.name=name
     elif i==2 and n>=2:self.guns.add(struct.unpack_from("<h",d)[0])
     elif i in (4,5,6,7,8,9):
      if i==9:self.shots+=1
      elif i==5:self.rockets+=1
      elif i==4:self.bombs+=1
      self.events.append({4:"Largage",5:"Roquette",6:"Impact",7:"Dommage",8:"Explosion",9:"Tir"}[i])
     elif i==1 and n>=20:self.rpm=max(self.rpm,struct.unpack_from('<f',d,16)[0])
     elif i==3 and n>=16:
      idx,_,x,y,z=struct.unpack_from('<hhfff',d); self.gear[idx]=(x,y,z)
    if values:self.v.update(values); self.tele=now
   else:return
   self.last=now; self.count+=1
  except (ValueError,IndexError,struct.error):self.errors+=1
 def val(self,i):return self.v.get(i,(0,))[0] if self.v.get(i) else 0
 def wheels(self):
  a=self.v.get(4,()); g=self.gear
  if len(g)!=3 or len(a)!=3 or any(i>=len(a) or i<0 for i in g):return {}
  # x longitudinal, z lateral: verify on physical aircraft before enabling hardware
  nose=max(g,key=lambda i:g[i][0]); sides=sorted((i for i in g if i!=nose),key=lambda i:g[i][2]); return dict(zip(('LEFT','NOSE','RIGHT'),(a[sides[0]],a[nose],a[sides[1]])))
