"""Steam launches through its existing client. Only observe windows in the selected installation."""
import ctypes as C,os,psutil,time,winreg
from ctypes import wintypes as W
from pathlib import Path
u=C.windll.user32
for name,signature in {'GetClientRect':[W.HWND,C.POINTER(W.RECT)],'GetWindowThreadProcessId':[W.HWND,C.POINTER(W.DWORD)],'GetClassNameW':[W.HWND,W.LPWSTR,C.c_int],'GetWindowTextW':[W.HWND,W.LPWSTR,C.c_int],'IsIconic':[W.HWND],'IsHungAppWindow':[W.HWND],'IsWindowVisible':[W.HWND]}.items():
 getattr(u,name).argtypes=signature
u.GetForegroundWindow.restype=W.HWND
def owner(h):
 p=W.DWORD();u.GetWindowThreadProcessId(h,C.byref(p));return p.value
def reg_running(app):
 try:
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Software\\Valve\\Steam\\Apps\\'+app) as key:
   return bool(winreg.QueryValueEx(key,'Running')[0])
 except OSError:return False
def inspect_window(h):
 if not h or not u.IsWindowVisible(h) or u.IsHungAppWindow(h):return 0
 cls=C.create_unicode_buffer(256);u.GetClassNameW(h,cls,256)
 if cls.value.lower() in ('#32770','splashscreenclass','tooltips_class32','unrealsplashwindow'):return 0
 rect=W.RECT();u.GetClientRect(h,C.byref(rect))
 if rect.right<320 or rect.bottom<180:return 0
 return rect.right*rect.bottom
class SteamSession:
 def __init__(self,game):
  self.app=game['id'][5:];self.root=Path(game['install']).resolve()
  if not self.app.isdigit() or not self.root.is_dir():raise ValueError('Steam · 游戏目录不可用')
  self.pid=0;self.hwnd=0;self.since=0;self.started=time.monotonic()
  self.was_ready=False;self.lost=0;self.empty=0
  self.seen=False;self.last_scan=0;self.returncode=None;self.proc=None
  self.tool=self.app in ('431960','993090')
  self.known={}
  if not reg_running(self.app) or not self.find():os.startfile('steam://rungameid/'+self.app)
 def owned(self,pid):
  if not pid:return False
  try:
   if pid not in self.known:
    p=psutil.Process(pid);exe=Path(p.exe())
    if not exe.is_relative_to(self.root) or exe.name.lower() in ('crashreportclient.exe','unitycrashhandler64.exe','wallpaperservice32.exe','unins000.exe'):return False
    self.known[pid]=p
   return self.known[pid].is_running()
  except (psutil.Error,OSError):return False
 def find(self):
  found=[];fg=u.GetForegroundWindow()
  @C.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)
  def enum(h,_):
   if not u.IsWindowVisible(h):return True
   pid=owner(h)
   if not self.owned(pid):return True
   area=inspect_window(h)
   if area and (self.tool or area>=640*360):
    found.append((area,int(h==fg),h,pid))
   return True
  u.EnumWindows(enum,0)
  if not found:return None
  _,_,h,pid=max(found);return h,pid
 def poll(self):
  t=time.monotonic()
  if self.returncode is not None:return self.returncode
  if self.was_ready and self.hwnd and owner(self.hwnd)==self.pid and self.owned(self.pid) and u.IsWindowVisible(self.hwnd):
   self.lost=0;return None
  if t-self.last_scan<.28:return None
  self.last_scan=t;run=reg_running(self.app)
  self.known={k:v for k,v in self.known.items() if v.is_running()}
  match=self.find()
  if match:
   h,pid=match;self.seen=True;self.lost=0;self.empty=0
   if self.hwnd!=h or self.pid!=pid:
    self.hwnd=h;self.pid=pid;self.proc=self.known[pid];self.since=t
   if t-self.since>=(.55 if self.tool else 1.0):self.was_ready=True
   return None
  self.hwnd=0
  if run:self.seen=True;self.empty=0
  elif self.seen and not self.empty:self.empty=t
  if self.was_ready:
   if not self.lost:self.lost=t
   if t-self.lost>=(.45 if not self.known and not run else 1.25 if self.tool else 5):self.returncode=0
  elif (self.empty and t-self.empty>3) or t-self.started>100:self.returncode=-1
  return self.returncode
 def valid(self):
  return bool(self.hwnd and self.was_ready and owner(self.hwnd)==self.pid and self.owned(self.pid) and u.IsWindowVisible(self.hwnd))
 def client_foreground(self):
  try:return psutil.Process(owner(u.GetForegroundWindow())).name().lower() in ('steam.exe','steamwebhelper.exe','gameoverlayui.exe','steamservice.exe','launcher.exe','rockstarservice.exe','socialclubhelper.exe')
  except (psutil.Error,OSError):return False


