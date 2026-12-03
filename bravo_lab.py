import tkinter as tk
from tkinter import ttk,messagebox
from settings import save
from bravo_advanced import EXTRA
from bravo_inputs import PhysicalRules
from language import mode_label,mode_key,MODES

def open_lab(root,path,prefs):
 lang=prefs.get("language","fr")
 def tr(fr,en):return en if lang=="en" else fr
 from bravo_leds import BravoLeds,LED_MAP
 win=tk.Toplevel(root);win.title('Korea Bravo Link — LED / HID');win.geometry('800x650');win.configure(bg='#18212b')
 driver=BravoLeds()
 try:driver.connect();driver.all_off()
 except Exception as e:
  try:driver.close()
  except Exception:pass
  messagebox.showerror('Bravo',str(e),parent=win);win.destroy();return
 state={k:False for k in LED_MAP};buttons={};physical=dict(prefs.get('bravo_physical',{}));pending=None;job=None;closed=False
 status=tk.StringVar(value='Connecté / Connected');lamp=tk.StringVar(value=EXTRA[0]);mode=tk.StringVar(value=mode_label('Bascule',lang))
 def send():
  try:
   driver.set_many(**state);driver.apply()
   for k,b in buttons.items():b.configure(bg='#27754b' if state[k] else '#34404a')
  except Exception as e:status.set(str(e))
 def toggle(k):state[k]=not state[k];send()
 grid=tk.Frame(win,bg='#18212b');grid.pack(pady=8)
 for i,k in enumerate(LED_MAP):
  if k=='DOOR' and not prefs.get('show_door',False):continue
  b=tk.Button(grid,text=k,width=23,bg='#34404a',activebackground='#496078',fg='white',command=lambda k=k:toggle(k));b.grid(row=i//3,column=i%3,padx=2,pady=2);buttons[k]=b
 def all_set(v):
  nonlocal job
  if job is not None:win.after_cancel(job);job=None
  state.update({k:v and k in buttons for k in state});send()
 def sequence(i=0):
  nonlocal job
  state.update({k:j==i and k in buttons for j,k in enumerate(state)});send()
  job=win.after(600,lambda:sequence(i+1)) if i<len(state) else None
 def gear(color):
  all_set(False);state.update({k:k.startswith("GEAR_") and k.endswith(color) for k in state});send()
 bar=ttk.Frame(win);bar.pack()
 for label,fn in [(tr('Tout allumer','All on'),lambda:all_set(True)),(tr('Tout éteindre','All off'),lambda:all_set(False)),(tr('Séquence','Sequence'),lambda:(all_set(False),sequence())),(tr('Train vert','Green gear'),lambda:gear('GREEN')),(tr('Train rouge','Red gear'),lambda:gear('RED'))]:ttk.Button(bar,text=label,command=fn).pack(side='left',padx=4)
 ttk.Label(win,text=tr('Affectation physique (hors train) — action locale, pas état confirmé du jeu','Physical assignment (except gear) — local action, not confirmed game state')).pack(pady=8)
 row=ttk.Frame(win);row.pack();ttk.Combobox(row,textvariable=lamp,values=tuple(k for k in EXTRA if k!='DOOR' or prefs.get('show_door',False)),state='readonly',width=24).pack(side='left');mode_box=ttk.Combobox(row,textvariable=mode,values=tuple(mode_label(x,lang) for x in MODES),state='readonly',width=15);mode_box.pack(side='left')
 def learn():
  nonlocal pending
  preview_on.set(False);preview.reset()
  pending=(driver.inputs.snapshot()[1],lamp.get(),mode_key(mode.get(),lang));status.set(tr('Actionner un seul bouton, sans déplacer les axes. Attendre la détection.','Operate one button without moving axes. Wait for detection.'))
 def clear():physical.pop(lamp.get(),None);status.set(tr('Affectation physique retirée : retour télémétrie.','Physical assignment removed: telemetry restored.'));refresh()
 invert=tk.BooleanVar(value=False)
 def set_invert():
  rule=physical.get(lamp.get())
  if rule:
   physical[lamp.get()]={**rule,'invert':invert.get()};refresh()
  else:invert.set(False)
 def change_mode(event=None):
  nonlocal pending
  pending=None
  rule=physical.get(lamp.get())
  if rule:
   physical[lamp.get()]={**rule,'mode':mode_key(mode.get(),lang)};preview.reset();refresh()
 def refresh():
  rule=physical.get(lamp.get())
  summary.set(f"{lamp.get()} : {mode_label(rule['mode'],lang)} — {tr('commande apprise','control learned')}" if rule else tr('Télémétrie / désactivé','Telemetry / disabled'))
  invert.set(bool(rule and rule.get('invert',False)));invert_box.configure(state='normal' if rule else 'disabled')
  if rule:mode.set(mode_label(rule['mode'],lang))
 invert_box=ttk.Checkbutton(win,text=tr('Inverser ON / OFF','Invert ON / OFF'),variable=invert,command=set_invert);invert_box.pack(pady=4)
 mode_box.bind('<<ComboboxSelected>>',change_mode)
 summary=tk.StringVar();refresh();lamp.trace_add('write',lambda *_:refresh());ttk.Label(win,textvariable=summary).pack()
 ttk.Button(row,text=tr('Apprendre','Learn'),command=learn).pack(side='left');ttk.Button(row,text=tr('Retour télémétrie','Return to telemetry'),command=clear).pack(side='left')
 live=ttk.Label(win,text='');live.pack()
 preview=PhysicalRules()
 def poll():
  nonlocal pending
  if closed:return
  if pending:
   preview_on.set(False)
   base,k,m=pending;_,edges,last=driver.inputs.snapshot();changed=[x for x in edges if edges[x]>base.get(x,0)]
   if len(changed)==1 and edges[changed[0]]-base.get(changed[0],0)==1:
    x=changed[0];physical[k]={'key':list(x),'active':last[x],'mode':m,'invert':physical.get(k,{}).get('invert',False)};pending=None;preview.reset();status.set(tr('Commande apprise : ','Control learned: ')+k);refresh()
   elif len(changed)>1:pending=None;status.set(tr('Plusieurs bits ont changé. Réessayer sans bouger les axes.','Multiple bits changed. Retry without moving axes.'))
  reports,edges,last=driver.inputs.snapshot()
  live.configure(text=f"{tr('Rapports HID','HID reports')} : {len(reports)} | Transitions : {sum(edges.values())} | DOOR usage 28 : {tr('présent','present') if 28 in driver._keys_by_usage else tr('absent','absent')}")
  if reports and physical and pending is None and preview_on.get():
   import time
   before=dict(state);preview.apply(state,physical,(reports,edges,last),time.monotonic())
   if state!=before:send()
  win.after(30,poll)
 def store():
  prefs['bravo_physical']=physical
  try:save(path,prefs);status.set('Profil enregistré / Profile saved.')
  except OSError as e:status.set(str(e))
 def close():
  nonlocal closed
  closed=True
  try:driver.close()
  except Exception as e:messagebox.showwarning('Bravo',str(e),parent=win)
  win.destroy()
 preview_on=tk.BooleanVar(value=False);ttk.Checkbutton(win,text=tr('Tester les affectations physiques en direct','Test physical assignments live'),variable=preview_on,command=preview.reset).pack()
 ttk.Button(win,text=tr('Enregistrer le profil','Save profile'),command=store).pack(pady=8);ttk.Label(win,textvariable=status,wraplength=750).pack();win.protocol('WM_DELETE_WINDOW',close);win.transient(root);win.grab_set();poll();return win
