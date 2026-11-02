// VistaTexto — el centro de la herramienta Árbol: el documento generado por `tree`, monoespaciado y de solo lectura.
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

QQC2.Control {
    id: raiz
    property string texto: ""
    property string mensajeVacio: ""
    property string iconoVacio: "view-list-tree"
    property alias modelo: nada.modelo                     // sin filtro: la barra lo deshabilita
    QtObject { id: nada; property var modelo: null }
    padding: 0
    Kirigami.Theme.colorSet: Kirigami.Theme.View
    Kirigami.Theme.inherit: false
    background: Rectangle { color: Kirigami.Theme.backgroundColor }
    contentItem: QQC2.ScrollView {
        QQC2.TextArea {
            readOnly: true
            text: raiz.texto
            font: Kirigami.Theme.fixedWidthFont
            wrapMode: TextEdit.NoWrap
            selectByMouse: true
            background: null
            leftPadding: Kirigami.Units.largeSpacing
            topPadding: Kirigami.Units.largeSpacing
            Accessible.name: "Árbol generado"
        }
    }
    Kirigami.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 4
        visible: raiz.texto === "" && raiz.mensajeVacio !== ""
        text: raiz.mensajeVacio
        icon.name: raiz.iconoVacio
    }
}
