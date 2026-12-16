"""Recognise the local PLAYER profile prompt once. No process memory access."""
from runtime import *
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage
def is_prompt(im):
 if im.isNull():return False
 img=im.scaled(240,72,Qt.AspectRatioMode.IgnoreAspectRatio,Qt.TransformationMode.SmoothTransformation)
 for x in (4,30,57,98,136,191,231):
  for y in (4,19,65):
   c=img.pixelColor(x,y)
   if max(abs(c.red()-44),abs(c.green()-46),abs(c.blue()-66))>12:return False
 # White PLAYER and two input hints on a flat slate footer at 16:9.
 def ink(x,y):return img.pixelColor(x,y).green()>156
 def count(a,b):return sum(ink(x,y) for x in range(a,b) for y in range(42,60))
 if not (72<count(144,205)<410 and 35<count(42,133)<650 and 14<count(205,229)<245):return False
 for dx in range(-6,10):
  for dy in range(-2,3):
   score=sum(ink(x+dx,y+dy) for x,y in [(150,48),(150,55),(154,48),(163,48),(163,55),(166,55),(185,48),(188,54),(192,48),(192,55),(196,48),(200,48),(200,55),(203,48)])
   blanks=sum(not ink(x+dx,y+dy) for x,y in [(158,55),(160,49),(167,49),(183,55),(194,50),(198,54),(195,57),(186,46),(201,57)])
   if score>=10 and blanks>=7:return True
 return False
def region(h):
 origin=W.POINT(0,0);rect=W.RECT()
 if not u.ClientToScreen(h,ctypes.byref(origin)) or not u.GetClientRect(h,ctypes.byref(rect)):return QImage()
 w,hgt=rect.right,rect.bottom;sc=QGuiApplication.primaryScreen();r=sc.devicePixelRatio()
 if abs(w/max(hgt,1)-16/9)>.035:return QImage()
 x=round((origin.x+w*.75)/r);y=round((origin.y+hgt*468/540)/r)
 return sc.grabWindow(0,x,y,round(w*.25/r),round(hgt*72/540/r)).toImage()
class Gate:
 def __init__(s,proc):
  s.p=proc;s.sent=False;s.matches=0;s.until=time.monotonic()+100
  b=raw(P(read(cfg)['paths']['bindings'])).decode('utf-8-sig',errors='ignore')
  s.valid=bool(re.search(r'(?im)^\s*A\s*=[^\r\n]*\bEnter\b',b))
 def check(s):
  p=s.p;h=p.hwnd
  if not s.valid or s.sent or not p.child:return
  if time.monotonic()>s.until:
   try:
    with p.log.open('rb') as f:
     f.seek(max(0,p.log.stat().st_size-65536));tail=f.read().decode(errors='replace')
    jobs=re.findall(r'(\d+) being made',tail)
    if jobs and int(jobs[-1])>0:s.until=time.monotonic()+100
    else:return
   except OSError:return
  if not h or not p.ready or u.GetForegroundWindow()!=h or window(p.child.pid)!=h:s.matches=0;return
  if not is_prompt(region(h)):s.matches=0;return
  s.matches+=1
  if s.matches<2 or u.GetForegroundWindow()!=h or p.child.poll()!=None:return
  if any(u.GetAsyncKeyState(v)&0x8000 for v in (13,16,17,18,91,92)):return
  if u.GetForegroundWindow()!=h:return
  s.sent=True
  u.keybd_event(13,28,0,0)
  try:time.sleep(.125)
  finally:u.keybd_event(13,28,2,0)
  return True
