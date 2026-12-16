from vodka import *
from steam_session import SteamSession
from ctypes import wintypes as W
from PyQt6.QtCore import QUrl,QLocale,QDateTime
from PyQt6.QtMultimedia import QAudioOutput,QMediaPlayer,QMediaDevices
from PyQt6.QtGui import QGuiApplication
import psutil,winreg,socket
u=ctypes.windll.user32
u.GetForegroundWindow.restype=W.HWND
u.SetForegroundWindow.argtypes=[W.HWND]
u.GetWindowThreadProcessId.argtypes=[W.HWND,ctypes.POINTER(W.DWORD)]
u.IsWindowVisible.argtypes=[W.HWND];u.IsHungAppWindow.argtypes=[W.HWND]
u.GetClientRect.argtypes=[W.HWND,ctypes.POINTER(W.RECT)]
u.PostMessageW.argtypes=[W.HWND,W.UINT,W.WPARAM,W.LPARAM]
u.ShowWindow.argtypes=[W.HWND,ctypes.c_int]
def window(pid):
 matches=[]
 @ctypes.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)
 def find(h,_):
  p=W.DWORD();u.GetWindowThreadProcessId(h,ctypes.byref(p))
  if p.value==pid and u.IsWindowVisible(h) and not u.IsHungAppWindow(h):
   r=W.RECT();u.GetClientRect(h,ctypes.byref(r))
   if r.right>=320 and r.bottom>=180:matches.append((r.right*r.bottom,h))
  return True
 u.EnumWindows(find,0)
 return max(matches,default=(0,0))[1]
def foreground(h):
 if h:
  if u.IsIconic(h):u.ShowWindow(h,9)
  u.SetForegroundWindow(h)
def uri(p):return QUrl.fromLocalFile(str(p)).toString() if p and P(p).is_file() else ''
def steam():
 try:base=P(winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam'),'SteamPath')[0])
 except OSError:return []
 out=[];vdf=base/'steamapps/libraryfolders.vdf'
 for folder in dict.fromkeys([base]+[P(a) for a in re.findall(r'"path"\s*"([^"]+)"',raw(vdf).decode(errors='ignore'))]):
  for f in (folder/'steamapps').glob('appmanifest_*.acf'):
   d=dict(re.findall(r'"(\w+)"\s*"([^"]+)"',raw(f).decode(errors='ignore')));i=d.get('appid','')
   if i.isdigit() and (f.parent/'common'/d.get('installdir','?')).is_dir() and i not in ('228980',):
    art=base/'appcache/librarycache'
    def artfile(*patterns):
     for pat in patterns:
      for f in (art/i).rglob(pat):
       if f.is_file():return uri(f)
     return ''
    out.append(dict(id='steam' +i,install=str(f.parent/'common'/d['installdir']),name=d.get('name',i),cover=uri(art/(i+'_library_600x900.jpg')) or artfile('library_600x900*.jpg','library_capsule*.jpg','library_header*.jpg'),wall=uri(art/(i+'_library_hero.jpg')) or artfile('library_hero.jpg','library_hero_*.jpg'),exe='steam://rungameid/'+i))
 return out
def library(custom):
 c=read(cfg)['paths'];p=P(c['gameDir'])
 def catalog(name):
  return uri(D/'Catalog'/name)
 games=[dict(logo=uri(A/'Assets/Games/gta-logo.png') or catalog('LOGO.png'),id='gta',name='Grand Theft Auto VI',cover=uri(A/'Assets/Games/gta.png') or catalog('MASTER.png') or uri(p/'xbs_logo_480.png'),wall=uri(A/'Assets/Games/gta.jpg') or catalog('GAMEHUB_COVER_ART.png') or uri(p/'xbs_splash.png'),exe=str(p/'game_scarlett_master.exe'))]
 return games+[dict(id=f,name=P(f).stem,exe=f,cover=uri(P(f).with_suffix('.png')),wall=uri(P(f).with_suffix('.jpg'))) for f in custom]+steam()
class Process:
 child=None;hwnd=0;ready=False
 def start(self,g,prep=False):
  if self.child:raise ValueError('任务正在运行')
  self.game=g;self.prep=prep;self.ready=False;self.hwnd=0;self.timeout=False
  if g['id'].startswith('steam'):
   self.log=D/('steam-'+g['id'][5:]+'.log');self.child=SteamSession(g)
   self.started=self.child.started;self.visible_at=0;self.uncovered=False
   return
  if g['id']=='gta':
   if running('vodka.exe'):raise ValueError('任务正在运行')
   args,env=command(prep);check_cli(args);cwd=R
   for path in [R/'SDL3.dll',P(read(cfg)['paths']['shaderReplace'])]:
    if not path.exists():raise FileNotFoundError(str(path))
  else:args=[g['exe']];env=None;cwd=P(g['exe']).parent
  self.log=D/('session-'+time.strftime('%Y%m%d-%H%M%S')+'.log')
  with self.log.open('wb') as fd:
   self.child=sp.Popen(args,cwd=cwd,env=env,stdin=sp.DEVNULL,stdout=fd,stderr=sp.STDOUT,creationflags=0x08000000)
  self.started=time.monotonic();self.seen=0;self.presented=False;self.scene=False
 def poll(self):
  if not self.child:return ''
  if isinstance(self.child,SteamSession):
   session=self.child;code=session.poll();now=time.monotonic();self.hwnd=session.hwnd
   if code is not None:
    self.child=None;self.code=code;self.duration=int(now-(self.visible_at or now));self.ready=False
    return 'cancel' if code else 'exit'
   if not self.ready and session.was_ready and session.valid():
    self.ready=True;self.visible_at=now;return 'ready'
   if not self.ready and not self.uncovered and now-self.started>12 and session.client_foreground():
    self.uncovered=True;return 'client'
   return ''
  code=self.child.poll();now=time.monotonic()
  if code is not None:
   self.child=None;self.code=code;self.duration=int(now-self.started);self.hwnd=0
   return 'exit'
  if self.prep:return ''
  h=window(self.child.pid)
  if h:
   if h!=self.hwnd:self.seen=now
   elif not self.ready:
    # Wait for actual present statistics on VODKA. A new logging format
    # must not strand the user behind the startup view.
    if self.game['id']=='gta' and not self.scene:
     try:
      with self.log.open('rb') as f:
       f.seek(max(0,self.log.stat().st_size-131072))
       data=f.read()
      self.scene=b'pool small shadow buffers' in data
      self.presented=self.presented or any(x in data for x in (b'times between presents over',b'presents a second',b'fps, '))
     except OSError:pass
    if self.game['id']!='gta' or (self.presented and (self.scene or now-self.seen>12)) or now-self.seen>20:
     self.ready=True;return 'ready'
   self.hwnd=h
  elif not self.ready:self.hwnd=0
  if not self.ready and not self.timeout and now-self.started>90:
   self.timeout=True;return 'timeout'
  return ''
 def close(self):
  if isinstance(self.child,SteamSession):
   return self.child.valid() and u.PostMessageW(self.child.hwnd,16,0,0)
  if self.child and self.child.poll()==None and self.hwnd and window(self.child.pid)==self.hwnd:
   return u.PostMessageW(self.hwnd,16,0,0)
  return False
def xbox_prompts(name):
 return not any(n in name.lower() for n in ('dualsense','dualshock','playstation','ps4','ps5'))
class Pads:
 def __init__(s):
  s.pad=None;s.last='';s.info='';s.guide=0;s.sdl=None;s.waitNeutral=False
  try:
   lib=ctypes.CDLL(str(R/'SDL3.dll'));s.sdl=lib
   for fn,res,args in [('InitSubSystem',ctypes.c_bool,[ctypes.c_uint]),('GetGamepads',ctypes.POINTER(ctypes.c_uint),[ctypes.POINTER(ctypes.c_int)]),('OpenGamepad',ctypes.c_void_p,[ctypes.c_uint]),('GetGamepadName',ctypes.c_char_p,[ctypes.c_void_p]),('GetGamepadButton',ctypes.c_bool,[ctypes.c_void_p,ctypes.c_int]),('GetGamepadAxis',ctypes.c_short,[ctypes.c_void_p,ctypes.c_int]),('GamepadConnected',ctypes.c_bool,[ctypes.c_void_p]),('GetGamepadPowerInfo',ctypes.c_int,[ctypes.c_void_p,ctypes.POINTER(ctypes.c_int)]),('CloseGamepad',None,[ctypes.c_void_p]),('free',None,[ctypes.c_void_p]),('RumbleGamepad',ctypes.c_bool,[ctypes.c_void_p,ctypes.c_ushort,ctypes.c_ushort,ctypes.c_uint])]:
    f=getattr(lib,'SDL_'+fn);f.restype=res;f.argtypes=args
   lib.SDL_SetHint(b'SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS',b'1')
   if not lib.SDL_InitSubSystem(0x2000):s.sdl=None
  except Exception:s.sdl=None
  s.scan=0
 def poll(s,active):
  l=s.sdl;t=time.monotonic()
  if not l:return
  l.SDL_PumpEvents();l.SDL_FlushEvents(0,65535)
  if s.pad and not l.SDL_GamepadConnected(s.pad):l.SDL_CloseGamepad(s.pad);s.pad=None;s.info='';s.last='';s.guide=0
  if not s.pad and t>s.scan:
   s.scan=t+1;n=ctypes.c_int();a=l.SDL_GetGamepads(ctypes.byref(n))
   if a:
    if n.value:
     for j in range(n.value):
      h=l.SDL_OpenGamepad(a[j])
      if not h:continue
      if not s.pad:s.pad=h
      elif b'xbox' in (l.SDL_GetGamepadName(h) or b'').lower():l.SDL_CloseGamepad(s.pad);s.pad=h
      else:l.SDL_CloseGamepad(h)
      if b'xbox' in (l.SDL_GetGamepadName(s.pad) or b'').lower():break
     s.waitNeutral=True
    l.SDL_free(a)
  if not s.pad:return
  if t>s.scan or not s.info:
   pct=ctypes.c_int(-1);l.SDL_GetGamepadPowerInfo(s.pad,ctypes.byref(pct));s.info=(l.SDL_GetGamepadName(s.pad) or b'SDL3').decode(errors='replace')+('  %d%%'%pct.value if pct.value>=0 else '');s.scan=t+3
  b=lambda i:l.SDL_GetGamepadButton(s.pad,i)
  if not active:s.waitNeutral=True
  if b(5):
   if not s.guide:s.guide=t
   if s.guide>0 and t-s.guide>.63:s.guide=-1;return 'home'
   return
  if s.guide:
   v=s.guide;s.guide=0;return 'center' if v>0 else None
  if not active:return
  k=next((k for i,k in [(0,'ok'),(1,'back'),(2,'save'),(3,'search'),(4,'capture'),(6,'more'),(9,'prev'),(10,'next'),(11,'up'),(12,'down'),(13,'left'),(14,'right'),(15,'capture')] if b(i)),'')
  if not k:
   x,y=[l.SDL_GetGamepadAxis(s.pad,j) for j in (0,1)]
   edge=11500 if s.last in ('up','down','left','right') else 15500
   if max(abs(x),abs(y))>edge:k=('left' if x<0 else 'right') if abs(x)>abs(y) else ('up' if y<0 else 'down')
  if s.waitNeutral:
   if not k:s.waitNeutral=False;s.last=''
   return
  if xbox_prompts(s.info) and b(4):k='center'
  if k!=s.last or k in ('up','down','left','right') and t>s.next:
   s.next=t+(.36 if k!=s.last else .105);s.last=k;return k
class Audio:
 def __init__(s):
  s.bank=[]
  for i in range(6):
   p=QMediaPlayer();o=QAudioOutput();p.setAudioOutput(o);s.bank.append((p,o))
  s.index=0;s.target=0;s.bank[0][1].setVolume(0);s.bank[0][0].setLoops(-1)
 def play(s,key,vol):
  if not vol:return
  s.index=s.index%5+1;p,o=s.bank[s.index];o.setVolume(vol/100)
  p.setSource(QUrl.fromLocalFile(str(A/'Assets/Audio'/(key+'.wav'))));p.setPosition(0);p.play()
 def fade(s):
  p,o=s.bank[0];v=o.volume();d=s.target-v
  if s.target and not p.isPlaying():p.play()
  if abs(d)>.002:o.setVolume(v+max(-.085,min(.022,d)))
  elif not s.target and p.isPlaying():p.pause()
 def music(s,name):
  p=s.bank[0][0];f=A/'Assets/Audio'/(name+'.wav')
  if not f.exists():f=A/'Assets/Audio/ambient.wav'
  url=QUrl.fromLocalFile(str(f))
  if p.source()!=url:p.setSource(url)



