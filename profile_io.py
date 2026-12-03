from bravo_advanced import EXTRA,RULES
MODES=('Momentané','Position','Impulsion','Bascule','Clignotant')
def validate(data):
 if not isinstance(data,dict):raise ValueError('Invalid profile')
 m=data.get('bravo_mapping',{});p=data.get('bravo_physical',{})
 if not isinstance(m,dict) or not isinstance(p,dict):raise ValueError('Invalid mappings')
 for k,v in m.items():
  if k not in EXTRA or v not in RULES:raise ValueError('Invalid telemetry rule')
 for k,v in p.items():
  if k not in EXTRA or not isinstance(v,dict) or v.get('mode') not in MODES:raise ValueError('Invalid physical rule')
  a=v.get('key');
  if not isinstance(a,list) or len(a)!=3 or any(type(x)!=int for x in a) or not (0<=a[0]<=65535 and 1<=a[1]<=4096 and 0<=a[2]<8):raise ValueError('Invalid HID key')
  if type(v.get('invert',False))!=bool:raise ValueError('Invalid inversion state')
  if type(v.get('active'))!=bool:raise ValueError('Invalid active state')
 return {'bravo_mapping':m,'bravo_physical':p,'bravo_blink':bool(data.get('bravo_blink',False))}
