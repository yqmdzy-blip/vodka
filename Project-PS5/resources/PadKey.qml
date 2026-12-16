import QtQuick
Rectangle {
 id:k
 property string letter:"A"
 property int diameter:38
 width:letter.length===1?diameter:diameter*1.55;height:diameter;radius:letter.length===1?diameter/2:diameter*.29
 color:"#e5111620"
 border.width:2
 border.color:({"A":"#82e147","B":"#ff6058","X":"#56baff","Y":"#ffd73d"})[letter]||"#e0e4eb"
 Text {anchors.centerIn:parent;text:k.letter;color:k.border.color;font.family:"Segoe UI";font.weight:Font.Bold;font.pixelSize:k.diameter*.64}
}
