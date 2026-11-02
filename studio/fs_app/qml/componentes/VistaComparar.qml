// VistaComparar — dos carpetas lado a lado (FreeFileSync, Meld): A es la carpeta de análisis, B la que se elige; cada
// ruta relativa en su fila con lo que hay a cada lado y su estado (solo en A, solo en B, distinto, igual, el mismo
// inodo). Por tamaño y fecha, o por contenido (SHA-256). Filtros por estado con su recuento.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: raiz
    property var laboratorio
    readonly property var cuenta: laboratorio.cuentaComparacion
    readonly property var estados: [["", "Todo"], ["solo_a", "Solo en A"], ["solo_b", "Solo en B"], ["distinto", "Distintos"], ["igual", "Iguales"], ["mismo", "Mismo inodo"]]
    spacing: 0

    function color(estado) {
        return estado === "solo_a" ? Kirigami.Theme.neutralTextColor : estado === "solo_b" ? Kirigami.Theme.activeTextColor
             : estado === "distinto" ? Kirigami.Theme.negativeTextColor : estado === "mismo" ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.disabledTextColor
    }
    function texto(estado) { return { solo_a: "solo en A", solo_b: "solo en B", distinto: "distinto", igual: "igual", mismo: "mismo inodo" }[estado] || estado }

    QQC2.ToolBar {
        Layout.fillWidth: true
        GridLayout {
            anchors.fill: parent
            columns: 4
            QQC2.Label { text: "A"; font.bold: true; Layout.leftMargin: Kirigami.Units.smallSpacing }
            QQC2.Label { text: studio.espacio.carpetaCorta; elide: Text.ElideMiddle; Layout.fillWidth: true; color: Kirigami.Theme.disabledTextColor }
            QQC2.CheckBox { id: contenido; text: "Por contenido (SHA-256)" }
            QQC2.Button { text: "Comparar"; icon.name: "document-compare"; Layout.rowSpan: 2; onClicked: raiz.laboratorio.comparar(campoB.texto, contenido.checked) }
            QQC2.Label { text: "B"; font.bold: true; Layout.leftMargin: Kirigami.Units.smallSpacing }
            CampoRuta { id: campoB; Layout.fillWidth: true; Layout.columnSpan: 2; carpeta: true; titulo: "Elegir la carpeta B"; texto: raiz.laboratorio.carpetaB; carpetaInicial: studio.espacio.carpeta; onAceptada: t => raiz.laboratorio.comparar(t, contenido.checked) }
        }
    }
    Flow {
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.smallSpacing
        spacing: Kirigami.Units.smallSpacing
        visible: raiz.cuenta.hay === true
        Repeater {
            model: raiz.estados
            delegate: QQC2.ToolButton {
                required property var modelData
                checkable: true
                checked: (raiz.cuenta.filtro || "") === modelData[0]
                text: modelData[1] + (modelData[0] ? " " + (raiz.cuenta[modelData[0]] || 0) : "")
                onClicked: raiz.laboratorio.filtrarComparacion(modelData[0])
            }
        }
    }
    RowLayout {
        Layout.fillWidth: true
        visible: raiz.cuenta.hay === true
        spacing: 0
        Kirigami.ListSectionHeader { Layout.fillWidth: true; Layout.preferredWidth: 1; text: "A · " + studio.espacio.nombreCarpeta }
        Kirigami.ListSectionHeader { Layout.preferredWidth: Kirigami.Units.gridUnit * 7; text: "Estado" }
        Kirigami.ListSectionHeader { Layout.fillWidth: true; Layout.preferredWidth: 1; text: "B · " + raiz.laboratorio.carpetaB.split("/").pop() }
    }
    ListView {
        id: lista
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        model: raiz.laboratorio.comparacion
        QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
        Accessible.name: "Comparación de las dos carpetas"
        delegate: QQC2.ItemDelegate {
            id: fila
            required property string rel
            required property string estado
            required property string tipo
            required property string textoA
            required property string textoB
            required property int profundidad
            width: ListView.view.width
            Accessible.name: rel + ": " + raiz.texto(estado)
            TapHandler { acceptedButtons: Qt.RightButton; onTapped: menuRuta.abrirEn(studio.espacio.carpeta + "/" + fila.rel, fila.tipo === "carpeta") }
            contentItem: RowLayout {
                spacing: 0
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredWidth: 1
                    opacity: fila.estado === "solo_b" ? 0.25 : 1
                    Item { Layout.preferredWidth: fila.profundidad * Kirigami.Units.gridUnit * 0.8 }
                    Kirigami.Icon { source: fila.tipo === "carpeta" ? "folder" : fila.tipo === "enlace" ? "emblem-symbolic-link" : "text-x-generic"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                    QQC2.Label { text: fila.rel.split("/").pop(); elide: Text.ElideMiddle; Layout.fillWidth: true }
                    QQC2.Label { text: fila.textoA; font.family: Kirigami.Theme.fixedWidthFont.family; color: Kirigami.Theme.disabledTextColor }
                }
                QQC2.Label { text: raiz.texto(fila.estado); color: raiz.color(fila.estado); horizontalAlignment: Text.AlignHCenter; Layout.preferredWidth: Kirigami.Units.gridUnit * 7; font.bold: fila.estado !== "igual" }
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredWidth: 1
                    opacity: fila.estado === "solo_a" ? 0.25 : 1
                    Item { Layout.preferredWidth: fila.profundidad * Kirigami.Units.gridUnit * 0.8 }
                    Kirigami.Icon { source: fila.tipo === "carpeta" ? "folder" : fila.tipo === "enlace" ? "emblem-symbolic-link" : "text-x-generic"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                    QQC2.Label { text: fila.rel.split("/").pop(); elide: Text.ElideMiddle; Layout.fillWidth: true }
                    QQC2.Label { text: fila.textoB; font.family: Kirigami.Theme.fixedWidthFont.family; color: Kirigami.Theme.disabledTextColor }
                }
            }
        }
        Kirigami.PlaceholderMessage { anchors.centerIn: parent; visible: lista.count === 0; text: raiz.cuenta.hay ? "Nada con ese estado" : "Elija la carpeta B y compare"; icon.name: "document-compare" }
    }
    MenuRuta { id: menuRuta }
}
