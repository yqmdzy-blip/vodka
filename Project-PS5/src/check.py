from shell import *
from PyQt6.QtCore import Qt
def run(s,w,app):
 try:
  directory=A.parent/'audit';directory.mkdir(exist_ok=True)
  def snap(tag):
   img=w.grabWindow();assert not img.isNull();img.save(str(directory/(tag+'.png')))
  def steps():
   snap('boot');s.key('ok');yield 700
   snap('welcome');s.key('ok');yield 600
   snap('profile');s.key('ok');yield 1250
   assert s.page=='home',s.page
   snap('home');s.key('left');yield 690
   snap('hub');s.key('settings');yield 500
   snap('settings');s.backend();s.group(0);s.key('ok');yield 500
   snap('menu');s.key('back');s.key('back');s.home();s.key('center');yield 640
   snap('center');s.home();s.key('ok');yield 650
   snap('detail')
   for i,g in enumerate(s.games):
    if g['id'].startswith('steam'):
     s.select(i);yield 710
     snap(g['id'])
   s.game=0;s.home()
   for lang in LANG:
    s.p['lang']=lang;s.reload();s.home();s.settings();yield 340
    snap(lang)
   s.p['lang']='zh_CN';s.reload();s.home()
   for x,y in [(1920,1080),(3840,2160),(2560,1440)]:
    w.resize(x,y);s.key('left');yield 630
    snap('hub'+str(x));s.home();s.key('ok');yield 635
    snap('detail'+str(x));s.home()
   s.key('settings');yield 575
   snap('settings1440')
   s.home();yield 700
   snap('home1440')
   s.home();s.key('center');yield 620
   snap('center1440')
   (directory/'ui.log').write_text(str((s.page,w.rendererInterface().graphicsApi(),s.pad.info,len(s.games))),encoding='utf8')
  it=steps()
  def nextstep():
   try:QTimer.singleShot(next(it),nextstep)
   except StopIteration:app.exit(0)
   except Exception:
    (directory/'fail.log').write_text(traceback.format_exc(),encoding='utf8');app.exit(2)
  nextstep()
 except Exception:app.exit(3);raise
def bench(s,w,app):
 directory=A.parent/'audit';directory.mkdir(exist_ok=True)
 stamps=[];metrics={}
 def swap():stamps.append(time.perf_counter())
 w.frameSwapped.connect(swap,Qt.ConnectionType.DirectConnection)
 def steps():
  s.key('ok');yield 600
  for name in ['particles','cards','idle']:
   if name!='particles':s.home()
   yield 1400
   stamps.clear();t=time.perf_counter()
   for j in range(40):
    if name=='cards':s.key('right' if j%8<4 else 'left')
    yield 145
   elapsed=time.perf_counter()-t;frames=list(stamps)
   intervals=sorted((b-a)*1000 for a,b in zip(frames,frames[1:]))
   metrics[name]=dict(swaps=len(frames),seconds=elapsed,average=len(frames)/elapsed,p99=intervals[int(len(intervals)*.99)] if intervals else None)
  metrics['screen']=[w.width(),w.height(),w.screen().refreshRate()]
  (directory/'benchmark.json').write_text(json.dumps(metrics,indent=2))
 def step():
  try:QTimer.singleShot(next(it),step)
  except StopIteration:app.exit(0)
 it=steps();step()






