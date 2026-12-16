from PyQt6.QtGui import QImage,QColor,QRadialGradient,QPainter,QPainterPath,QPen,QLinearGradient
from PyQt6.QtCore import Qt
import math
for name in ['haze','silk','edge','shade','top']:
 w,h=1920,1080
 im=QImage(w,h,QImage.Format.Format_ARGB32_Premultiplied);im.fill(0)
 p=QPainter(im);p.setRenderHint(QPainter.RenderHint.Antialiasing)
 if name=='silk':
  for i in range(116):
   path=QPainterPath();path.moveTo(-100,720+i*2);path.cubicTo(620,1030-i*3,1000,-220+i*5,2020,380+i*2)
   p.setPen(QPen(QColor(176,208,255,round(7+56*math.exp(-i/11))),.9+i%5*.15));p.drawPath(path)
 else:
  if name=='haze':g=QRadialGradient(960,540,550);g.setColorAt(0,QColor(124,150,177,215));g.setColorAt(1,QColor(53,90,149,0))
  else:
   g=QLinearGradient(0,0,1150 if name=='edge' else 0,0 if name=='edge' else 1080)
   for pos,alpha in {'top':[(0,186),(.34,0)],'edge':[(0,180),(1,0)],'shade':[(0,0),(.53,0),(.9,160),(1,227)]}[name]:g.setColorAt(pos,QColor(1,3,10,alpha))
  p.fillRect(0,0,w,h,g)
 p.end();im.save('resources/Assets/Particles/'+name+'.png')
