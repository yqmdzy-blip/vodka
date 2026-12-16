import QtQuick
import QtQuick.Window
import QtQuick.Dialogs
import QtMultimedia
import QtQuick.Effects
Item {
 id:root; width:1920;height:1080;focus:true
 property var ui:({page:"",txt:{},tiles:[],rows:[],game:{},profiles:[],focus:0})
 property string pg:ui.page
 property bool xboxButtons:ui.xbox!==false
 property int f:ui.focus
 property bool launching:pg==="running"||pg==="launch"||pg==="handoff"||pg==="resume"
 property bool primary:pg==="home"||pg==="detail"
 property bool list:["settings","list","menu"].indexOf(pg)>=0
 property bool running:pg!=="running"&&pg!=="sleep"&&Window.visibility!==Window.Minimized&&Window.visibility!==Window.Hidden
 property real dur:ui.reduce?.05:1
 property int selected:0
 property string previous:""
 property string current:""
 property string last:""
 property string focusName:""
 property int moveTime:245*dur
 property var menuRows:[]
 property var centerRows:[]
 property string menuTitle:""
 property int savedIndex:0
 property int tab:ui.tab||0
 property int nextTab:tab
 property real fs:ui.large?1.17:1
 property string accent: ["#277ae5","#1e9a74","#cc3547","#7d54cb","#ee8b25"][ui.avatar||0]
 function tr(k){return ui.txt[k]||k}
 function finishEntry(ok){if(entry.visible){entry.visible=false;root.forceActiveFocus();bridge.reply(edit.text,ok)}}
 function toggle(){if(player.playbackState===MediaPlayer.PlayingState)player.pause();else player.play()}
 function update(d){
  let old=pg,idx=f,oldTab=tab
  if(d.page==="home" && d.focus>=0)selected=d.focus
  if(d.page==="detail")selected=Math.max(0,d.tiles.findIndex(x=>x.name===d.game.name))
  if(d.page==="home" || d.page==="detail" || d.page==="launch"||d.page==="resume"){
   let g=d.tiles[selected]||{}
   let wall=(d.page==="launch"||d.page==="resume"?d.game.wall:g.wall)||""
   if(wall!==current){previous=current;current=wall;cross.restart()}
   if(focusName!==g.name){focusName=g.name||"";fadeTitle.restart()}
  }
  if(["settings","list","menu"].indexOf(d.page)>=0){
   if(menuTitle!==d.title||old!==d.page){slide.restart()}
   menuRows=d.rows;menuTitle=d.title;savedIndex=d.focus
  }
  if(d.page==="center")centerRows=d.rows
  ui=d
  if(old!==pg){
   last=old
   if(pg==="boot"){if(ui.fast){boot.opacity=0;Qt.callLater(function(){bridge.done("boot")})}else bootSeq.restart()}
   if(pg==="login"||pg==="launch"||pg==="handoff"||pg==="resume"||pg==="shutdown"){
    phase.interval=({"login":720,"launch":780,"handoff":580,"resume":580,"shutdown":2100})[pg]*dur
    phase.name=pg;phase.restart()
   }
   if(old==="movie"&&pg!=="movie"){player.stop();player.source=""}
   if(pg==="movie"){player.source=ui.media;player.play()}
  }
 }
 Timer {id:phase;property string name;onTriggered:bridge.done(name)}
 Connections {
  target:bridge
  function onChanged(data){root.update(JSON.parse(data))}
  function onMsg(m){banner.text=m;notice.restart()}
  function onInput(label,value){entryLabel.text=label;edit.text=value;entry.visible=true;edit.forceActiveFocus();edit.selectAll()}
  function onBrowse(kind){if(kind==="folder")folder.open();else file.open()}
 }
 FileDialog {id:file;nameFilters:["Windows (*.exe)"];onAccepted:bridge.reply(selectedFile,true);onRejected:bridge.reply("",false)}
 FolderDialog {id:folder;onAccepted:bridge.reply(selectedFolder,true);onRejected:bridge.reply("",false)}
 Item {id:base;width:1920;height:1080;anchors.centerIn:parent;scale:Math.min(root.width/1920,root.height/1080)
  Sky {id:sky;anchors.fill:parent;running:root.running&&(!root.primary||root.current===""||wall.opacity<1)&&!ui.reduce;gathering:pg==="shutdown";visible:pg!=="running"}
  Item {id:back;layer.enabled:pg==="center";layer.effect:MultiEffect{blurEnabled:true;blur:.32;blurMax:32} anchors.fill:parent;opacity:root.primary||pg==="running"||pg==="launch"||pg==="handoff"||pg==="resume"||pg==="center"?1:0
   Behavior on opacity{Motion{duration:460*dur}}
   Image {anchors.fill:parent;source:previous;sourceSize.width:2560;opacity:1-wall.opacity;fillMode:Image.PreserveAspectCrop}
   Image {id:wall;anchors.fill:parent;source:current;sourceSize.width:2560;fillMode:Image.PreserveAspectCrop;scale:launching?1.068:1;Behavior on scale{Motion{duration:1250*dur}}}
   NumberAnimation {id:cross;target:wall;property:"opacity";from:0;to:1;duration:460*dur;easing.type:Easing.InOutSine}
   Item {anchors.fill:parent;opacity:root.primary?1:0;Behavior on opacity{Motion{duration:680*dur}}
    Repeater{model:["edge","top","shade"];Image{anchors.fill:parent;source:assets+"Particles/"+modelData+".png";opacity:root.current?(index===0?.84:index===1?.93:1):.4}}
   }
  }
  Item {id:area;anchors.fill:parent;scale:1-(ui.safe||0)/100
  Rectangle {anchors.fill:parent;opacity:root.primary&&current?1:0;Behavior on opacity{Motion{duration:330*dur}}
   gradient:Gradient{GradientStop{position:0;color:"#18070d19"}GradientStop{position:.44;color:"#09080a11"}GradientStop{position:.77;color:"#4231222a"}GradientStop{position:1;color:"#5e070513"}}
  }
  Rectangle {anchors.fill:parent;opacity:pg==="detail"?.93:0;gradient:Gradient{orientation:Gradient.Horizontal;GradientStop{position:0;color:"#ce020616"}GradientStop{position:.46;color:"#80051118"}GradientStop{position:1;color:"transparent"}} Behavior on opacity{Motion{duration:360*dur}}}
  Item {id:landing;anchors.fill:parent;opacity:root.primary?1:0;visible:opacity>.001;enabled:root.primary
   scale:launching?1.048:pg==="login"?.94:1
   Behavior on scale{Motion{duration:720*dur}}
   Behavior on opacity{NumberAnimation{duration:335*dur;easing.type:Easing.InOutSine}}
   Item {id:top;enabled:pg==="home";anchors.fill:parent;y:0;opacity:pg==="detail"?0:1;Behavior on opacity{Motion{duration:320*dur}}
    Repeater {model:5
     Item {
      required property int index
      x:[94,Math.max(290,gamesLabel.implicitWidth+160),1310,1414,1518][index];y:28;width:index<2?260:68;height:68
      property bool sel:pg==="home"&&f===index-5
      Rectangle{anchors.centerIn:parent;width:66;height:66;radius:33;color:"#36ffffff";visible:index>=2&&parent.sel}
      Label {anchors.verticalCenter:parent.verticalCenter;visible:index<2;text:index===0?tr("游戏"):tr("媒体");font.pixelSize:38*fs;width:index===0?190:510;opacity:parent.sel||tab===index?1:.59;font.weight:tab===index?Font.DemiBold:Font.Light}
      Label {anchors.centerIn:parent;visible:index===2||index===3;text:index===2?"\ue721":"\ue713";font.family:"Segoe MDL2 Assets";font.pixelSize:32}
      Rectangle{visible:index===4;anchors.centerIn:parent;width:37;height:37;radius:20;color:accent
       Label{anchors.centerIn:parent;text:"\ue77b";font.family:"Segoe MDL2 Assets";font.pixelSize:25}}
      Image{anchors.centerIn:parent;width:37;height:37;visible:index===4&&!!ui.userPhoto;source:index===4?ui.userPhoto||"":"";fillMode:Image.PreserveAspectCrop}
      Label{visible:parent.sel&&index>1;anchors.horizontalCenter:parent.horizontalCenter;y:71;text:index===2?tr("搜索"):index===3?tr("设置"):ui.user||"";font.pixelSize:23}
      MouseArea{anchors.fill:parent;onClicked:bridge.click(index-5)}
     }
    }
    PadKey{visible:root.xboxButtons;letter:"LB";diameter:31;x:26;y:46} PadKey{visible:root.xboxButtons;letter:"RB";diameter:31;x:Math.max(290,gamesLabel.implicitWidth+160)+mediaWidth.implicitWidth+32;y:46} Label{id:mediaWidth;visible:false;text:tr("媒体");font.pixelSize:38*fs} Label{id:gamesLabel;visible:false;text:tr("游戏");font.pixelSize:38*fs}
    Label{x:1614;y:25;width:212;height:72;horizontalAlignment:Text.AlignRight;verticalAlignment:Text.AlignVCenter;text:ui.clock||"";font.pixelSize:38}
   }
   Item {id:strip;width:1920;height:215;y:(selected===0?122:116)-(pg==="detail"?92:0);opacity:pg==="detail"?0:1;enabled:pg==="home"
    Behavior on y{Motion{duration:350*dur}} Behavior on opacity{Motion{duration:270*dur}}
    Repeater {model:ui.tiles.length
     Item {id:tile;required property int index
      property var gameInfo:ui.tiles[index]||{}
      property bool chosen:index===selected
      x:168+(index-selected)*112+(index>selected?72:0)
      width:chosen?174:104;height:width;y:1
      Behavior on x{Motion{duration:moveTime}}
      Behavior on width{Motion{duration:moveTime}}
      opacity:x<25?.42:x>1750?.38:1
      Behavior on opacity{NumberAnimation{duration:170*dur}}
      scale:chosen?1:.984;Behavior on scale{Motion{duration:285*dur}}
      Rectangle {anchors.fill:parent;radius:width*.115;color:"#ae292d36";border.color:"#22ffffff";border.width:1}
      Rectangle {anchors.fill:parent;radius:width*.115;gradient:Gradient{GradientStop{position:0;color:"#59646b"}GradientStop{position:1;color:"#20242a"}} visible:!tile.gameInfo.cover}
      Label {anchors.centerIn:parent;width:parent.width*.86;horizontalAlignment:Text.AlignHCenter;visible:!tile.gameInfo.cover;text:tile.gameInfo.icon||tile.gameInfo.name||"";font.family:tile.gameInfo.icon?"Segoe MDL2 Assets":"SST Medium";font.pixelSize:tile.gameInfo.icon?tile.width*.39:21;wrapMode:Text.WordWrap;maximumLineCount:3}
      Image {id:art;anchors.fill:parent;visible:false;source:tile.gameInfo.cover||"";fillMode:Image.PreserveAspectCrop;sourceSize.width:360;layer.enabled:true}
      Rectangle{id:mask;anchors.fill:parent;radius:width*.115;visible:false;layer.enabled:true}
      MultiEffect{anchors.fill:parent;visible:art.status===Image.Ready;source:art;maskEnabled:true;maskSource:mask}
      MouseArea{anchors.fill:parent;onClicked:bridge.click(index)}
     }
    }
    Rectangle {id:ring;x:162;y:-5;width:186;height:186;radius:26;color:"transparent";border.width:3;border.color:"#f0fafcff";opacity:f>=0?1:0;Behavior on opacity{Motion{duration:180*dur}}
     SequentialAnimation on border.color {running:root.running&&pg==="home"&&!ui.reduce;loops:Animation.Infinite;ColorAnimation{to:"#93bbd2ec";duration:1250}ColorAnimation{to:"white";duration:1250}}
    }
    Label{id:nameLabel;x:358;y:111;height:61;width:1160;text:focusName;font.pixelSize:31*fs}
    NumberAnimation{id:fadeTitle;target:nameLabel;property:"opacity";from:0;to:1;duration:370*dur}
   }
   Item {id:hero;anchors.fill:parent;property bool show:!tab&&selected>0&&selected<ui.tiles.length-1
    property bool detail:pg==="detail"
    property bool gta:ui.game.id==="gta"
    property bool branded:gta&&!!ui.game.logo
    visible:opacity>.001;enabled:show;opacity:show?1:0;Behavior on opacity{Motion{duration:340*dur}}
    Item {id:detailTop;opacity:hero.detail?1:0; x:96;y:hero.detail?52:6
     Behavior on y{Motion{duration:330*dur}} Behavior on opacity{Motion{duration:330*dur}}
     Image {source:ui.game.cover||"";width:82;height:82;fillMode:Image.PreserveAspectCrop}
     Label{x:112;height:82;width:1400;text:ui.game.name||"";font.pixelSize:31;font.family:"SST Light"}
    }
    Item {id:identity;x:hero.detail?172:143;y:hero.detail?408:536;width:980;height:330
     Behavior on x{Motion{duration:330*dur}} Behavior on y{Motion{duration:420*dur}}
     Image {id:gameLogo;visible:hero.branded;source:ui.game.logo||"";width:hero.detail?202:268;height:width*.774;fillMode:Image.PreserveAspectFit;mipmap:true;Behavior on width{Motion{duration:390*dur}}}
     Label{visible:!hero.branded;y:53;width:1370;height:122;style:Text.Raised;styleColor:"#bd000000";font.family:"SST Medium";font.pixelSize:69;text:ui.game.name||""}
     Label{y:hero.branded?220:184;width:1090;height:50;opacity:hero.detail?0:1;Behavior on opacity{Motion{duration:180*dur}}
      text:ui.tagline||ui.publisher||tr(ui.installed?"已安装":"未安装");font.pixelSize:31*fs;color:"#ffffff";style:Text.Raised;styleColor:"#88000000"}
     Label{y:191;width:888;height:216;verticalAlignment:Text.AlignTop;opacity:hero.detail?1:0;text:ui.about||tr(ui.installed?"已安装":"未安装");wrapMode:Text.Wrap;fontSizeMode:Text.FixedSize;maximumLineCount:5;font.pixelSize:ui.lang&&ui.lang.indexOf("zh")===0?29:26;lineHeight:1.16;color:"#f7f8ff";style:Text.Raised;styleColor:"#6b010305";Behavior on opacity{Motion{duration:320*dur}}}
    }
    Item {x:hero.detail?172:176;y:hero.detail?834:849;Behavior on y{Motion{duration:340*dur}}
     Repeater{model:2
      Rectangle {required property int index;x:index?352:0;width:index?78:324;height:78;radius:40;property bool sel:pg==="detail"&&f===index
       color:sel?"#f3f4f7":"#99303339";scale:sel?1.018:1;Behavior on scale{Motion{duration:160*dur}} Behavior on color{ColorAnimation{duration:155*dur}}
       Rectangle {anchors.fill:parent;anchors.margins:-6;radius:49;visible:parent.sel;border.color:"#f1f4ff";border.width:2.5;color:"transparent"}
       Label{anchors.centerIn:parent;text:index?"•••":ui.play||"";font.pixelSize:index?24:29*fs;font.family:ui.lang&&ui.lang.indexOf("zh")===0?"Microsoft YaHei UI":"SST Medium";font.weight:Font.Medium;color:parent.sel?"#15181d":"#fafbff"}
       MouseArea{anchors.fill:parent;onClicked:{if(pg==="home")bridge.click(selected);bridge.click(index)}}
      }
     }
    }
    Rectangle {id:gameInfo;x:hero.detail?1380:1446;y:hero.detail?553:518;width:hero.detail?368:337;height:hero.detail?341:408;radius:17;color:"#ca0a0d14"
     Behavior on x{Motion{duration:370*dur}} Behavior on y{Motion{duration:350*dur}} Behavior on width{Motion{duration:320*dur}} Behavior on height{Motion{duration:340*dur}}
     Item {anchors.fill:parent;visible:!hero.detail
      Image {width:parent.width;height:parent.width;source:ui.game.cover||"";fillMode:Image.PreserveAspectCrop;visible:!!ui.game.cover}
      Label {visible:!ui.game.cover;x:20;y:95;width:parent.width-40;height:120;text:ui.game.name||"";wrapMode:Text.Wrap;font.pixelSize:35}
      Rectangle{y:parent.width-124;width:parent.width;height:127;gradient:Gradient{GradientStop{position:0;color:"transparent"}GradientStop{position:1;color:"#eb090b12"}}}
      Label{x:20;y:parent.width-59;width:parent.width-42;height:48;text:tr(ui.installed?"已安装":"未安装")+(ui.fav?"    ★":"");font.pixelSize:24}
      Label{x:20;y:parent.height-66;width:parent.width-38;height:48;text:tr("游玩时间")+"    "+ui.duration;font.pixelSize:24}
      MouseArea{anchors.fill:parent;onClicked:bridge.click(selected)}
     }
     Column{x:27;y:23;width:parent.width-54;spacing:13;visible:hero.detail
      Label{width:parent.width;text:ui.publisher||ui.game.name||"";font.family:"SST Medium";font.pixelSize:25}
      Label{width:parent.width;text:tr(ui.installed?"已安装":"未安装")+(ui.fav?"     ★":"");font.pixelSize:23;color:"#d0d4df"}
      Rectangle{width:parent.width;height:1;color:"#47ffffff"}
      Label{width:parent.width;text:tr("游玩时间");color:"#d0d4df";font.pixelSize:22}
      Label{width:parent.width;text:ui.duration||"";font.pixelSize:30}
      Label{width:parent.width;text:tr("上次游玩");color:"#d0d4df";font.pixelSize:22}
      Label{width:parent.width;text:ui.history||"—";font.pixelSize:25}
     }
    }
   }

   Item {x:180;y:pg==="home"?528:760;width:1740;height:500;visible:!tab&&selected===0;Behavior on y{Motion{duration:440*dur}}
    Repeater {model:5
     Rectangle {required property int index;x:[0,536,1072,536,1072][index];y:[0,0,0,178,178][index];width:502;height:[330,149,149,310,310][index];radius:23;color:"#cb191e28";border.width:1;border.color:"#14ffffff"
      Label{x:25;y:18;width:455;height:36;font.pixelSize:24*fs;text:[tr("存储空间"),tr("周边设备"),tr("通知"),tr("上次游玩"),tr("媒体库")][index]}
      Label{x:25;y:72;width:449;height:55;font.pixelSize:index?25:44;text:[ui.space+"  "+tr("可用空间"),ui.pad,ui.notice,ui.history,tr("截图")][index]||""}
      Rectangle{x:25;y:192;width:450;height:11;radius:6;color:"#334657";visible:index===0;Rectangle{height:11;width:450*(ui.used||0)/100;radius:6;color:"#8bdac9"}}
      Label{x:25;y:234;visible:index===0;text:"E:    "+ui.used+"%";font.pixelSize:30}
      Image{visible:index>2;x:25;y:146;width:450;height:140;source:index===3?ui.game.wall||"":ui.latest||"";fillMode:Image.PreserveAspectCrop}
      Label{visible:index===4&&!ui.latest;x:25;y:187;width:425;text:tr("无可用截图");font.pixelSize:24;color:"#adb2c0"}
      MouseArea{anchors.fill:parent;onClicked:bridge.key(["storage","pads","inbox","recent","captures"][index])}
     }
    }
   }
   Label{x:165;y:693;width:1350;height:140;visible:tab===1||selected===ui.tiles.length-1;text:focusName;font.pixelSize:72}
  }

  Item {id:login;anchors.fill:parent;opacity:pg==="profile"||pg==="welcome"?1:0;visible:opacity>.001;enabled:opacity>.9;Behavior on opacity{Motion{duration:650*dur}}
   Item {anchors.fill:parent;visible:pg==="welcome"
    Label {y:427;width:1920;height:80;horizontalAlignment:Text.AlignHCenter;font.pixelSize:48; text:tr("欢迎回来")}
    Label {y:534;width:1920;horizontalAlignment:Text.AlignHCenter;font.pixelSize:30;text:tr("按下控制器上的确认键")}
    PadKey {y:632;anchors.horizontalCenter:parent.horizontalCenter;diameter:76;letter:root.xboxButtons?"A":"×"
     SequentialAnimation on opacity {loops:Animation.Infinite;running:root.running&&pg==="welcome";NumberAnimation{to:.44;duration:1200}NumberAnimation{to:1;duration:1200}}}
    MouseArea{anchors.fill:parent;onClicked:bridge.key("ok")}
   }
   Item {anchors.fill:parent;visible:pg==="profile"||pg==="login";scale:pg==="login"?1.37:1;Behavior on scale{Motion{duration:670*dur}}
    Label{y:216;width:1920;horizontalAlignment:Text.AlignHCenter;text:tr("谁在使用这个控制器？");font.pixelSize:48}
    Repeater{model:ui.profiles.length+1
     Item{required property int index;property bool plus:index===ui.profiles.length
      x:823+364*(plus?-1-(f===ui.profiles.length?-1:f):index-(f===ui.profiles.length?-1:f));y:416;width:274;height:274;scale:index===f?1:.76;opacity:index===f?1:.68
      Behavior on x{Motion{duration:moveTime}}Behavior on scale{Motion{duration:moveTime}}
      Rectangle{anchors.fill:parent;radius:140;gradient:Gradient{GradientStop{position:0;color:plus?"#626979":accent}GradientStop{position:1;color:plus?"#2b3037":"#171c41"}}}
      Rectangle{anchors.fill:parent;anchors.margins:-10;radius:150;color:"transparent";visible:index===f;border.color:"white";border.width:3}
      Image{id:profileImage;anchors.fill:parent;source:!plus&&ui.profilePhotos?ui.profilePhotos[index]||"":"";fillMode:Image.PreserveAspectCrop;visible:false;layer.enabled:true}
      Rectangle{id:profileMask;anchors.fill:parent;radius:140;visible:false;layer.enabled:true}
      MultiEffect{anchors.fill:parent;visible:profileImage.status===Image.Ready;source:profileImage;maskEnabled:true;maskSource:profileMask}
      Label{visible:profileImage.status!==Image.Ready;anchors.centerIn:parent;text:plus?"\ue710":"\ue77b";font.family:"Segoe MDL2 Assets";font.pixelSize:132}
      Label{y:316;width:400;x:-63;horizontalAlignment:Text.AlignHCenter;text:plus?tr("添加用户"):ui.profiles[index]||"";font.pixelSize:36}
      MouseArea{anchors.fill:parent;onClicked:bridge.click(index)}
     }
    }
   }
  }
  Item{id:menus;anchors.fill:parent;visible:opacity>.001;opacity:root.list?1:0;enabled:root.list;Behavior on opacity{Motion{duration:290*dur}}
   Rectangle{anchors.fill:parent;color:ui.contrast?"#fe000000":"#bb020408"}
   Item {id:panel;anchors.fill:parent;property bool compact:pg==="menu";property real rowH:compact?86:82
    property int limit:compact?8:9
    property real inset:pg==="settings"?490:compact?511:302
    Behavior on inset{Motion{duration:260*dur}}
    ParallelAnimation{id:slide
     Motion{target:panel;property:"scale";from:pg==="menu"?.93:.974;to:1;duration:295*dur}
     NumberAnimation{target:panel;property:"opacity";from:.32;to:1;duration:230*dur}
    }
    Label{x:panel.compact?350:152;y:panel.compact?101:62;height:90;width:panel.compact?1220:1510;text:menuTitle;font.pixelSize:panel.compact?46:51;horizontalAlignment:panel.compact?Text.AlignHCenter:Text.AlignLeft}
    Item{x:panel.inset;y:213;width:1920-2*panel.inset;height:panel.limit*panel.rowH+14;clip:true
     Item {id:scroll;width:parent.width;height:menuRows.length*panel.rowH
      y:7-Math.min(Math.max(0,savedIndex-4),Math.max(0,menuRows.length-panel.limit))*panel.rowH
      Behavior on y{Motion{duration:moveTime}}
      Rectangle{x:4;y:savedIndex*panel.rowH;width:parent.width-8;height:panel.rowH-3;color:ui.contrast?"#644180bf":"#23ccdfff";radius:8;border.width:3;border.color:"#e8f3ffff";visible:menuRows.length>0
       Behavior on y{Motion{duration:154*dur}}}
      Repeater{model:menuRows.length
       Item {id:option;required property int index;property var row:menuRows[index]||{};y:index*panel.rowH;width:scroll.width;height:panel.rowH
        Rectangle{height:1;width:parent.width-24;x:12;y:parent.height-2;color:"#20ffffff"}
        Label{visible:!!option.row.icon;x:30;height:parent.height;text:option.row.icon||"";font.family:"Segoe MDL2 Assets";font.pixelSize:34}
        Label{x:option.row.icon?99:36;width:parent.width*(option.row.value?.55:1)-x-26;height:parent.height;text:option.row.label||"";font.pixelSize:31*fs;horizontalAlignment:panel.compact?Text.AlignHCenter:Text.AlignLeft}
        Label{x:parent.width*.55;width:parent.width*.45-38;height:parent.height;horizontalAlignment:Text.AlignRight;text:option.row.value||"";font.pixelSize:28*fs;color:"#d3dce8"}
        MouseArea{anchors.fill:parent;onClicked:bridge.click(index)}
       }
      }
     }
    }
    Rectangle {x:1920-panel.inset+18;y:220+panel.limit*panel.rowH*(Math.max(0,Math.min(savedIndex-4,menuRows.length-panel.limit))/Math.max(1,menuRows.length));height:panel.limit*panel.rowH*panel.limit/Math.max(1,menuRows.length);width:4;radius:2;color:"#d1dddddd";visible:menuRows.length>panel.limit;Behavior on y{Motion{duration:moveTime}}}
   }
   Row{x:152;y:990;spacing:15;visible:ui.edited>0
    PadKey{letter:root.xboxButtons?"X":"□";MouseArea{anchors.fill:parent;onClicked:bridge.key("save")}}
    Label{height:38;text:tr("保存更改")+"  ("+ui.edited+")";font.pixelSize:25;MouseArea{anchors.fill:parent;onClicked:bridge.key("save")}}
   }
  }
  Item{id:cc;anchors.fill:parent;opacity:pg==="center"?1:0;visible:opacity>.001;enabled:pg==="center"
   Behavior on opacity{Motion{duration:300*dur}}
   Rectangle{anchors.fill:parent;gradient:Gradient{GradientStop{position:0;color:"#48000309"}GradientStop{position:.44;color:"#05030407"}GradientStop{position:.89;color:"#f9010307"}GradientStop{position:1;color:"#ff02040a"}}}
   Label{x:1570;y:32;width:262;height:62;horizontalAlignment:Text.AlignRight;text:ui.clock||"";font.pixelSize:39}
   Item {y:pg==="center"?0:310;width:1920;height:1080;Behavior on y{Motion{duration:380*dur}}
    Repeater {model:4
     Rectangle {id:activity;required property int index
      property bool sel:pg==="center"&&(f===index+10||(f<10&&index===0))
      x:84+index*376+(index>(f<10?0:f-10)?73:0);width:sel?436:360;height:sel?524:402;y:890-height;radius:18;color:"#f0191b21";clip:true
      Behavior on height{Motion{duration:moveTime}}Behavior on width{Motion{duration:moveTime}}Behavior on x{Motion{duration:moveTime}}
      Image{anchors.fill:parent;source:[ui.game.wall||"",ui.game.cover||"","",ui.latest||""][activity.index];fillMode:Image.PreserveAspectCrop;opacity:activity.index===1?.58:1}
      Rectangle{anchors.fill:parent;gradient:Gradient{GradientStop{position:0;color:"#11000000"}GradientStop{position:.5;color:"#24000000"}GradientStop{position:1;color:"#ff020307"}}}
      Label{x:20;y:23;font.family:"Segoe MDL2 Assets";text:["\ue7fc","\ue8ab","\ue950","\ue91b"][index];font.pixelSize:36}
      Label{x:24;y:114;visible:index>1;width:parent.width-48;wrapMode:Text.Wrap;maximumLineCount:3;text:index===2?ui.space+"   "+tr("可用空间"):ui.latest?"":tr("无可用截图");font.pixelSize:29}
      Label{x:24;y:parent.height-113;width:parent.width-48;color:"#cbcbd1";text:[tr("上次游玩"),tr("游玩时间"),tr("存储空间"),tr("媒体库")][index];font.pixelSize:22}
      Label{x:24;y:parent.height-76;width:parent.width-48;text:[ui.game.name,ui.duration,"E:   "+ui.used+"%",tr("截图")][index]||"";font.pixelSize:31;font.weight:Font.Medium}
      Rectangle{anchors.fill:parent;radius:18;color:"transparent";border.width:sel?3:0;border.color:"#cfe4f2ff"}
      MouseArea{anchors.fill:parent;onClicked:bridge.click(10+index)}
     }
    }
    Rectangle{x:348+Math.min(f,9)*124;y:967;width:92;height:88;radius:25;color:"#36ffffff";visible:f<10;Behavior on x{Motion{duration:160*dur}}}
    Repeater {model:centerRows.length
     Item {required property int index;x:344+index*124;y:960;width:100;height:100;scale:index===f?1.21:1;Behavior on scale{Motion{duration:175*dur}}
      Label{anchors.centerIn:parent;font.family:"Segoe MDL2 Assets";font.pixelSize:36;text:centerRows[index].icon;color:index===f?"white":"#c2c3c6"}
      Label{visible:index===f;width:335;x:-118;y:-28;text:centerRows[index].label;horizontalAlignment:Text.AlignHCenter;font.pixelSize:19}
      Rectangle{visible:index===2&&ui.notice!==tr("暂无通知");x:69;y:20;width:11;height:11;radius:6;color:"#409eff"}
      MouseArea{anchors.fill:parent;onClicked:bridge.click(index)}
     }
    }
   }
  }

  }
  Item {
   id:launchLayer;anchors.fill:parent;visible:opacity>.001;opacity:launching?1:0
   Behavior on opacity {NumberAnimation{duration:launching?380*dur:240*dur;easing.type:Easing.InOutSine}}
   Rectangle {anchors.fill:parent;gradient:Gradient {
    GradientStop{position:0;color:"#0d010415"} GradientStop{position:.55;color:"#09010309"} GradientStop{position:1;color:"#ad030413"}
   }}
   Rectangle {anchors.fill:parent;gradient:Gradient{orientation:Gradient.Horizontal;GradientStop{position:0;color:"#9e05081c"}GradientStop{position:.66;color:"transparent"}}}
   Item {id:launchIdentity;x:151;y:launching?590:680;width:625;height:335
    Behavior on y{Motion{duration:950*dur}}
    scale:launching?1:.90;transformOrigin:Item.BottomLeft;Behavior on scale{Motion{duration:920*dur}}
    Image {id:launchLogo;visible:!!ui.game.logo;source:ui.game.logo||"";width:392;height:312;fillMode:Image.PreserveAspectFit;mipmap:true}
    Label {visible:!ui.game.logo;y:158;width:1280;height:113;wrapMode:Text.Wrap;font.family:"SST Medium";font.pixelSize:71;text:ui.game.name||""}
    Label {visible:!ui.game.logo;y:275;width:870;height:50;opacity:.8;font.pixelSize:25;text:ui.publisher||""}
   }
   Item {x:146;y:944;width:500;height:60;visible:!ui.reduce
    Repeater {model:16
     Rectangle {required property int index;property real cycle:0
      width:2+index%3;height:width;radius:3;color:index%3===0?"#ffe5bd":"#e6f8ff"
      x:index*23+cycle*54;y:16+Math.cos(index*3)*7-cycle*23;opacity:.74*Math.sin(Math.PI*cycle)
      SequentialAnimation on cycle {running:root.running&&launching&&!ui.reduce;loops:Animation.Infinite
       PauseAnimation{duration:index*56} NumberAnimation{from:0;to:1;duration:1540+index*41;easing.type:Easing.InOutSine}
      }
     }
    }
   }
  }
  Rectangle {id:boot;anchors.fill:parent;color:"black";visible:opacity>.001;opacity:1
   Item {id:mark;width:238;height:209;anchors.centerIn:parent;opacity:0
    Repeater{model:3
     Rectangle{width:175;height:98;radius:49;rotation:-36+index*60;anchors.centerIn:parent;border.width:9;border.color:"white";color:"transparent"}
    }
   }
   SequentialAnimation{id:bootSeq
    PauseAnimation{duration:440*dur}
    ParallelAnimation{
     NumberAnimation{target:mark;property:"opacity";from:0;to:1;duration:750*dur}
     Motion{target:mark;property:"scale";from:.84;to:1;duration:1600*dur}
    }
    NumberAnimation{target:mark;property:"opacity";to:0;duration:645*dur}
    NumberAnimation{target:boot;property:"opacity";to:0;duration:ui.fast?90:1240*dur;easing.type:Easing.InOutSine}
    ScriptAction{script:bridge.done("boot")}
   }
   MouseArea{anchors.fill:parent;onClicked:bridge.done("boot")}
  }
  Connections{target:root;function onPgChanged(){if(pg!=="boot"&&pg!==""){bootSeq.stop();boot.opacity=0}}}
  Item {anchors.fill:parent;visible:pg==="picture"||pg==="movie"
   Rectangle{anchors.fill:parent;color:"black"}
   Image{anchors.fill:parent;fillMode:Image.PreserveAspectFit;source:pg==="picture"?ui.media:""}
   VideoOutput{id:video;anchors.fill:parent}
   MediaPlayer{id:player;videoOutput:video;audioOutput:AudioOutput{volume:.65} onErrorOccurred:function(error,str){banner.text=str;notice.restart()}}
   Label{visible:pg==="movie"&&(!player.hasVideo||!player.playing);anchors.centerIn:parent;text:ui.title||"";font.pixelSize:40}
   MouseArea{anchors.fill:parent;onClicked:root.toggle()}
  }
  Rectangle {anchors.fill:parent;color:"black";opacity:pg==="sleep"?1:0;Behavior on opacity{NumberAnimation{duration:340*dur}} visible:opacity>.001;MouseArea{anchors.fill:parent;onClicked:bridge.key("ok")}}
  Rectangle {id:entry;anchors.fill:parent;visible:false;color:"#e506080d"
   Label{id:entryLabel;x:460;y:356;width:1000;font.pixelSize:44}
   Rectangle{x:460;y:466;width:1000;height:104;radius:14;color:"#27ffffff";border.width:2;border.color:"white"
    TextInput{id:edit;anchors.fill:parent;anchors.margins:20;color:"white";font.pixelSize:36;verticalAlignment:TextInput.AlignVCenter;clip:true
     onAccepted:{entry.visible=false;root.forceActiveFocus();bridge.reply(text,true)}
     Keys.onEscapePressed:{entry.visible=false;root.forceActiveFocus();bridge.reply("",false)}
    }
   }
   Row{x:460;y:620;spacing:16
    PadKey{letter:root.xboxButtons?"A":"×";MouseArea{anchors.fill:parent;onClicked:root.finishEntry(true)}}
    Label{height:38;text:tr("确认")+"      ";MouseArea{anchors.fill:parent;onClicked:root.finishEntry(true)}}
    PadKey{letter:root.xboxButtons?"B":"○";MouseArea{anchors.fill:parent;onClicked:root.finishEntry(false)}}
    Label{height:38;text:tr("返回");MouseArea{anchors.fill:parent;onClicked:root.finishEntry(false)}}
   }
  }
  Rectangle{color:"#ac080b13";height:58;width:padBar.width+42;x:padBar.x-21;y:981;radius:29;visible:padBar.visible}
  Row {id:padBar;anchors.right:parent.right;anchors.rightMargin:100;y:991;spacing:13
   visible:!entry.visible&&["home","detail","settings","list","menu","profile","movie","picture"].indexOf(pg)>=0
   PadKey{visible:pg==="home";letter:root.xboxButtons?"Y":"△";MouseArea{anchors.fill:parent;onClicked:bridge.key("search")}}
   Label{visible:pg==="home";height:38;text:tr("搜索")+"    ";font.pixelSize:24;MouseArea{anchors.fill:parent;onClicked:bridge.key("search")}}
   PadKey{letter:root.xboxButtons?"A":"×";MouseArea{anchors.fill:parent;onClicked:bridge.key("ok")}}
   Label{height:38;text:tr("确认")+"    ";font.pixelSize:24;MouseArea{anchors.fill:parent;onClicked:bridge.key("ok")}}
   PadKey{letter:root.xboxButtons?"B":"○";MouseArea{anchors.fill:parent;onClicked:bridge.key("back")}}
   Label{height:38;text:tr("返回");font.pixelSize:24;MouseArea{anchors.fill:parent;onClicked:bridge.key("back")}}
  }
  Rectangle {x:1300;y:notice.running?58:-190;width:560;height:143;radius:21;color:"#f31b1d24";Behavior on y{Motion{duration:350*dur}}
   Label{id:banner;anchors.fill:parent;anchors.margins:22;wrapMode:Text.Wrap;maximumLineCount:3;font.pixelSize:24}
   Timer{id:notice;interval:3800}
  }
  Rectangle{anchors.fill:parent;color:"black";opacity:1-(ui.bright||100)/100}
 }
}





