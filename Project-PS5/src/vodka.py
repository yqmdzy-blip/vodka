import json,os,sys,time,threading,subprocess as sp,shutil,re,secrets,hashlib,traceback,ctypes,math
from pathlib import Path as P

D=P(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
R=P(os.environ.get('PROJECT_VODKA',str(D.parent/'Vodka'))).expanduser().resolve()
A=D if getattr(sys,'frozen',False) else D.parent/'resources'
D=A/'UserData';D.mkdir(exist_ok=True)
cfg=R/'launcher-config.json'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def raw(p):return p.read_bytes() if p.exists() else b''
def put(p,b):
 p.parent.mkdir(exist_ok=True,parents=True)
 t=p.with_suffix('.project-tmp');t.write_bytes(b);os.replace(t,p)
schema={}
for line in (A/'schema.txt').read_text('utf-8-sig').splitlines():
 k,page,launch,opts=line.split('|');schema[k]=[page.lower(),['default']+opts.split(',')]
options={'console':'series-x series-s','dlssPreset':'default M L K J E D C B A','dlssInt8':'off auto-precision auto-performance m-int8 m-perf l-int8 l-perf','subrenderWorkers':'5 6 7 8','prepareMode':'full balanced fast','gameLanguage':'auto en-US fr-FR de-DE it-IT es-ES es-MX pt-BR pt-PT ru-RU pl-PL ko-KR zh-CN zh-TW','dsInput':'auto native sdl','dsTriggerStrength':'weak medium strong','dsLightbar':'dynamic off blue red green amber','resolution':' '.join(schema['resolution'][1])}
flags='skipIntro lazyPipelines perfOverlay hidePipelineBanner autoMinimize ultrawide disableNativeMods allowTearing vsync asyncCompute weatherFix gpuCrashDiagnostics dsTriggers dsHaptics'.split()
nums='streamBudget cardBudget keptMipsMb mipBias dstorageCacheGb'.split()
def release_signature():
 def stamp(p):
  try:return p.stat().st_mtime_ns
  except OSError:return 0
 return tuple(stamp(p) for p in (cfg,R/'vodka.exe',R/'vodka-launcher.exe',R/'CHANGELOG.md',A/'Assets/Games/gta.json'))
def version():
 m=re.search(r'^##\s+\[?v?(\d+\.\d+(?:\.\d+)+)',raw(R/'CHANGELOG.md').decode('utf-8-sig',errors='replace'),re.M|re.I)
 return m[1] if m else '—'
def check_cli(args):
 cli=sp.run([args[0],args[1],'--help'],cwd=R,stdout=sp.PIPE,stderr=sp.STDOUT,creationflags=0x08000000,timeout=6)
 available=set(re.findall(r'--[\w-]+',cli.stdout.decode(errors='replace')))
 missing=[a for a in args[2:] if a.startswith('--') and a!='--' and a not in available]
 if cli.returncode or missing:raise ValueError('VODKA '+version()+' · '+args[1]+' '+','.join(missing)+' · CLI incompatible')
def state():
 if not cfg.exists():raise FileNotFoundError(f"请先用 VODKA 配置游戏，并将 PROJECT_VODKA 指向安装目录。找不到 {cfg}")
 c=read(cfg);p=c['paths'];l=c['launch'];ini=P(p['dataDir'])/'7952987A/settings.ini'
 a=raw(ini);text=a.decode('utf-8-sig')
 vals=dict(re.findall(r'(?m)^[ \t]*(\w+)\s*=[ \t]*([^;\r\n#]+)',text))
 v={k:vals.get(k,'default').strip() for k in schema}
 v.update({'prepareMode':'full','dsInput':'auto','disableNativeMods':False,'gpuCrashDiagnostics':False,**l})
 v['theme']=c.get('theme',{}).get('preset','ember')
 return c,ini,text,dict(paths=p,v=v,schema=schema,options=options,flags=flags,nums=nums,rev=hashlib.sha256(raw(cfg)+a+str(release_signature()).encode()).hexdigest(),version=version(),mods=[x.stem for x in (R/'mods').glob('*.dll')])
def rewrite(t,k,v):
 nl='\r\n' if '\r\n' in t else '\n'
 pat=r'(?m)^([ \t]*'+re.escape(k)+r'[ \t]*=[ \t]*)[^;\r\n#]*'
 if re.search(pat,t):return re.sub(pat,lambda m:m[1]+v+' ',t)
 section='['+schema[k][0]+']'
 if section not in t:return t.rstrip()+nl+section+nl+k+' = '+v+nl
 return t.replace(section,section+nl+k+' = '+v,1)
def running(name):
 return name.lower() in sp.check_output(['tasklist','/FI','IMAGENAME eq '+name,'/NH'],creationflags=0x8000000).decode(errors='ignore').lower()
def save(data):
 c,ini,t,o=state()
 if data['rev']!=o['rev']:raise ValueError('配置已从其他地方更改，请返回主页重新打开设置')
 if running('vodka.exe') or running('vodka-launcher.exe'):raise ValueError('请先退出游戏和原版启动器，再保存')
 changes=data['changes'];l=c['launch'];orig=raw(ini)
 for k,v in changes.items():
  if k=='theme' and v in ['ember','obsidian','paper','zinc','chalk']:c.setdefault('theme',{})['preset']=v
  elif k in options and str(v) in options[k].split():l[k]=int(v) if k=='subrenderWorkers' else v
  elif k in flags and type(v)==bool:l[k]=v
  elif k in nums and (v is None or type(v) in (int,float) and math.isfinite(v) and (k=='mipBias' and -16<=v<=16 or k!='mipBias' and type(v)==int and (0 if k=='dstorageCacheGb' else 1)<=v<=1048576)):l[k]=v
  elif k in schema and k!='resolution' and v in schema[k][1]:t=rewrite(t,k,v)
  else:raise ValueError('请检查设置值 '+k)
 b=D/'backups'/str(time.time_ns());b.mkdir(parents=True);shutil.copy2(cfg,b)
 if ini.exists():shutil.copy2(ini,b)
 try:
  if t!=orig.decode('utf-8-sig'):put(ini,(b'\xef\xbb\xbf' if orig.startswith(b'\xef\xbb\xbf') else b'')+t.encode())
  if c!=read(cfg):put(cfg,json.dumps(c,ensure_ascii=False,indent=2).encode())
  return state()[3]
 except:
  shutil.copy2(b/cfg.name,cfg)
  if orig:put(ini,orig)
  elif ini.exists():ini.unlink()
  raise
def command(pre=False):
 c,ini,t,o=state();p=c['paths'];v=o['v'];game=P(p['gameDir'])/'game_scarlett_master.exe';exe=P(p['larpExe'])
 if not game.is_file() or exe.resolve()!=(R/'vodka.exe').resolve() or not exe.is_file():raise ValueError('请在原版启动器中检查游戏与引擎路径')
 env={k:w for k,w in os.environ.items() if k.upper() not in managed}
 env.update(TEMP=str(R/'temp'),TMP=str(R/'temp'),NO_COLOR='1')
 def setv(k,w):env['LARP_'+k]=str(w)
 for k,w in dict(GAME_DIR=p['gameDir'],CACHE_DIR=p['cacheDir'],DATA_DIR=p['dataDir'],SHADER_REPLACE=p['shaderReplace'],LOG='info').items():setv(k,w)

 for k,w in {'DLSS_PATH':'dlss','FSR_PATH':'fsr','XESS_PATH':'xess','STREAMLINE_DIR':'streamline'}.items():setv(k,R/w)
 if P(p['bindings']).is_file():setv('MNK_BINDINGS',p['bindings'])
 for k,w in dict(RESOLUTION='resolution',SUBRENDER_WORKERS='subrenderWorkers',DLSS_PRESET='dlssPreset',GAME_LANGUAGE='gameLanguage',MIP_BIAS='mipBias',KEPT_MIPS_MB='keptMipsMb',DSTORAGE_CACHE_GB='dstorageCacheGb',DS_TRIGGER_STRENGTH='dsTriggerStrength',DS_LIGHTBAR='dsLightbar').items():
  if v.get(w) not in (None,'default','auto','dynamic','strong'):setv(k,v[w])
 # Use the backend's default ray tracing policy.
 for k,w in dict(LAZY_PIPELINES='lazyPipelines',PERF_OVERLAY='perfOverlay',ULTRAWIDE='ultrawide',NO_MODS='disableNativeMods',HIDE_PIPELINE_BANNER='hidePipelineBanner',VSYNC='vsync',WEATHER_FIX='weatherFix',D3D12_DRED='gpuCrashDiagnostics').items():
  if v.get(w):setv(k,1)
 if not v['allowTearing']:setv('NO_TEARING',1)
 for k,w in dict(DS_TRIGGERS='dsTriggers',DS_HAPTICS='dsHaptics',ASYNC_COMPUTE='asyncCompute').items():
  if not v[w]:setv(k,0)
 if v['dsInput']!='auto':setv('DUALSENSE','native' if v['dsInput']=='native' else 'auto');setv('DS_SDL',int(v['dsInput']=='sdl'))
 if v['dlssInt8']!='off':setv('DLSS_INT8',v['dlssInt8']);setv('DLSS_INT8_DIR',R/'dlss-int8')
 if v['frame_generator']=='xess' and v['frame_generation'] in ('2x','3x','4x'):setv('XESS_FG',v['frame_generation'][0])
 setv('ULTRAWIDE',int(bool(v['ultrawide'])))
 if pre:
  allowed={'LARP_GAME_DIR','LARP_CACHE_DIR','LARP_SHADER_REPLACE','LARP_LOG','LARP_DATA_DIR','LARP_DLSS_PATH','LARP_FSR_PATH','LARP_XESS_PATH','LARP_STREAMLINE_DIR','LARP_MFG_UNLOCKER','LARP_RESOLUTION','LARP_DLSS_INT8','LARP_DLSS_INT8_DIR','LARP_RT','LARP_ULTRAWIDE','LARP_NO_MODS','LARP_MODS_DIR','LARP_MIP_BIAS','LARP_D3D12_DRED','LARP_DUALSENSE','LARP_DS_SDL'}
  env={k:w for k,w in env.items() if k not in managed or k in allowed}
 if pre:return [str(exe),'prepare-shaders',p['gameDir']]+{'full':['--pipelines'],'balanced':['--prepare-mode','balanced'],'fast':[]}[v['prepareMode']],env
 args=[str(exe),'run',str(game),'--execute','--console',v['console']]
 for k,f in [('streamBudget','--stream-budget'),('cardBudget','--card-budget')]:
  if v.get(k):args.extend([f,str(v[k])])
 return args+['--']+(['-skipToIIS'] if v['skipIntro'] else []),env
labels=['分辨率', '显示模式', 'HDR', '帧率上限', '超分辨率', '超分质量', '锐化强度', '锐化算法', '光线重建', '插帧倍率', '插帧技术', 'Reflex低延迟', '纹理细节', '景深', '第一人称', '第一人称视野', '画面暗角', '瞄准暗角', '边缘暗化', '热浪效果', '绘制比例', '人群密度', '车流密度', '缩放比例', '时间抗锯齿', '动态模糊', '模糊上限', '模糊比例', '伽马值', '同步间隔', '性能面板缩放', '目标帧率', '方向光阴影', '全局光照', '画质预设', '灯光质量', '局部阴影', '镜面质量', '粒子质量', '反射质量', '次表面散射', '曲面细分', '纹理质量', '体积效果', '水体质量', '异步计算开关', '透明透射', 'BVH质量', '损伤模型', '贴花质量', '装饰分辨率', '深层表面质量', '屏幕空间方向阴影', '毛皮质量', '草地细节', '毛发显存预算', '毛发模拟', '细节距离', '全局纹理距离', '高材质纹理距离', '中材质纹理距离', '低材质纹理距离', '建筑纹理距离', '物件纹理距离', '高清纹理距离', '独立高清纹理距离', '远景纹理距离', '超远景纹理一', '超远景纹理二', '超远景纹理三', '超远景纹理四', '小物件剔除阈值', '每帧纹理升级上限', '纹理流送', '镜头光晕分辨率', '人物纹理上限', '人物配件纹理上限', '视差遮蔽', '方向光追阴影', '局部光追阴影', '远景光追阴影', '动态光追阴影', '半透明阴影质量', '着色阴影', '草地阴影', '长阴影', '粒子阴影', '柔和阴影', '锐化强度', '屏幕空间反射采样', '传输队列', '树木质量', '树木曲面细分', '远景替身质量', '载具细节偏移', '载具纹理上限', '高清载具数量', '体积光照', '体积光步进分辨率', '水面照明', '水面反射宽度', '水面反射高度', '水面屏幕空间反射', '水体模拟', '波浪模拟', '水面曲面细分', '武器纹理上限', '世界高度阴影', '地图多重采样', '可变速率着色', '时间循环质量', '手动纹理偏移']
names={'console': '主机模式', 'skipIntro': '跳过开场', 'streamBudget': '流送预算（MB）', 'cardBudget': '显存预算（MB）', 'keptMipsMb': '保留纹理（MB）', 'mipBias': '纹理层级偏移', 'dlssPreset': 'DLSS 预设', 'dlssInt8': 'DLSS INT8', 'subrenderWorkers': '渲染线程', 'prepareMode': '预编译模式', 'perfOverlay': '性能监控', 'hidePipelineBanner': '隐藏编译进度', 'autoMinimize': '启动游戏后最小化', 'gameLanguage': '游戏语言', 'ultrawide': '超宽屏', 'disableNativeMods': '禁用原生 MOD', 'allowTearing': '允许画面撕裂', 'vsync': '垂直同步', 'asyncCompute': '异步计算', 'weatherFix': '天气修复', 'gpuCrashDiagnostics': '显卡崩溃诊断', 'dsInput': '手柄输入', 'dsTriggers': '自适应扳机', 'dsTriggerStrength': '扳机强度', 'dsLightbar': '灯条', 'dsHaptics': '触觉反馈', 'dstorageCacheGb': '直接存储缓存（GB）', 'theme': '原版启动器主题', }
groups=[('屏幕和视频', 'console resolution display_mode hdr hdr_peak_brightness hdr_black_level hdr_brightness hdr_paper_white perf_alerts frame_rate vsync allowTearing ultrawide gamma sync_interval'), ('画质与帧生成', 'upscaler upscaler_mode upscaler_sharpening upscaler_sharpener dlssPreset dlssInt8 ray_reconstruction frame_generator frame_generation reflex texture_detail mipBias'), ('镜头和世界', 'first_person first_person_fov depth_of_field vignette aim_vignette dark_edges heat_haze draw_scale crowd_density traffic_density scaling_mode taa motion_blur motion_blur_limit motion_blur_scale weatherFix'), ('游戏与系统', 'gameLanguage skipIntro autoMinimize perfOverlay panel_scale hidePipelineBanner disableNativeMods theme'), ('控制器', 'dsInput dsTriggers dsTriggerStrength dsLightbar dsHaptics'), ('性能与缓存', 'prepareMode streamBudget cardBudget keptMipsMb dstorageCacheGb subrenderWorkers lazyPipelines asyncCompute gpuCrashDiagnostics')]
labels=list(labels)+['HDR 峰值亮度（尼特）', 'HDR 黑位', 'HDR 亮度', 'HDR 界面亮度（尼特）', '性能提醒']
names.update(zip(schema,labels));names['lazyPipelines']='按需编译管线'
groups=[(a,b.split()) for a,b in groups]

groups.extend([('实验性画质',list(schema)[31:112]),('存储与工具',['预编译着色器','打开原版启动器','游戏目录','缓存目录','数据目录','配置备份'])])
zh=dict(always='始终显示',default='默认',auto='自动',off='关闭',on='开启',full='完整',balanced='均衡',fast='快速',windowed='窗口化',borderless='无边框',performance='性能',quality='质量',native='原生',dynamic='动态',weak='弱',medium='中',strong='强',high='高',low='低',ultra='极高',blue='蓝色',amber='琥珀色',green='绿色',red='红色')
zh.update({'zh-CN':'简体中文','zh-TW':'繁体中文','series-x':'Series X','series-s':'Series S','True':'开启','False':'关闭','None':'默认'})
def showval(v):return zh.get(str(v),str(v))

managed={"LARP_ASYNC_COMPUTE","LARP_CACHE_DIR","LARP_DATA_DIR","LARP_DLSS_INT8","LARP_DLSS_INT8_DIR","LARP_DLSS_PATH","LARP_DLSS_PRESET","LARP_DSTORAGE_CACHE_GB","LARP_DS_HAPTICS","LARP_DS_LIGHTBAR","LARP_DS_TRIGGERS","LARP_DS_TRIGGER_STRENGTH","LARP_FSR_PATH","LARP_GAME_DIR","LARP_GAME_LANGUAGE","LARP_HIDE_PIPELINE_BANNER","LARP_KEPT_MIPS_MB","LARP_LAZY_PIPELINES","LARP_LOG","LARP_MFG_UNLOCKER","LARP_MIP_BIAS","LARP_MNK_BINDINGS","LARP_MODS_DIR","LARP_NO_TEARING","LARP_OVERLAY_THEME","LARP_OWNED","LARP_PERF_OVERLAY","LARP_RT","LARP_SHADER_REPLACE","LARP_STREAMLINE_DIR","LARP_SUBRENDER_WORKERS","LARP_ULTRAWIDE","LARP_VSYNC","LARP_WEATHER_FIX","LARP_XESS_FG","LARP_XESS_PATH",'LARP_NO_MODS'}

