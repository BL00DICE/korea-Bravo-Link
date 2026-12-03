from bravo_inputs import InputState,PhysicalRules
from profile_io import validate
for mode in ('Momentané','Position','Impulsion','Bascule','Clignotant'):
 s=InputState();a=PhysicalRules();b=PhysicalRules();s.feed([0,0]);base={'key':[0,1,0],'active':True,'mode':mode};m={'AUTOPILOT':base};n={'AUTOPILOT':dict(base,invert=True)}
 for t,v in enumerate([0,1,0,1,0]):
  s.feed([0,v]);x={'AUTOPILOT':False,'GEAR_LEFT_GREEN':True};y=x.copy();a.apply(x,m,s.snapshot(),t);b.apply(y,n,s.snapshot(),t);assert x['AUTOPILOT'] != y['AUTOPILOT'];assert y['GEAR_LEFT_GREEN']
 assert validate({'bravo_physical':n})['bravo_physical']==n
 assert validate({'bravo_physical':m})['bravo_physical']==m
 y={'AUTOPILOT':True};b.apply(y,n,({}, {}, {}),0);assert not y['AUTOPILOT']
print('Inversion: 5 modes, legacy profiles, missing HID and gear OK')
