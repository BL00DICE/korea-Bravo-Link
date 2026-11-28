"""Independent, hardware-free LED rules for IL-2 Korea. Values are SI."""
import math
GEAR=tuple(f'GEAR_{k}_{c}' for k in ('LEFT','NOSE','RIGHT') for c in ('GREEN','RED'))
EXTRA=('HDG','NAV','APR','REV','ALT','VS','IAS','AUTOPILOT','MASTER_WARNING','ENGINE_FIRE','LOW_OIL_PRESSURE','LOW_FUEL_PRESSURE','ANTI_ICE','STARTER_ENGAGED','APU','MASTER_CAUTION','VACUUM','LOW_HYD_PRESSURE','AUX_FUEL_PUMP','PARKING_BRAKE','LOW_VOLTS','DOOR')
DEFAULTS={'NAV':'Flux actif','REV':'Aérofreins sortis','VACUUM':'Volets sortis','HDG':'Moteur en rotation','APR':'Train et volets sortis'}
RULES=('Désactivé','Flux actif','Aérofreins sortis','Volets sortis','Moteur en rotation','Train et volets sortis','Altitude basse en vol','Descente rapide','Régime élevé','Inclinaison forte')
def commands(values,wheels,fresh,rpm_max=0,roll=None,mapping=None,now=0,blink=False):
    state={f'GEAR_{k}_{c}':(fresh and k in wheels and (wheels[k]>=.99 if c=='GREEN' else .01<wheels[k]<.99)) for k in ('LEFT','NOSE','RIGHT') for c in ('GREEN','RED')}
    def v(i):
        a=values.get(i,());return a[0] if a and math.isfinite(a[0]) else None
    def above(i,n):return v(i) is not None and v(i)>n
    airborne=above(6,40) and bool(wheels) and all(x<.01 for x in wheels.values())
    rules={'Flux actif':True,'Aérofreins sortis':above(12,.05),'Volets sortis':above(11,.05),'Moteur en rotation':above(0,100),'Train et volets sortis':len(wheels)==3 and all(x>=.99 for x in wheels.values()) and above(11,.05),'Altitude basse en vol':airborne and v(10) is not None and 0<=v(10)<150,'Descente rapide':airborne and v(14) is not None and v(14)<-15,'Régime élevé':rpm_max>0 and above(0,.95*rpm_max),'Inclinaison forte':roll is not None and abs(roll)>60}
    mapping=DEFAULTS if mapping is None else mapping
    for name in EXTRA:
        rule=mapping.get(name,'Désactivé');state[name]=bool(fresh and rules.get(rule,False) and (not blink or rule not in RULES[6:] or int(now*4)%2==0))
    return state
