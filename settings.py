import json, math

def read(path):
 try:
  p=json.loads(path.read_text(encoding='utf-8'))
  return p if isinstance(p,dict) else {}
 except (OSError,ValueError):return {}

def save(path,p):
 tmp=path.with_suffix('.tmp')
 tmp.write_text(json.dumps(p,indent=2),encoding='utf-8');tmp.replace(path)

def profile(name):
 n=name.lower()
 if 'f-86' in n or 'f86' in n:return 'SABRE', 'kt', 700, '#d4e3e8'
 if 'mig-15' in n or 'mig15' in n:return 'MiG-15', 'km/h', 1200, '#b8d7b0'
 if 'p-51' in n or 'f-51' in n or 'p51' in n or 'f51' in n:return 'MUSTANG', 'mph', 500, '#e6d2a5'
 return 'GÉNÉRIQUE','km/h',1000,'#e0edf5'

def units(name,mode):
 p,u,limit,color=profile(name)
 if mode in ('kt','mph','km/h'):u=mode
 factor={'kt':3600/1852,'mph':3600/1609.344,'km/h':3.6}[u]
 base=profile(name); old={'kt':3600/1852,'mph':3600/1609.344,'km/h':3.6}[base[1]]
 limit=math.ceil(base[2]*factor/old/100)*100
 return p,u,factor,limit,color,(1 if u=='km/h' else 3.280839895)

def dim(color,night):
 if not night or not color.startswith('#') or len(color)!=7:return color
 return '#'+''.join(f'{int(int(color[i:i+2],16)*.48):02x}' for i in (1,3,5))
