import QtQuick
Text {
 color:"#f3f5fa";font.family:/[\u3400-\u9fff]/.test(text)?"Microsoft YaHei UI Light":"SST Light"
 font.pixelSize:28;verticalAlignment:Text.AlignVCenter;elide:Text.ElideRight
 fontSizeMode:Text.HorizontalFit;minimumPixelSize:16;renderType:Text.QtRendering
}
