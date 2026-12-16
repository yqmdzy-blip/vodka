import QtQuick
import QtQuick.Particles
Item {
 id: sky
 property bool running:true
 property bool gathering:false
 property real speed:1
 property real drift:0
 property real pressure: gathering?0:1
 Behavior on pressure { NumberAnimation {duration:1600;easing.type:Easing.InOutCubic} }
 Rectangle {anchors.fill:parent;gradient:Gradient{GradientStop{position:0;color:"#080b13"} GradientStop{position:.75;color:"#132136"} GradientStop{position:1;color:"#03060c"}}}
 SequentialAnimation on drift {running:sky.running;loops:Animation.Infinite;NumberAnimation{to:1;duration:13500;easing.type:Easing.InOutSine}NumberAnimation{to:0;duration:13500;easing.type:Easing.InOutSine}}
 Image {source:assets+"Particles/haze.png";width:2380;height:1500;x:-130+sky.drift*290;y:-670+sky.drift*90;opacity:.86}
 Image {source:assets+"Particles/silk.png";width:2500;height:870;x:-370+sky.drift*200;y:260-sky.drift*128;rotation:sky.drift*8-4;opacity:.67}
 Image {source:assets+"Particles/silk.png";width:2550;height:730;x:-320-sky.drift*270;y:245+sky.drift*90;rotation:4-sky.drift*10;opacity:.38;mirror:true}
 Item { anchors.fill:parent;scale:sky.pressure;opacity:sky.pressure
 Repeater {
  model:3
  delegate:Item {id:layerItem; required property int index;anchors.fill:parent
   ParticleSystem {id:ps;anchors.fill:parent;running:sky.running}
   ImageParticle {system:ps;source:assets+"Particles/"+layerItem.index+".png";color:layerItem.index===1?"#fff9ec":"#ffdfa0";colorVariation:.07;alpha:[.87,.68,.13][layerItem.index];alphaVariation:.14;entryEffect:ImageParticle.Fade}
   Emitter {system:ps;x:-220;y:-80;width:2230;height:1450;startTime:9500;emitRate:[110,34,6][layerItem.index];lifeSpan:[9600,7800,6200][layerItem.index];lifeSpanVariation:2000
    size:[8,14,26][layerItem.index];sizeVariation:[6,11,18][layerItem.index];endSize:[1,3,12][layerItem.index]
    velocity:AngleDirection {angle:-55;angleVariation:56;magnitude:[12,30,58][layerItem.index];magnitudeVariation:9}
    acceleration:PointDirection{xVariation:2.4;yVariation:1.4}
   }
   Wander {system:ps;anchors.fill:parent;xVariance:5;yVariance:6;pace:1;affectedParameter:Wander.Velocity}
  }
 }}
 Rectangle{anchors.fill:parent;color:"black";opacity:1-sky.pressure}
}


