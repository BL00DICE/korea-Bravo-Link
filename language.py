from bravo_advanced import RULES
from profile_io import MODES
EN_RULES=('Disabled','Telemetry active','Airbrakes extended','Flaps extended','Engine running','Gear and flaps extended','Low altitude in flight','Rapid descent','High RPM','Steep bank')
EN_MODES=('Momentary','Position','Pulse','Toggle','Blink')
def label(x,lang,keys,labels):return labels[keys.index(x)] if lang=='en' and x in keys else x
def key(x,lang,keys,labels):return keys[labels.index(x)] if lang=='en' and x in labels else x
def rule_label(x,lang):return label(x,lang,RULES,EN_RULES)
def rule_key(x,lang):return key(x,lang,RULES,EN_RULES)
def mode_label(x,lang):return label(x,lang,MODES,EN_MODES)
def mode_key(x,lang):return key(x,lang,MODES,EN_MODES)
