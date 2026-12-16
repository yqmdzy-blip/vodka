import numpy as np,wave
from pathlib import Path
root=Path('resources/Assets')
def render(name,length,notes,level=.28):
 t=np.arange(int(length*44100))/44100
 y=np.zeros((len(t),2))
 for j,n in enumerate(notes):
  a=t-length*.48*j/len(notes)
  env=np.minimum(1,a/min(.13,length*.095))*np.exp(-4*np.maximum(0,a)/length)*(a>0)
  if name=='ambient':
   a=t;env=np.sin(np.pi*t/length)**2*(.6+.4*np.cos(t*.44+j*2.1))
  for c in range(2):
   y[:,c]+=env*(np.sin(2*np.pi*a*n+.31*np.sin(a*1.1+j+c*.6))+.21*np.sin(2*np.pi*a*n*2.001+c*.4)+.11*np.sin(2*np.pi*a*n*3.003))*((.86+.14*np.sin(j+c*3))/(1+j*.09))
 y*=np.minimum(1,(length-t)/(.15*length))[:,None]
 with wave.open(str(root/'Audio'/(name+'.wav')),'wb') as f:
  f.setparams((2,2,44100,0,'NONE',''));f.writeframes((y*32766*level/np.max(abs(y))).astype('<i2').tobytes())
for k,v in dict(boot=(5,[73.42,146.83,220,293.66,440,659,880]),login=(1.6,[293,440,587,739]),move=(.095,[932,1397],.09),confirm=(.3,[554,830]),back=(.24,[493,370]),error=(.5,[196,185]),change=(.16,[830,1108]),notice=(.72,[660,880]),center=(.5,[277,415,554]),launch=(1.4,[146,220,440,587]),shutdown=(2,[440,293,220,110]),ambient=(32,[73.42,110,146.83,185,220,277.18,329.63,440,554.36],.21)).items():render(k,*v)
from PyQt6.QtGui import QImage,QPainter,QColor,QRadialGradient
for i in range(3):
 a=QImage(96,96,QImage.Format.Format_ARGB32_Premultiplied);a.fill(0);p=QPainter(a);g=QRadialGradient(48,48,48)
 for r,v in [(0,255),(.11,249),(.24,[100,236,214][i]),(.32,[41,40,203][i]),(.6,[12,10,84][i]),(1,0)]:g.setColorAt(r,QColor(255,255,255,v))
 p.fillRect(0,0,96,96,g);p.end();a.save(str(root/'Particles'/f'{i}.png'))

