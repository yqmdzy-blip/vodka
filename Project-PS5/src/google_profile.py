"""Google desktop OAuth. Keep profile only. Access token is never persisted."""
import base64,hashlib,json,secrets,time,webbrowser,os
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import urlencode,urlsplit,parse_qs
from urllib.request import Request,urlopen
from pathlib import Path
def config(root):
 p=Path(root)/'google-client.json'
 if not p.is_file():raise ValueError('请先配置 Google 桌面应用客户端')
 d=json.loads(p.read_text('utf-8-sig')).get('installed',{})
 if not d.get('client_id','').endswith('.apps.googleusercontent.com'):raise ValueError('Google 配置需要桌面应用客户端')
 return d
def transfer(url,body=None,token=None):
 import subprocess
 # Send authorization only over stdin. Windows curl uses the system trust store.
 lines=['url = '+json.dumps(url),'silent','show-error','fail','ssl-no-revoke','max-time = 25','max-filesize = 2097152']
 if token:lines.append('header = '+json.dumps('Authorization: Bearer '+token))
 if body:lines.extend(['header = "Content-Type: application/x-www-form-urlencoded"','data = '+json.dumps(urlencode(body))])
 p=subprocess.run(['curl.exe','--config','-'],input=(chr(10).join(lines)).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=0x08000000,timeout=28)
 if p.returncode:raise ValueError('Google HTTPS request failed ('+str(p.returncode)+')')
 return p.stdout
def fetch(url,data=None,token=None):
 return json.loads(transfer(url,data,token))
def login(root,cancel):
 d=config(root);state=secrets.token_urlsafe(32);verifier=secrets.token_urlsafe(64)
 challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
 reply={}
 class Handler(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def do_GET(self):
   q=parse_qs(urlsplit(self.path).query)
   if urlsplit(self.path).path!='/callback' or not secrets.compare_digest(q.get('state',[''])[0],state):
    self.send_error(400);return
   if not q.get('code') and not q.get('error'):self.send_error(400);return
   reply.update({k:v[0] for k,v in q.items()})
   b='<!doctype html><meta charset="utf-8"><title>Project PS5</title><p>登录处理已完成，请返回 Project PS5。</p>'.encode()
   self.send_response(200);self.send_header('Content-Type','text/html;charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 with HTTPServer(('127.0.0.1',0),Handler) as server:
  redirect='http://127.0.0.1:'+str(server.server_port)+'/callback'
  url='https://accounts.google.com/o/oauth2/v2/auth?'+urlencode(dict(client_id=d['client_id'],redirect_uri=redirect,response_type='code',scope='openid email profile',state=state,code_challenge=challenge,code_challenge_method='S256',access_type='online',prompt='select_account'))
  chrome=Path(os.environ.get('ProgramFiles','C:/Program Files'))/'Google/Chrome/Application/chrome.exe'
  if chrome.is_file():
   webbrowser.register('project-chrome',None,webbrowser.BackgroundBrowser(str(chrome)));browser=webbrowser.get('project-chrome')
  else:browser=webbrowser
  if not browser.open(url):raise ValueError('无法打开浏览器')
  end=time.monotonic()+180;server.timeout=.25
  while not reply and not cancel.is_set() and time.monotonic()<end:server.handle_request()
 if cancel.is_set():raise ValueError('Google 登录已取消')
 if not reply:raise ValueError('Google 登录超时')
 if 'error' in reply:raise ValueError('Google 登录未获授权')
 token=fetch('https://oauth2.googleapis.com/token',dict(client_id=d['client_id'],client_secret=d.get('client_secret',''),code=reply['code'],code_verifier=verifier,grant_type='authorization_code',redirect_uri=redirect)).get('access_token')
 if not token:raise ValueError('Google 登录未取得令牌')
 user=fetch('https://openidconnect.googleapis.com/v1/userinfo',token=token)
 if not user.get('sub') or not user.get('email_verified'):raise ValueError('Google 账号资料未通过验证')
 return {k:str(user.get(k,''))[:512] for k in ('sub','name','email','picture')}
def avatar(root,profile):
 from PyQt6.QtGui import QImage
 from PyQt6.QtCore import QBuffer,QByteArray,QIODevice
 path=Path(root)/'Google';path.mkdir(exist_ok=True)
 target=path/(hashlib.sha256(profile['sub'].encode()).hexdigest()+'.png')
 address=urlsplit(profile['picture'])
 if address.scheme!='https' or not (address.hostname or '').endswith('.googleusercontent.com'):return ''
 try:
  b=transfer(profile['picture'])
  if len(b)>2097152:return ''
  im=QImage.fromData(b)
  if im.isNull() or im.width()>4096 or im.height()>4096:return ''
  if im.scaledToWidth(256).save(str(target)):return str(target)
 except Exception:return ''
 return ''

