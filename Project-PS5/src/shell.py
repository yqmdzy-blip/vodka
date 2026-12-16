import vodka_update as up
from runtime import *
from prompt import Gate
import google_profile
from PyQt6.QtCore import QObject,pyqtSlot,pyqtSignal,QTimer,QStorageInfo,QStandardPaths
from PyQt6.QtNetwork import QNetworkInterface
from datetime import datetime
LANG=['zh_CN','zh_TW','en_US','en_GB','ja_JP','ko_KR','fr_FR','de_DE','es_ES','it_IT','pt_PT','ru_RU']
defaults=dict(autoProfile=True,lang='zh_CN',profiles=['玩家 1'],user=0,avatar={},fast=False,reduce=False,contrast=False,large=False,volume=60,music=35,quiet=False,custom=[],history={},favorites=[],notice=[],sleep=0,media='',sort=0,safe=0,brightness=100)
prefs=D/'shell.json'
def size(n):return ('%.2f GB'%(n/2**30)) if n>=2**30 else ('%.1f MB'%(n/2**20))
def storage(f):
 total=0
 for root,dirs,files in os.walk(f):
  for p in files:
   try:total+=os.stat(os.path.join(root,p)).st_size
   except OSError:pass
 return total
class Shell(QObject):
 googleDone=pyqtSignal(object);googleError=pyqtSignal(str);changed=pyqtSignal(str);msg=pyqtSignal(str);shot=pyqtSignal();result=pyqtSignal(str);input=pyqtSignal(str,str);action=pyqtSignal(str);browse=pyqtSignal(str)
 def __init__(s):
  super().__init__();s.p=dict(defaults)
  if prefs.exists():s.p.update(read(prefs))
  s.latest=uri(max((D/'Captures').glob('*.png'),default=None));s.pad=Pads();s.proc=Process();s.audio=Audio();s.audio.music('ambient');s.game=0;s.focus=0;s.stack=[];s.rows=[];s.ed={};s.media='';s.query='';s.popup=False;s.last=time.monotonic();s.entered=s.p['fast'];s.pending=None;s.tab=0;s.now='';s.hold=False
  s.updateEvent.connect(s.update_event)
  s.googleBusy=False;s.googleCancel=threading.Event();s.googleDone.connect(s.google_complete);s.googleError.connect(s.google_failed)
  s.reload();s.page='boot';s.result.connect(s.notify)
 def reload(s):
  s.d=state()[3];s.signature=release_signature()
  s.catalog={f.stem:read(f) for f in (A/'Assets/Games').glob('*.json')}
  s.games=library(s.p['custom']);s.game=min(s.game,len(s.games)-1);s.loc=QLocale(s.p['lang'])
  f=A/'Assets/Localization'/(s.p['lang']+'.json');s.lang=read(f) if f.exists() else {}
 def tr(s,k):return s.lang.get(str(k),str(k))
 def sync(s):
  if '--test' in sys.argv:return
  put(prefs,json.dumps(s.p,ensure_ascii=False,indent=1).encode())
 def snd(s,n):s.audio.play(n,s.p['volume'])
 def notify(s,m):
  s.p['notice']=([m]+s.p['notice'])[:30];s.sync()
  if not s.p['quiet']:s.snd('notice');s.msg.emit(s.tr(m))
 def err(s,m):s.snd('error');s.msg.emit(s.tr(m))
 def go(s,page,i=0):
  if s.page in ('launch','handoff','resume') and page not in ('handoff','running'):s.action.emit('unveil')
  s.page=page;s.focus=i;s.publish()
 def publish(s):
  tr=s.tr;p=s.p;g=s.games[s.game];h=p['history'].get(g['id'],{});playing=s.proc.child!=None and not s.proc.prep
  label='继续游戏' if playing and s.proc.game['id']==g['id'] else '开始游戏'
  tiles=[dict(name=tr('欢迎中心'),cover='',wall='',icon='')]+s.games+[dict(name=tr('游戏库'),cover='',wall='',icon='')]
  local=p['profiles'][p['user']]
  accounts=p.get('googleAccounts',{});active=accounts.get(local,{})
  if s.tab:tiles=[dict(name=tr(x),icon=y,cover='',wall='') for x,y in [('媒体库',''),('截图',''),('视频',''),('音乐','')]]
  if s.page=='home' and s.focus>=0 and s.focus<len(tiles):s.audio.music('gta' if not s.tab and s.focus==1 else 'ambient')
  s.audio.target=p['music']/100 if s.page in ('home','settings','list','center','menu','library','profile') and not s.hold else 0
  drive=shutil.disk_usage(R);percent=round(100*drive.used/drive.total)
  meta=s.catalog.get(g['id'],{})
  line=meta.get('tagline','') if p['lang']=='zh_CN' else ''
  o=dict(userPhoto=uri(active.get('avatar','')),profilePhotos=[uri(accounts.get(n,{}).get('avatar','')) for n in p['profiles']],tagline=line or ({'zh_CN':'美国罪恶城。','zh_TW':'美國罪惡城。','ja_JP':'アメリカ、バイスシティ。','ko_KR':'미국, 바이스 시티.'}.get(p['lang'],'Have a Vice Day') if g['id']=='gta' else ''),xbox=xbox_prompts(s.pad.info),about=meta.get(p['lang'],meta.get('en_US','')),publisher=meta.get('publisher',''),latest=s.latest,installed=g['id'].startswith('steam') or P(g['exe']).exists(),page=s.page,focus=s.focus,tab=s.tab,tiles=tiles,game=g,playing=playing,user=tr(local),avatar=p['avatar'].get(local,0),profiles=[tr(n) for n in p['profiles']],lang=p['lang'],fast=p['fast'],reduce=p['reduce'],contrast=p['contrast'],large=p['large'],safe=p['safe'],bright=p['brightness'],rows=[dict(label=tr(a),value=tr(b),icon=c) for a,b,c in s.rows],title=tr(getattr(s,'title','')),media=s.media,used=percent,space=size(drive.free),pad=s.pad.info or tr('未连接'),history=h.get('last','—'),duration=str(h.get('time',0)//60)+' min',fav=g['id'] in p['favorites'],notice=tr(p['notice'][0]) if p['notice'] else tr('暂无通知'),version=s.d['version'],txt={a:tr(a) for a in ['游戏','媒体','搜索','设置','欢迎回来','按下控制器上的确认键','谁在使用这个控制器？','添加用户','欢迎中心','游戏库','开始游戏','继续游戏','已安装','存储空间','可用空间','周边设备','通知','上次游玩','游玩时间','保存更改','返回','确认','主页','切换器','声音','麦克风','个人资料','电源','退出到 Windows','正在启动','正在关闭','待机','查看','控制中心','我的收藏','更多选项','媒体库','取消','系统信息','已暂停','继续','暂无通知','已保存','游戏中心','选择用户','没有匹配的结果','辅助功能','截图','游戏预设','无可用截图','未安装']},play=tr(label),edited=len(s.ed),clock=s.loc.toString(QDateTime.currentDateTime().time(),QLocale.FormatType.ShortFormat),date=s.loc.toString(QDateTime.currentDateTime().date(),QLocale.FormatType.LongFormat))
  s.changed.emit(json.dumps(o,ensure_ascii=False))
 def push(s,title,entries,kind='list',idx=0,replace=False):
  if not replace:s.stack.append((s.page,s.focus,s.rows,getattr(s,'title',''),getattr(s,'acts',[])))
  s.title=title;s.rows=[(x[0],str(x[2]) if len(x)>2 else '',x[3] if len(x)>3 else '') for x in entries];s.acts=[x[1] for x in entries];s.go(kind,min(idx,max(0,len(entries)-1)))
 def pop(s):
  if not s.stack:return s.home()
  s.page,s.focus,s.rows,s.title,s.acts=s.stack.pop();s.publish()
 def home(s):
  s.stack=[];s.rows=[];s.tab=0;s.hold=False;s.go('home',s.game+1)
 def ask(s,label,v,fn):s.pending=fn;s.popup=True;s.input.emit(s.tr(label),str(v))
 @pyqtSlot(str,bool)
 def reply(s,v,ok):
  s.popup=False
  try:
   if ok and s.pending:s.pending(v.strip())
  except Exception as ex:s.err(str(ex))
 def choose(s,k,values,labels=None,cb=None):
  def apply(v):
   s.p[k]=v;s.sync();s.snd('change');s.pop()
   if cb:cb()
  s.push(s.title,[(labels[j] if labels else str(v),lambda v=v:apply(v)) for j,v in enumerate(values)],'menu',values.index(s.p[k]) if s.p[k] in values else 0)
 def pref(s,title,items,replace=False):
  def again():s.pref(title,items,True)
  def row(x):
   name,k=x[:2];v=s.p[k]
   if len(x)==2:
    def change():s.p[k]=not s.p[k];s.sync();s.snd('change');again()
    return name,change,showval(v)
   vals=x[2];labs=x[3] if len(x)>3 else None
   return name,lambda:s.choose(k,vals,labs,again),labs[vals.index(v)] if labs else str(v)
  s.push(title,[row(x) for x in items],idx=s.focus if replace else 0,replace=replace)
 def profile(s,i):
  if i==len(s.p['profiles']):return s.push('添加用户',[('使用 Google 登录',s.google_login),('本地用户',lambda:s.ask('添加用户','',s.adduser))],'menu')
  s.p['user']=i;s.sync();s.snd('login');s.entered=True;s.stack=[];s.go('login')
 def adduser(s,v):
  if not v or v in s.p['profiles'] or len(v)>22:return s.err('名称无效')
  s.p['profiles'].append(v);s.profile(len(s.p['profiles'])-1)
 def google_login(s):
  if s.googleBusy:return s.err('Google 登录正在进行')
  try:google_profile.config(D)
  except ValueError as e:return s.err(str(e))
  s.googleCancel=threading.Event();s.googleBusy=True
  s.push('Google 登录',[('请在浏览器中完成登录',None),('取消登录',s.google_cancel)],'menu')
  s.action.emit('reveal-client')
  cancel=s.googleCancel
  def worker():
   try:
    profile=google_profile.login(D,cancel)
    profile['avatar']=google_profile.avatar(D,profile)
    if not cancel.is_set():s.googleDone.emit(profile)
   except Exception as e:
    if not cancel.is_set():
     with (D/'google-status.log').open('a',encoding='utf8') as f:f.write(type(e).__name__+' '+str(getattr(e,'code',''))+'\n')
     s.googleError.emit('Google 登录失败，请检查网络和客户端配置')
  threading.Thread(target=worker,daemon=True).start()
 def google_cancel(s):
  s.googleCancel.set();s.googleBusy=False;s.home()
 def google_failed(s,message):
  s.googleBusy=False;s.home();s.action.emit('front');s.err(message)
 def google_complete(s,profile):
  if s.googleCancel.is_set():return
  s.googleBusy=False
  accounts=s.p.setdefault('googleAccounts',{})
  local=next((n for n,a in accounts.items() if a.get('sub')==profile['sub'] and n in s.p['profiles']),None)
  if local is None:
   base=(profile['name'] or profile['email'].split('@')[0])[:22] or 'Google'
   local=base;i=2
   while local in s.p['profiles']:local=base[:18]+' '+str(i);i+=1
   s.p['profiles'].append(local)
  accounts[local]=profile;s.p['user']=s.p['profiles'].index(local);s.sync()
  s.action.emit('front');s.profile(s.p['user'])
 def google_menu(s):
  user=s.p['profiles'][s.p['user']];account=s.p.get('googleAccounts',{}).get(user)
  if not account:return s.google_login()
  def forget():
   s.p['googleAccounts'].pop(user,None);s.sync();s.pop();s.home()
  s.push('Google 账号',[('姓名',None,account.get('name','')),('邮箱',None,account.get('email','')),('重新登录并同步资料',s.google_login),('退出 Google 账号',lambda:s.push('移除本机 Google 资料？',[('取消',s.pop),('确认',forget)],'menu'))])
 def accounts(s):
  p=s.p;user=p['profiles'][p['user']]
  def rename(v):
   if not v or v in p['profiles'] or len(v)>22:return s.err('名称无效')
   p['profiles'][p['user']]=v;p['avatar'][v]=p['avatar'].pop(user,0);
   if user in p.get('googleAccounts',{}):p['googleAccounts'][v]=p['googleAccounts'].pop(user)
   s.sync();s.pop();s.accounts()
  def avatar(i):p['avatar'][user]=i;s.sync();s.pop()
  def delete():
   if len(p['profiles'])<=1:return s.err('不可用')
   p.get('googleAccounts',{}).pop(user,None);p['profiles'].pop(p['user']);p['user']=0;p['avatar'].pop(user,None);s.sync();s.home()
  s.push('用户和账号',[('切换用户',lambda:s.go('profile',p['user']),user),('Google 账号',s.google_menu,p.get('googleAccounts',{}).get(user,{}).get('email','未登录')),('添加用户',lambda:s.profile(len(p['profiles']))),('更改名称',lambda:s.ask('更改名称',user,rename)),('头像',lambda:s.push('头像',[(v,lambda i=i:avatar(i)) for i,v in enumerate(['蓝色','绿色','红色','紫色','琥珀色'])],'menu')),('登录设置',lambda:s.pref('登录设置',[('快速启动','fast'),('自动确认游戏档案','autoProfile')])),('PlayStation Network',None,'不可用'),('隐私',None,'仅限本地')]+([('删除用户',lambda:s.push('删除本地用户？',[('取消',s.pop),('确认',delete)],'menu'))] if len(p['profiles'])>1 else []))
 def settings(s):
  if not s.ed:s.d=state()[3]
  s.push('设置',[(a,b,'',chr(c)) for a,b,c in [
  ('用户和账号',s.accounts,0xe77b),('家庭和家长控制',lambda:s.info('家庭和家长控制',[('PlayStation Network','不可用')]),0xe716),('系统',s.system,0xe770),('存储空间',s.storage,0xeeda),('声音',s.sound,0xe767),('屏幕和视频',s.video,0xe7f4),('周边设备',s.pads,0xe7fc),('通知',lambda:s.pref('通知',[('免打扰','quiet')]),0xea8f),('截取画面和广播',s.captures,0xe722),('网络',s.network,0xe774),('辅助功能',lambda:s.pref('辅助功能',[('较大文字','large'),('高对比度','contrast'),('减少动态效果','reduce')]),0xe776),('保存数据和游戏设置',s.backend,0xe74e),('VODKA',s.backend,0xe950)]],'settings')
 def info(s,title,pairs):s.push(title,[(a,None,b) for a,b in pairs])
 def system(s):
  def languages():
   def change(k):s.p['lang']=k;s.sync();s.reload();s.pop();s.pop();s.system()
   s.push('系统语言',[(QLocale(x).nativeLanguageName()+'  ·  '+x[-2:],lambda x=x:change(x)) for x in LANG],idx=LANG.index(s.p['lang']))
  def backup():
   t=D/'backups'/str(time.time_ns());t.mkdir(parents=True);s.sync()
   for f in (prefs,cfg,state()[1]):
    if f.exists():shutil.copy2(f,t)
   s.notify('已备份')
  def reset():
   for k in 'fast contrast large reduce quiet volume music sleep safe brightness'.split():s.p[k]=defaults[k]
   s.sync();s.pop();s.notify('已恢复默认设置')
  s.push('系统',[('系统信息',lambda:s.info('系统信息',[('Project PS5','0.7.3'),('VODKA',s.d['version']),('Windows',sys.getwindowsversion().build),('CPU',os.cpu_count()),('RAM',size(psutil.virtual_memory().total)),('PlayStation Network','不可用')])),('系统语言',languages,s.p['lang']),('日期和时间',lambda:s.info('日期和时间',[('Windows',s.loc.toString(QDateTime.currentDateTime(),QLocale.FormatType.LongFormat))])),('节能',lambda:s.pref('节能',[('自动待机','sleep',[0,5,15,30,60],['关闭','5 min','15 min','30 min','60 min'])])),('外观和声音',s.sound),('数据备份',backup),('恢复默认设置',lambda:s.push('恢复外壳偏好设置？',[('取消',s.pop),('确认',reset)],'menu')),('系统更新',None,'仅限本地')])
 def sound(s):
  def devices():s.info('音频设备',[('音频输出',x.description()) for x in QMediaDevices.audioOutputs()]+[('麦克风',x.description()) for x in QMediaDevices.audioInputs()])
  s.push('声音',[('音频设备',devices,QMediaDevices.defaultAudioOutput().description()),('音量',lambda:s.pref('音量',[('系统音乐','music',list(range(0,101,5))),('系统音效','volume',list(range(0,101,5)))])),('麦克风',devices,QMediaDevices.defaultAudioInput().description())])
 def video(s):
  d=QGuiApplication.primaryScreen();r=d.size()*d.devicePixelRatio()
  s.push('屏幕和视频',[('视频输出信息',lambda:s.info('视频输出信息',[('显示器',d.name()),('分辨率',f'{r.width()} × {r.height()}'),('刷新率',f'{d.refreshRate():g} Hz')])),('显示区域',lambda:s.pref('显示区域',[('安全区域','safe',[0,1,2,3,4,5]),('界面亮度','brightness',list(range(40,101,5)))])),('VODKA',lambda:s.group(0)),('HDR / VRR',lambda:os.startfile('ms-settings:display'))])
 def pads(s):
  def rumble():
   if not s.pad.pad or not s.pad.sdl.SDL_RumbleGamepad(s.pad.pad,15000,15000,280):s.err('不可用')
  s.push('周边设备',[('控制器',None,s.pad.info or '未连接'),('测试振动',rumble),('VODKA',lambda:s.group(4)),('Bluetooth',lambda:os.startfile('ms-settings:bluetooth'))])
 def network(s):
  def test():
   def probe():
    try:
     with socket.create_connection(('www.microsoft.com',443),4):s.result.emit('连接成功')
    except OSError:s.result.emit('连接失败')
   threading.Thread(target=probe,daemon=True).start()
  def dns():
   out=sp.check_output(['ipconfig','/all'],creationflags=0x08000000).decode('mbcs',errors='ignore')
   s.info('DNS',[(str(j+1),x) for j,x in enumerate(re.findall(r'(?im)^\s*DNS[^:\r\n]*:\s*([a-f\d:.]+)',out)) if x])
  entries=[('测试网络连接',test),('DNS',dns)]
  for a in QNetworkInterface.allInterfaces():
   if a.flags()&QNetworkInterface.InterfaceFlag.IsUp:
    for x in a.addressEntries():
     if x.ip().toIPv4Address():entries.append((a.humanReadableName(),None,x.ip().toString()))
  s.push('网络',entries)
 def storage(s):
  def folder(k,f):
   s.msg.emit(s.tr('正在计算'))
   def calc():s.result.emit(s.tr(k)+'   '+size(storage(f)))
   threading.Thread(target=calc,daemon=True).start()
  p=s.d['paths'];entries=[(v.rootPath(),None,size(v.bytesAvailable())+' / '+size(v.bytesTotal())) for v in QStorageInfo.mountedVolumes() if v.isReady()]
  for k,f in [('游戏',p['gameDir']),('保存数据',P(p['dataDir'])/'7952987A/saves'),('缓存',p['cacheDir']),('截图',D/'Captures'),('应用程序',A)]:
   entries.append((k,lambda k=k,f=f:folder(k,f),'›'))
  s.push('存储空间',entries)

 updateEvent=pyqtSignal(object)
 updating=False
 def check_update(s,info=None,custom=False):
  if s.updating:return
  if s.ed or s.proc.child:return s.err(s.tr('请先保存设置并退出游戏'))
  s.updating=True;s.installing=False;s.updateId=getattr(s,'updateId',0)+1
  job=s.updateId
  current=version()
  s.push('VODKA',[(s.tr('正在下载') if info else s.tr('正在检查更新'),None,current),('取消',s.cancel_update)],idx=1,replace=bool(info))
  def send(kind,arg):
   if s.updateId!=job:raise InterruptedError()
   s.updateEvent.emit((job,kind,arg))
  def worker():
   try:
    up.number(current)
    if info is None:
     release=up.latest()
     send('result',(current,release,up.localized(R)))
    else:
     up.idle()
     data=up.download(info,lambda msg:send('progress',msg))
     if s.updateId!=job:return
     s.installing=True
     if s.updateId!=job:return
     send('install',info[0])
     folder=up.apply(R,data,info,current,custom)
     send('done',folder)
   except InterruptedError:return
   except Exception as exc:
    if s.updateId==job:send('error',str(exc))
  threading.Thread(target=worker,daemon=True).start()
 def cancel_update(s):
  if not s.installing:
   s.updateId+=1;s.updating=False;s.pop()
 def update_event(s,event):
  job,kind,payload=event
  if job!=s.updateId:return
  if kind=='progress':
   s.rows[0]=(s.tr('正在下载'),payload,'');s.publish();return
  if kind=='install':
   s.push('VODKA',[('正在备份并安装',None,payload)],replace=True);return
  s.updating=False;s.installing=False
  if kind=='error':
   (D/'update.log').write_text(payload,encoding='utf8')
   rows=[('重试',lambda:(s.pop(),s.check_update())),('打开日志',lambda:os.startfile(D/'update.log'))]
   return s.push('更新失败',rows,replace=True)
  if kind=='done':
   s.reload();s.pop();s.pop();s.backend();s.notify('更新完成')
   return s.push('更新完成',[('VODKA',None,version()),('配置备份',lambda:os.startfile(payload)),('返回',s.pop)],idx=2)
  current,release,custom=payload
  newer=up.number(release[0])>up.number(current)
  def confirm():
   title='安装官方版将替换 F10 汉化' if custom else '安装更新'
   s.push(title,[('取消',s.pop),('备份并安装官方版',lambda:install(),release[0])],'menu')
  def install():
   s.pop();s.check_update(release,custom)
  rows=[('当前版本',None,current),('最新正式版',None,release[0]),('更新说明',lambda:os.startfile(up.WEB+'/tag/v'+release[0]))]
  if newer:rows.append(('安装更新',confirm,f'{release[2]/1048576:.1f} MiB'))
  rows.append(('返回',s.pop))
  s.push('有可用更新' if newer else '已是最新版本',rows,idx=3,replace=True)
 def backend(s):
  s.push('VODKA',[('检查更新',s.check_update,version())]+[(a,lambda i=i:s.group(i)) for i,(a,_) in enumerate(groups)]+[('保存更改',s.commit)])
 def group(s,j,replace=False):
  title,keys=groups[j]
  if j==7:
   def prep():s.pop();s.proc.start(s.games[0],True);s.notify('正在预编译着色器')
   def openpath(path):
    if P(path).is_dir():os.startfile(path)
    else:s.err('目录尚未创建')
   s.push(title,[('预编译着色器',lambda:s.push('预编译着色器',[('取消',s.pop),('确认',prep)],'menu'))]+[(k,lambda f=f:openpath(f),str(f)) for k,f in [('游戏目录',s.d['paths']['gameDir']),('缓存目录',s.d['paths']['cacheDir']),('数据目录',s.d['paths']['dataDir']),('配置备份',D/'backups'),('日志',D)]])
   return
  def edit(k):
   v=s.ed.get(k,s.d['v'].get(k))
   def setv(w):
    if s.page=='menu':s.pop()
    if str(w)==str(s.d['v'].get(k)):s.ed.pop(k,None)
    else:s.ed[k]=w
    s.snd('change');s.group(j,True)
   if k in flags:return setv(not v)
   if k in nums:return s.ask(names[k],v if v!=None else '',lambda t:setv((float(t) if k=='mipBias' else int(t)) if t else None))
   vals=options[k].split() if k in options else ['ember','obsidian','paper','zinc','chalk'] if k=='theme' else schema[k][1]
   s.push(names[k],[(showval(w),lambda w=w:setv(w)) for w in vals],'menu',vals.index(str(v)) if str(v) in vals else 0)
  s.push(title,[(names[k],lambda k=k:edit(k),showval(s.ed.get(k,s.d['v'].get(k))),'•' if k in s.ed else '') for k in keys]+[('保存更改',s.commit)],idx=s.focus if replace else 0,replace=replace)
 def commit(s):
  if not s.ed:return s.msg.emit(s.tr('没有更改'))
  s.d=save(dict(rev=s.d['rev'],changes=s.ed));s.ed={};s.notify('已保存');s.home()
 def discard(s):s.ed={};s.home()
 def guarded(s):
  if s.ed:s.push('保存更改',[('保存更改',s.commit),('放弃更改',s.discard),('取消',s.pop)],'menu');return True
 def select(s,j):
  s.game=j;s.stack=[];s.rows=[];s.tab=0;s.go('detail')
 def library(s,q='',fav=False):
  def add(f):
   path=QUrl(f).toLocalFile()
   if P(path).suffix.lower()=='.exe' and P(path).is_file() and path not in s.p['custom']:
    s.p['custom'].append(path);s.sync();s.reload();s.pop();s.library()
  def sort():s.p['sort']=1-s.p['sort'];s.sync();s.pop();s.library(q,fav)
  def browse():s.pending=add;s.popup=True;s.browse.emit('exe')
  rows=[('搜索',s.search),('排序',sort,'名称' if not s.p['sort'] else '上次游玩'),('我的收藏',lambda:s.library('',not fav)),('添加游戏',browse)]
  pairs=sorted(enumerate(s.games),key=lambda pair:s.p['history'].get(pair[1]['id'],{}).get('last','') if s.p['sort'] else pair[1]['name'].lower(),reverse=bool(s.p['sort']))
  for j,g in pairs:
   if q.lower() not in (g['name']+(' GTA VI GTA6 侠盗猎车手' if j==0 else '')).lower() or fav and g['id'] not in s.p['favorites']:continue
   rows.append((g['name'],lambda j=j:s.select(j),'已安装' if g['id'].startswith('steam') or P(g['exe']).exists() else '不可用','★' if g['id'] in s.p['favorites'] else ''))
  if len(rows)==4:rows.append(('没有匹配的结果',None))
  s.push('游戏库',rows,idx=4)
 def search(s):s.ask('搜索','',s.library)
 def more(s):
  g=s.games[s.game];f=s.p['favorites'];id=g['id']
  def fav():f.remove(id) if id in f else f.append(id);s.sync();s.pop()
  items=[('移出收藏' if id in f else '加入收藏',fav),('游戏预设',s.backend)] if id=='gta' else [('移出收藏' if id in f else '加入收藏',fav)]
  if s.proc.child and not s.proc.prep:items.append(('关闭游戏',s.confirmclose))
  s.push(g['name'],items,'menu')
 def captures(s):s.push('截取画面和广播',[('截图',s.shot.emit),('媒体库',lambda:s.gallery(1)),('打开文件夹',lambda:os.startfile(D/'Captures'))])
 def gallery(s,i):
  def use(t):s.p['media']=QUrl(t).toLocalFile();s.sync();s.pop();s.gallery(i)
  def folder():s.pending=use;s.popup=True;s.browse.emit('folder')
  def play(f):s.media=uri(f);s.push(f.name,[],'picture' if f.suffix.lower() in pics else 'movie')
  pics=['.png','.jpg','.jpeg','.webp'];vid=['.mp4','.mkv','.webm','.mov'];mus=['.mp3','.wav','.flac','.m4a']
  allowed=[pics+vid+mus,pics,vid,mus][i];rows=[('选择媒体文件夹',folder)]
  for root in [D/'Captures']+([P(s.p['media'])] if i!=1 and s.p['media'] else []):
   if root.is_dir():
    for f in sorted(root.iterdir(),key=lambda x:x.stat().st_mtime,reverse=True):
     if f.is_file() and f.suffix.lower() in allowed:rows.append((f.name,lambda f=f:play(f),size(f.stat().st_size)))
  if len(rows)==1:rows.append(('没有匹配的结果',None))
  s.push(['媒体库','截图','视频','音乐'][i],rows)
 def center(s):
  if s.page=='center':return s.resume() if s.stack and s.stack[-1][0]=='running' else s.pop()
  if s.page=='running':s.action.emit('front')
  def inbox():s.info('通知',[(str(j+1),v) for j,v in enumerate(s.p['notice'])] or [('暂无通知','')])
  def switch():
   if s.proc.child and not s.proc.prep:s.push('切换器',[('继续游戏',s.resume,s.proc.game['name']),('关闭游戏',s.confirmclose)],'menu')
   else:s.library()
  s.snd('center')
  s.push('控制中心',[(k,f,'',chr(icon)) for k,f,icon in [('主页',lambda:s.home() if not s.guarded() else None,0xe80f),('切换器',switch,0xe8ab),('通知',inbox,0xea8f),('Game Base',lambda:s.info('Game Base',[('PlayStation Network','不可用')]),0xe716),('音乐',lambda:s.gallery(3),0xe8d6),('声音',s.sound,0xe767),('麦克风',lambda:s.info('麦克风',[('麦克风',x.description()) for x in QMediaDevices.audioInputs()]),0xe720),('周边设备',s.pads,0xe7fc),('个人资料',s.accounts,0xe77b),('电源',s.power,0xe7e8)]],'center')
 def power(s):
  if s.guarded():return
  def off(mode):
   if s.proc.child:return s.err('请先关闭游戏或等待任务结束')
   s.mode=mode;s.snd('shutdown');s.go('shutdown')
  s.push('电源',[('待机',lambda:s.go('sleep')),('重新启动应用',lambda:off('restart')),('关闭应用',lambda:off('exit')),('退出到 Windows',lambda:off('exit'))],'menu')
 def play(s):
  if s.guarded():return
  g=s.games[s.game]
  if s.proc.child:
   if not s.proc.prep and s.proc.game['id']==g['id']:return s.resume()
   return s.err('任务正在运行')
  if not g['id'].startswith('steam') and not P(g['exe']).is_file():return s.err('找不到游戏文件')
  s.snd('launch');s.go('launch')
 def resume(s):
  if not s.proc.child or not s.proc.ready or not s.proc.hwnd:return s.err('正在启动')
  s.stack=[];s.go('resume');s.action.emit('veil');s.action.emit('blend')
 def confirmclose(s):
  def close():
   if not s.proc.close():s.err('无法关闭窗口')
   else:s.pop();s.notify('已请求关闭游戏')
  s.push('关闭游戏？',[('取消',s.pop),('确认',close)],'menu')
 def status(s):
  event=s.proc.poll()
  if s.page=='running' and getattr(s,'gate',None) and s.gate.check():
   with (D/'lifecycle.log').open('a') as f:f.write(time.ctime()+' PLAYER Enter sent PID '+str(s.proc.child.pid)+chr(10))
  if event=='client' and s.page=='launch':s.action.emit('reveal-client')
  if event=='cancel':
   s.home();s.action.emit('front');s.err('Steam · '+s.tr('不可用'));return
  if event=='ready':
   if s.page=='launch':s.go('handoff');s.action.emit('blend')
   else:s.notify('游戏已就绪')
  if event=='timeout':s.home();s.err('窗口等待超时，进程仍在运行')
  if event=='exit':
   code=s.proc.code
   if not s.proc.prep:
    id=s.proc.game['id'];hist=s.p['history'];hist[id]=dict(time=hist.get(id,{}).get('time',0)+s.proc.duration,last=datetime.now().strftime('%Y-%m-%d %H:%M'))
    s.game=next((j for j,g in enumerate(s.games) if g['id']==id),0);s.home();s.action.emit('front')
   if code:s.err(s.tr('程序异常退出')+'  '+str(code)+'  '+s.proc.log.name)
   else:s.notify('任务已结束')
 @pyqtSlot(str)
 def done(s,page):
  if page!=s.page:return
  try:
   if page=='boot':
    if s.p['fast']:s.home()
    else:s.go('welcome')
   elif page=='login':s.home()
   elif page=='launch':
    if not s.proc.child:
     s.action.emit('veil')
     s.proc.start(s.games[s.game])
     s.gate=Gate(s.proc) if s.p['autoProfile'] and s.games[s.game]['id']=='gta' else None
   elif page in ('handoff','resume'):
    if s.proc.child and s.proc.hwnd:s.go('running');s.action.emit('min');s.action.emit('unveil');foreground(s.proc.hwnd)
    else:s.home()
   elif page=='shutdown':s.action.emit(s.mode)
  except Exception as ex:s.home();s.err(str(ex))
 @pyqtSlot(int)
 def click(s,i):
  if s.popup:return
  s.focus=i;s.key('ok')
 @pyqtSlot(str)
 def key(s,k):
  try:s.handle(k)
  except Exception as ex:
   with (D/'errors.log').open('a',encoding='utf8') as f:traceback.print_exc(file=f)
   s.err(str(ex))
 def handle(s,k):
  if s.updating:
   if (k=='back' or (k=='ok' and s.focus==1)) and not s.installing:s.cancel_update()
   return
  if s.page=='running' and k not in ('center','home'):return
  a=s.page;i=s.focus;s.last=time.monotonic()
  if s.popup or a in ('shutdown','login','handoff','resume'):return
  if a=='boot':return s.done(a)
  if a=='sleep':s.snd('login');return s.home()
  if a=='launch':
   if k=='back' and s.proc.child:s.home()
   return
  if a=='welcome':
   if k=='back':return s.power()
   s.snd('confirm');return s.go('profile',s.p['user'])
  if k=='storage':return s.storage()
  if k=='pads':return s.pads()
  if k=='inbox':return s.info('通知',[(str(j+1),v) for j,v in enumerate(s.p['notice'])] or [('暂无通知','')])
  if k=='captures':return s.captures()
  if k=='recent':return s.select(s.game)
  if k=='center':return s.center()
  if k=='home':
   if not s.guarded():s.action.emit('front');s.home()
   return
  if k=='capture':return s.shot.emit()
  if k=='power':return s.power()
  if k=='settings':return s.settings()
  if k=='save' and s.ed:return s.commit()
  if k=='search':return s.search()
  if k=='more' and (a=='detail' or a=='home' and not s.tab and 0<i<=len(s.games)):return s.more()
  if k=='back':
   s.snd('back')
   if a=='profile':return s.home() if s.entered else s.go('welcome')
   if a=='home':
    if i<0:return s.go('home',0 if s.tab else s.game+1)
    return s.center()
   if a=='settings' and s.guarded():return
   if a=='detail':return s.home()
   if s.stack and s.stack[-1][0]=='running':return s.resume()
   return s.pop()
  if k=='ok':
   s.snd('confirm')
   if a=='profile':return s.profile(i)
   if a=='center' and i>=10:
    if i==10:return s.resume() if s.proc.child and not s.proc.prep else s.select(s.game)
    if i==11:return s.library()
    if i==12:return s.storage()
    if i==13:return s.gallery(1)
   if a=='detail':return s.play() if i==0 else s.more()
   if a=='home':
    if i in (-5,-4):s.tab=int(i==-4);return s.go('home',0)
    if i==-3:return s.search()
    if i==-2:return s.settings()
    if i==-1:return s.accounts()
    if s.tab:return s.gallery(i)
    if i==0:return s.center()
    if i==len(s.games)+1:return s.library()
    return s.select(i-1)
   if a=='movie':return s.action.emit('pause')
   if a in ('list','menu','settings','center') and 0<=i<len(s.acts) and s.acts[i]:return s.acts[i]()
   return
  if k not in ('left','right','up','down','prev','next'):return
  d=-1 if k in ('left','up','prev') else 1
  if a=='home':
   if k in ('prev','next'):s.tab=1-s.tab;i=0
   elif k=='up':i=-5+s.tab
   elif k=='down':
    if i<0:i=0 if s.tab else s.game+1
    elif s.tab:return s.gallery(i)
    elif 0<i<=len(s.games):return s.select(i-1)
    else:return s.center() if i==0 else s.library()
   elif i<0:i=max(-5,min(-1,i+d))
   else:i=max(0,min(3 if s.tab else len(s.games)+1,i+d))
   if not s.tab and 0<i<=len(s.games):s.game=i-1
  elif a=='profile':
   n=len(s.p['profiles']);i=max(-1,min(n-1,(-1 if i==n else i)+d))% (n+1)
  elif a=='detail':
   if k=='up':return s.home()
   i=max(0,min(1,i+d))
  elif a=='center':
   if k=='up':i=10 if i<10 else i
   elif k=='down':i=0
   else:i=max(10,min(13,i+d)) if i>=10 else max(0,min(9,i+d))
  elif a in ('list','settings','menu'):i=max(0,min(len(s.rows)-1,i+d))
  else:return
  s.snd('move');s.focus=i;s.publish()










