import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import socket,time,pathlib,os,logging,json,sys
ASSETS=pathlib.Path(getattr(sys,"_MEIPASS",pathlib.Path(__file__).resolve().parent))
from telemetry import Data
from settings import read,save
from bravo_advanced import commands,DEFAULTS,EXTRA,RULES
from bravo_inputs import PhysicalRules
from bravo_lab import open_lab
from language import rule_label,rule_key
HOME=pathlib.Path(os.environ.get('LOCALAPPDATA',str(pathlib.Path.home())))/'KoreaBravoLink'; HOME.mkdir(parents=True,exist_ok=True)
PREF=HOME/'preferences.json'
logging.basicConfig(filename=HOME/'bravo_link.log',level=logging.INFO,format='%(asctime)s %(message)s',encoding='utf-8')
class App:
 def __init__(self):
  self.root=tk.Tk();self.root.title('Korea Bravo Link — Community 1.4.1 RC');self.root.geometry('720x710');self.p=read(PREF);self.d=Data();self.physical=PhysicalRules();self.driver=None;self.sock=None;self.retry=0;self.last=None;self.heartbeat=0;self.running=False;self.closed=False
  try:
   self.root.iconbitmap(str(ASSETS/"bravo.ico"))
   self.root.iconphoto(True,tk.PhotoImage(file=str(ASSETS/"bravo_icon.png")))
  except Exception:logging.exception("Window icon")
  self.lang=self.p.get('language','fr'); self.show_door=self.p.get('show_door',False); self.root.configure(bg='#18212b'); style=ttk.Style(self.root); style.theme_use('clam'); style.configure('.',background='#18212b',foreground='#e5edf5',fieldbackground='#34404a'); style.configure('TCombobox',foreground='#ffffff',fieldbackground='#34404a',background='#496078',arrowcolor='#ffffff'); style.map('TCombobox',fieldbackground=[('readonly','#34404a')],foreground=[('readonly','#ffffff')],selectbackground=[('readonly','#496078')],selectforeground=[('readonly','#ffffff')]); style.configure('TButton',background='#34404a'); style.map('TButton',background=[('active','#496078')]); self.root.option_add('*TCombobox*Listbox.background','#34404a'); self.root.option_add('*TCombobox*Listbox.foreground','#ffffff'); self.status=tk.StringVar(value='Initialisation');self.port=tk.StringVar(value=str(self.p.get('port',29373)))
  ttk.Label(self.root,text='KOREA BRAVO LINK',font=('Segoe UI',20,'bold')).pack(pady=12)
  row=ttk.Frame(self.root);row.pack();ttk.Label(row,text=self.tr('Port UDP local','Local UDP port')).pack(side='left');ttk.Entry(row,textvariable=self.port,width=8).pack(side='left',padx=6);ttk.Button(row,text=self.tr('Démarrer','Start'),command=self.start).pack(side='left');ttk.Button(row,text=self.tr('Arrêter','Stop'),command=self.stop).pack(side='left')
  ttk.Label(self.root,textvariable=self.status,wraplength=610).pack(pady=10)
  self.profile_status=tk.StringVar();self.refresh_profile();ttk.Label(self.root,textvariable=self.profile_status).pack(pady=4)
  grid=ttk.Frame(self.root);grid.pack();self.labels={}
  for i,k in enumerate((*EXTRA[:8],*('GEAR_'+w+'_'+c for w in ('LEFT','NOSE','RIGHT') for c in ('GREEN','RED')),*EXTRA[8:])):
   if k=='DOOR' and not self.show_door:continue
   l=tk.Label(grid,text=k,width=23,bg='#343d48',fg='white');l.grid(row=i//3,column=i%3,padx=2,pady=2);self.labels[k]=l
  ttk.Button(self.root,text=self.tr('Affectations télémétrie','Telemetry assignments'),command=self.config).pack(pady=4);ttk.Button(self.root,text=self.tr('Test LED / apprentissage (arrête la liaison)','LED test / learning (stops link)'),command=self.lab).pack(pady=4);ttk.Button(self.root,text=self.tr('Exporter le journal','Export log'),command=self.export).pack(pady=4)
  tools=ttk.Frame(self.root);tools.pack(pady=6)
  for label,fn in [('Importer / Import',self.import_profile),('Exporter / Export',self.export_profile),('FR / EN',self.language),('DOOR',self.door),('Tray',self.tray)]:ttk.Button(tools,text=label,command=fn).pack(side='left',padx=2)
  ttk.Label(self.root,text=self.tr('Commandes physiques ≠ état réel du jeu','Physical controls ≠ actual game state')).pack(pady=5)
  self.root.protocol('WM_DELETE_WINDOW',self.close);self.start();self.loop()
 def tr(self,fr,en):return en if self.lang=='en' else fr
 def refresh_profile(self):
  n=len(self.p.get('bravo_physical',{}));self.profile_status.set(self.tr(f'Profil chargé : {n} commandes personnalisées',f'Profile loaded: {n} custom controls'))
 def language(self):
  self.p['language']='fr' if self.lang=='en' else 'en';save(PREF,self.p);messagebox.showinfo('Korea Bravo Link','Relancer / Restart to apply')
 def door(self):
  self.p['show_door']=not self.show_door;save(PREF,self.p);messagebox.showinfo('DOOR','Relancer / Restart to apply')
 def export_profile(self):
  path=filedialog.asksaveasfilename(defaultextension='.json',initialfile='bravo_profile.json')
  if path:
   try:save(pathlib.Path(path),{'bravo_mapping':self.p.get('bravo_mapping',DEFAULTS),'bravo_physical':self.p.get('bravo_physical',{}),'bravo_blink':self.p.get('bravo_blink',False)})
   except Exception as e:messagebox.showerror('Export',str(e))
 def import_profile(self):
  path=filedialog.askopenfilename(filetypes=[('JSON','*.json')])
  if not path:return
  try:
   from profile_io import validate
   data=validate(json.loads(pathlib.Path(path).read_text(encoding='utf-8')))
   if not messagebox.askyesno('Import','Remplacer les affectations ? / Replace assignments?'):return
   if PREF.exists():
    import shutil
    shutil.copy2(PREF,HOME/'preferences.before_import.json')
   self.p.update(data);save(PREF,self.p);self.physical.reset();self.refresh_profile()
  except Exception as e:messagebox.showerror('Import',str(e))
 def tray(self):
  try:
   import pystray, threading
   from PIL import Image,ImageDraw
   if getattr(self,'tray_icon',None):return
   import queue
   self.tray_queue=queue.Queue()
   im=Image.open(ASSETS/'bravo_icon.png').convert('RGBA').resize((64,64))
   self.tray_icon=pystray.Icon('KoreaBravoLink',im,'Korea Bravo Link',menu=pystray.Menu(pystray.MenuItem('Ouvrir / Open',lambda *_:self.tray_queue.put('open'),default=True),pystray.MenuItem('Quitter / Exit',lambda *_:self.tray_queue.put('exit'))))
   self.tray_icon.run_detached();self.root.withdraw();self.tray_poll()
  except Exception as e:messagebox.showerror('Tray',str(e))
 def tray_poll(self):
  if self.closed:return
  try:
   action=self.tray_queue.get_nowait()
   if action=='exit':self.close();return
   if action=='open':self.tray_icon.stop();self.tray_icon=None;self.root.deiconify();return
  except Exception:pass
  self.root.after(100,self.tray_poll)
 def start(self):
  if self.running:return
  s=None
  try:
   port=int(self.port.get());assert 1<=port<=65535
   s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.bind(('127.0.0.1',port));s.setblocking(False)
   self.p['port']=port;save(PREF,self.p);self.sock=s;self.d=Data();self.running=True;self.retry=0;logging.info('UDP ouvert %s',port)
  except Exception as e:
   if s:s.close()
   self.status.set(self.tr('Impossible de démarrer : ','Unable to start: ')+str(e));logging.exception('Démarrage')
 def disconnect(self):
  if self.driver:
   try:self.driver.close()
   except Exception:logging.exception('Fermeture HID')
  self.driver=None;self.last=None;self.physical.reset()
 def stop(self):
  self.running=False;self.disconnect()
  if self.sock:self.sock.close();self.sock=None
  for l in self.labels.values():l.config(bg='#343d48')
  self.status.set(self.tr('Arrêté — LED éteintes si Bravo accessible','Stopped — LEDs off if Bravo accessible'));logging.info('Arrêt')
 def loop(self):
  if self.closed:return
  if self.running:
   try:
    for _ in range(500):
     try:self.d.feed(self.sock.recv(65535))
     except BlockingIOError:break
    now=time.monotonic();fresh=bool(self.d.tele and now-self.d.tele<2)
    if not self.driver and now>=self.retry:
     self.retry=now+3
     try:
      from bravo_leds import BravoLeds
      candidate=BravoLeds();self.driver=candidate;candidate.connect();candidate.all_off();logging.info('Bravo connecté')
     except Exception as e:logging.info('Bravo indisponible : %s',e);self.disconnect()
    state=commands(self.d.v,self.d.wheels() if fresh else {},fresh,self.d.rpm,self.d.att[2] if now-self.d.motion<2 else None,self.p.get('bravo_mapping',DEFAULTS),now,self.p.get('bravo_blink',False))
    if self.driver:
     if fresh:self.physical.apply(state,self.p.get('bravo_physical',{}),self.driver.inputs.snapshot(),now)
     else:self.physical.reset()
     if state!=self.last or now-self.heartbeat>=2:
      self.driver.set_many(**state);self.driver.apply();self.last=dict(state);self.heartbeat=now
    for k,l in self.labels.items():l.config(bg='#24734c' if self.driver and state[k] else '#343d48')
    self.status.set(self.tr(f"Bravo : {'connecté' if self.driver else 'en recherche'} | Korea : {'actif' if fresh else 'en attente'}\n{self.d.name} | Paquets : {self.d.count} | Erreurs : {self.d.errors}",f"Bravo: {'connected' if self.driver else 'searching'} | Korea: {'active' if fresh else 'waiting'}\n{self.d.name if self.d.name!='En attente' else 'Waiting'} | Packets: {self.d.count} | Errors: {self.d.errors}"))
   except Exception:logging.exception('Boucle');self.disconnect();self.retry=time.monotonic()+3
  self.root.after(30,self.loop)
 def lab(self):
  self.stop()
  try:
   w=open_lab(self.root,PREF,self.p);
   if w:self.root.wait_window(w)
   self.refresh_profile()
  except Exception as e:messagebox.showerror('Bravo',str(e))
 def config(self):
  w=tk.Toplevel(self.root);w.title(self.tr('Affectations','Assignments'));choices={}
  ttk.Label(w,text=self.tr('Réaffectations : ne signalent pas les pannes réelles','Reassigned LEDs do not indicate actual failures')).grid(row=0,columnspan=2)
  for i,k in enumerate((k for k in EXTRA if k!='DOOR' or self.show_door),1):
   ttk.Label(w,text=k).grid(row=i,column=0,sticky='w');c=ttk.Combobox(w,values=tuple(rule_label(x,self.lang) for x in RULES),state='readonly',width=32);c.grid(row=i,column=1);c.set(rule_label(self.p.get('bravo_mapping',DEFAULTS).get(k,'Désactivé'),self.lang));choices[k]=c
  def store():
   self.p['bravo_mapping']={k:rule_key(c.get(),self.lang) for k,c in choices.items()};save(PREF,self.p);w.destroy()
  ttk.Button(w,text=self.tr('Enregistrer','Save'),command=store).grid(row=len(EXTRA)+1,columnspan=2)
 def export(self):
  p=filedialog.asksaveasfilename(defaultextension='.log',initialfile='bravo_link.log')
  if p:pathlib.Path(p).write_bytes((HOME/'bravo_link.log').read_bytes())
 def close(self):
  self.closed=True;self.stop();
  if getattr(self,'tray_icon',None):self.tray_icon.stop()
  self.root.destroy()
def main():
 from single_instance import acquire, release
 handle=acquire()
 if handle is None:
  root=tk.Tk();root.withdraw()
  messagebox.showinfo('Korea Bravo Link','Korea Bravo Link est déjà ouvert (voir la zone de notification).\nKorea Bravo Link is already running (check the system tray).',parent=root)
  root.destroy();return
 try:App().root.mainloop()
 finally:release(handle)
if __name__=='__main__':main()
