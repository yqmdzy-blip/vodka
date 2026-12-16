from PyQt6.QtGui import QImage,QPainter,QColor,QLinearGradient,QPainterPath,QPen,QRadialGradient
from PyQt6.QtCore import Qt,QRectF,QByteArray,QBuffer,QIODevice
from pathlib import Path
import struct
out=Path('resources/Assets/Icons')
out.mkdir(exist_ok=True,parents=True)
im=QImage(1024,1024,QImage.Format.Format_ARGB32_Premultiplied);im.fill(0)
p=QPainter(im);p.scale(4,4);p.setRenderHint(QPainter.RenderHint.Antialiasing);p.setPen(Qt.PenStyle.NoPen)
g=QLinearGradient(40,0,183,250)
for t,c in [(0,'#153679'),(.56,'#07142f'),(1,'#130e30')]:g.setColorAt(t,QColor(c))
p.setBrush(g);p.drawRoundedRect(4,4,248,248,58,58)
clip=QPainterPath();clip.addRoundedRect(QRectF(4,4,248,248),58,58);p.setClipPath(clip)
for x,y,r,c in [(217,11,155,'#227bff'),(22,254,178,'#5942eb')]:
 g=QRadialGradient(x,y,r);g.setColorAt(0,QColor(c));g.setColorAt(1,QColor('transparent'));p.fillRect(0,0,256,256,g)
path=QPainterPath();path.moveTo(211,42);path.lineTo(191,77);path.lineTo(103,77);path.lineTo(94,104);path.lineTo(151,104);path.cubicTo(242,104,224,215,142,215);path.lineTo(44,215);path.lineTo(65,178);path.lineTo(143,178);path.cubicTo(179,178,187,138,151,138);path.lineTo(47,138);path.lineTo(76,42);path.closeSubpath()
g=QLinearGradient(127,43,158,219)
for t,c in [(0,'#ffffff'),(.46,'#d4f9ff'),(.51,'#47dafd'),(1,'#3580ff')]:g.setColorAt(t,QColor(c))
p.fillPath(path,g)
p.setBrush(QColor('#101d4c'));p.drawRoundedRect(106,127,24,22,4,4)
p.setBrush(QColor('#ffffff'));p.drawRoundedRect(106,134,24,8,2,2);p.drawRoundedRect(114,126,8,24,2,2)
for x,y in [(141,155),(157,150)]:p.drawEllipse(x-5,y-5,10,10)
p.setPen(QPen(QColor('#559fcbff'),2));p.setBrush(Qt.BrushStyle.NoBrush);p.drawRoundedRect(5,5,246,246,58,58);p.end()
sizes=[16,20,24,32,40,48,64,96,128,256];head=struct.pack('<HHH',0,1,len(sizes));data=b''
for sz in sizes:
 a=im.scaledToWidth(sz,Qt.TransformationMode.SmoothTransformation);b=QByteArray();buf=QBuffer(b);buf.open(QIODevice.OpenModeFlag.WriteOnly);a.save(buf,'PNG');buf.close()
 head+=struct.pack('<BBBBHHII',sz%256,sz%256,0,0,1,32,len(b),6+16*len(sizes)+len(data));data+=bytes(b)
(out/'ProjectPS5.ico').write_bytes(head+data);a.save(str(out/'ProjectPS5.png'))
