import sys,os
os.environ.setdefault('QSG_RHI_BACKEND','d3d11')
from pathlib import Path
def select_backend():
 root=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
 saved=root/'UserData'/'vodka-path.txt'
 if 'PROJECT_VODKA' in os.environ or '--test' in sys.argv:return
 if saved.is_file():
  path=Path(saved.read_text('utf8').strip())
  if (path/'launcher-config.json').is_file() and (path/'vodka.exe').is_file():
   os.environ['PROJECT_VODKA']=str(path);return
 from PyQt6.QtWidgets import QApplication,QFileDialog,QMessageBox
 picker=QApplication(sys.argv)
 picker.setQuitOnLastWindowClosed(False)
 while True:
  folder=QFileDialog.getExistingDirectory(None,'选择已配置的 VODKA 安装目录 / Select VODKA folder')
  if not folder:sys.exit(0)
  if all((Path(folder)/f).is_file() for f in ['vodka.exe','launcher-config.json']):break
  QMessageBox.warning(None,'VODKA','请先在 VODKA 启动器里配置游戏并保存。\nSelect the folder containing vodka.exe and launcher-config.json.')
 saved.parent.mkdir(exist_ok=True);saved.write_text(folder,'utf8')
 os.environ['PROJECT_VODKA']=folder
 return picker
_picker=select_backend() if __name__=='__main__' else None
from shell import *
from PyQt6.QtQuick import QQuickView
from PyQt6.QtGui import QFontDatabase,QColor,QCursor,QIcon
from PyQt6.QtCore import Qt,QEvent,QUrl,QFileSystemWatcher,QAbstractNativeEventFilter
test='--test' in sys.argv
from PyQt6.QtCore import qInstallMessageHandler
def logqt(t,c,m):
 if test or 'Error' in m:
  with (D/'qt.log').open('a',encoding='utf8') as f:f.write(m+'\n')
qInstallMessageHandler(logqt)
(D/'Captures').mkdir(exist_ok=True)
def failure(t,e,b):
 with (D/'errors.log').open('a',encoding='utf8') as f:traceback.print_exception(t,e,b,file=f)
 if test:sys.exit(2)
sys.excepthook=failure
class Hotkey(QAbstractNativeEventFilter):
 def nativeEventFilter(self,t,msg):
  if t==b'windows_generic_MSG' or t==b'windows_dispatcher_MSG':
   m=W.MSG.from_address(int(msg))
   if m.message==0x312 and m.wParam==621:
    QTimer.singleShot(0,lambda:s.key('center'));return True,0
  return False,0
class View(QQuickView):
 def isMinimizedState(v):return v.visibility()==QQuickView.Visibility.Minimized
 def keyPressEvent(v,e):
  if s.popup:return super().keyPressEvent(e)
  k={16777234:'left',16777235:'up',16777236:'right',16777237:'down',16777216:'back',16777220:'ok',16777221:'ok',32:'ok',88:'save',89:'search',66:'back',65:'ok',16777232:'home',16777217:'center',16777264:'settings',16777275:'capture',80:'power',81:'prev',69:'next',77:'more'}.get(e.key())
  if k and (not e.isAutoRepeat() or k in ['up','down','right','left']):s.key(k)
  else:super().keyPressEvent(e)
 def mousePressEvent(v,e):
  if e.button()==Qt.MouseButton.RightButton:s.key('back')
  else:super().mousePressEvent(e)
 def wheelEvent(v,e):
  horiz=s.page in ['home','center','profile']
  s.key(('left' if horiz else 'up') if e.angleDelta().y()>0 else ('right' if horiz else 'down'))
 def closeEvent(v,e):
  if s.updating:
   if s.installing:e.ignore();return
   s.cancel_update()
  if s.ed and not test:s.guarded();e.ignore()
  else:super().closeEvent(e)
def pin(raised):
 if getattr(view,'pinned',False)==raised:return
 u.SetWindowPos.argtypes=[W.HWND,W.HWND,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,W.UINT]
 u.SetWindowPos(int(view.winId()),-1 if raised else -2,0,0,0,0,0x13)
 view.pinned=raised
def display():
 return next((d for d in app.screens() if d.name()==view.displayName),app.primaryScreen())
def fit():
 if view.isVisible() and not view.isMinimizedState() and s.page!='running':
  screen=display()
  if view.screen()!=screen:view.setScreen(screen)
  if view.visibility()!=QQuickView.Visibility.FullScreen:view.showFullScreen()
  if view.geometry()!=screen.geometry():view.setGeometry(screen.geometry())
def full():
 view.setScreen(display());view.setGeometry(display().geometry());view.showFullScreen()
 view.raise_();view.requestActivate();u.SetForegroundWindow(int(view.winId()))
 if s.page in ('home','running'):
  pin(True)
  def settle():
   if s.page not in ('launch','handoff','resume'):
    pin(False)
    if view.isVisible() and not view.isMinimizedState():
     view.raise_();view.requestActivate();u.SetForegroundWindow(int(view.winId()))
  QTimer.singleShot(360,settle)
 for delay in [80,400,1100,2400]:QTimer.singleShot(delay,fit)
def act(k):
 if k=='veil':
  if view.isVisible():view.displayName=view.screen().name()
  pin(True)
 if k=='reveal-client':
  pin(False);view.lower()
 if k=='unveil':
  view.blend.stop();pin(False)
  if s.page=='running' and isinstance(s.proc.child,SteamSession) and s.proc.child.valid():
   u.SetWindowPos(int(view.winId()),s.proc.hwnd,0,0,0,0,0x13)
   view.underGame=True;view.behindSince=time.monotonic()
  view.setOpacity(1)
 if k=='blend':
  if s.proc.hwnd:foreground(s.proc.hwnd)
  view.blend.setDuration(25 if s.p['reduce'] else 525);view.blend.start()

 if k=='pause':view.rootObject().toggle()
 if k=='min' and not isinstance(s.proc.child,SteamSession) and (not test):view.hide() if s.page=='running' else view.showMinimized()
 if k=='front' and (not test):
  view.blend.stop();pin(False)
  view.underGame=False;view.setOpacity(1);full()
 if k in ('restart','exit'):
  if k=='restart':sp.Popen([sys.executable]+([] if getattr(sys,'frozen',False) else [__file__]),cwd=A)
  app.quit()
def capture():
 if view.grabWindow().save(str(D/'Captures'/(datetime.now().strftime('%Y%m%d-%H%M%S%f')+'.png'))):s.latest=uri(max((D/'Captures').glob('*.png')));s.notify('已保存');s.publish()
 else:s.err('不可用')
def tick():
 t=time.monotonic()
 if t-s.check>.25:
  s.check=t;s.status()
  if getattr(view,'underGame',False) and s.page=='running' and t-view.behindSince>1 and u.GetForegroundWindow()==int(view.winId()):
   view.underGame=False;s.home()
  if getattr(view,'pinned',False):
   fg=u.GetForegroundWindow()
   if fg and fg not in (int(view.winId()),s.proc.hwnd) and s.page=='launch':
    owner=W.DWORD();u.GetWindowThreadProcessId(fg,ctypes.byref(owner))
    if isinstance(s.proc.child,SteamSession):
     if not s.proc.child.owned(owner.value) and not s.proc.child.client_foreground() and owner.value!=os.getpid():pin(False)
    elif s.proc.child and owner.value not in (os.getpid(),s.proc.child.pid):pin(False)
  if s.page=='running' and not s.proc.child:s.home();act('front')
  if s.p['sleep'] and not s.proc.child and s.page=='home' and t-s.last>s.p['sleep']*60:s.go('sleep')
  if not s.proc.child and s.page=='home' and not s.ed and t-getattr(s,'refreshTime',0)>2:
   s.refreshTime=t
   signature=release_signature()
   if signature!=s.signature:
    try:s.reload();s.publish()
    except Exception:s.err('VODKA · '+s.tr('不可用'))
    s.signature=signature
  now=(int(time.time()/60),s.pad.info)
  if now!=s.now and s.page!='running':s.now=now;s.publish()
 slow=not view.isExposed() or s.page in ('sleep','running') or view.visibility()==QQuickView.Visibility.Minimized
 active=view.isActive() and s.page!='running'
 k=s.pad.poll(active) if active or s.page=='running' else None
 if k and s.popup and k in ('ok','back'):view.rootObject().finishEntry(k=='ok')
 elif k and not s.popup:s.key(k)
 if t-s.fade>.035:
  s.fade=t
  if not view.isExposed() or view.visibility()==QQuickView.Visibility.Minimized:s.audio.target=0
  s.audio.fade()
 if timer.interval()!=(85 if slow else 12):timer.setInterval(85 if slow else 12)
def main():
 global s,view,app,timer
 ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('ProjectPS5.LocalShell')
 app=_picker or QGuiApplication(sys.argv);app.setWindowIcon(QIcon(str(A/'Assets/Icons/ProjectPS5.ico')));app.setQuitOnLastWindowClosed(True)
 for f in list((A/'Assets/Fonts').glob('*.ttf'))+list((R/'Orbis').glob('SST*.ttf')):QFontDatabase.addApplicationFont(str(f))
 s=Shell();app.aboutToQuit.connect(lambda:s.googleCancel.set());s.pad.poll(False);s.check=s.fade=0
 if test:s.p['volume']=s.p['music']=0
 view=View();view.displayName=app.primaryScreen().name()
 if not test:
  view.visibilityChanged.connect(lambda v:QTimer.singleShot(80,fit) if v in (QQuickView.Visibility.Windowed,QQuickView.Visibility.Maximized) else None)
  for screen in app.screens():screen.geometryChanged.connect(lambda *_:QTimer.singleShot(120,fit))
 view.setTitle('Project PS5 · Independent Shell');view.setColor(QColor('black'));view.setFlags(Qt.WindowType.FramelessWindowHint|Qt.WindowType.Window)
 from PyQt6.QtCore import QPropertyAnimation,QEasingCurve
 view.blend=QPropertyAnimation(view,b'opacity',view);view.blend.setStartValue(1.0);view.blend.setEndValue(0.0);view.blend.setEasingCurve(QEasingCurve.Type.InOutSine)
 view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
 ctx=view.rootContext();ctx.setContextProperty('bridge',s);ctx.setContextProperty('assets',QUrl.fromLocalFile(str(A/'Assets')+'/').toString())
 view.setSource(QUrl.fromLocalFile(str(A/'Main.qml')))
 if not view.rootObject():raise RuntimeError(str([e.toString() for e in view.errors()]))
 s.action.connect(act);s.shot.connect(capture);s.publish()
 view.visibleChanged.connect(lambda v:s.publish() if v and s.page!='running' else None)
 watcher=QFileSystemWatcher([str(A/'Assets/Localization'),str(A/'Assets/Games'),str(A/'Assets/Audio')])
 watcher.directoryChanged.connect(lambda *_:(s.reload(),s.publish()) if not s.ed else None)
 hot=Hotkey();app.installNativeEventFilter(hot)
 if not test:
  u.RegisterHotKey(None,621,0x4003,0x20);view.showFullScreen();s.snd('boot')
 else:
  from check import run
  if '--bench' in sys.argv:
   from check import bench
   view.showFullScreen();QTimer.singleShot(600,lambda:bench(s,view,app))
  else:view.resize(1280,720);view.show();QTimer.singleShot(700,lambda:run(s,view,app))
 timer=QTimer();timer.timeout.connect(tick);timer.start(12)
 if '--google-login' in sys.argv:QTimer.singleShot(700,s.google_login)
 return app.exec()
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:
  failure(*sys.exc_info())
  if not test:u.MessageBoxW(None,str(e),'Project PS5',16)
  sys.exit(1)









