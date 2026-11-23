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
    function nivel(estado) { return { solo_a: "neutro", solo_b: "activo", distinto: "negativo", mismo: "positivo" }[estado] || "" }

    // A y B con el mismo control (A, la carpeta de análisis, de solo lectura), y comparar como acción principal
    QQC2.ToolBar {
        Layout.fillWidth: true
        GridLayout {
            anchors.fill: parent
            columns: 4
            columnSpacing: Kirigami.Units.smallSpacing
            QQC2.Label { text: "A"; font.bold: true; Layout.leftMargin: Kirigami.Units.largeSpacing; Accessible.ignored: true }
            QQC2.TextField { text: studio.espacio.carpetaCorta; readOnly: true; Layout.fillWidth: true; Accessible.name: "Carpeta A (la de análisis)"; QQC2.ToolTip.text: "La carpeta de análisis; se cambia arriba, en la cabecera"; QQC2.ToolTip.visible: hovered; QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay }
            QQC2.CheckBox { id: contenido; text: "Por contenido (SHA-256)" }
            BotonPrincipal { text: "Comparar"; icon.name: "view-split-left-right"; Layout.rowSpan: 2; Layout.rightMargin: Kirigami.Units.smallSpacing; onClicked: raiz.laboratorio.comparar(campoB.texto, contenido.checked) }
            QQC2.Label { text: "B"; font.bold: true; Layout.leftMargin: Kirigami.Units.largeSpacing; Accessible.ignored: true }
            CampoRuta { id: campoB; Layout.fillWidth: true; Layout.columnSpan: 2; carpeta: true; titulo: "Elegir la carpeta B"; texto: raiz.laboratorio.carpetaB; carpetaInicial: studio.espacio.carpeta; onAceptada: t => raiz.laboratorio.comparar(t, contenido.checked) }
        }
    }
    // los filtros por estado, en un pozo con su recuento (gui-comun 4.2)
    SelectorSegmentado {
        Layout.margins: Kirigami.Units.smallSpacing
        Layout.leftMargin: Kirigami.Units.largeSpacing
        visible: raiz.cuenta.hay === true
        titulo: "Mostrar"
        opciones: raiz.estados.map(e => ({ clave: e[0] || "todo", texto: e[1], contador: e[0] ? (raiz.cuenta[e[0]] || 0) : undefined }))
        onElegida: clave => raiz.laboratorio.filtrarComparacion(clave === "todo" ? "" : clave)
        Binding on actual { value: raiz.cuenta.filtro || "todo" }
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
            hoverEnabled: true
            background: FondoSeleccion { elegida: fila.highlighted; sobre: fila.hovered; pulsada: fila.pressed; foco: fila.visualFocus }
            Accessible.name: rel + ": " + raiz.texto(estado)
            TapHandler { acceptedButtons: Qt.RightButton; onTapped: menuRuta.abrirEn(studio.espacio.carpeta + "/" + fila.rel, fila.tipo === "carpeta") }
            contentItem: RowLayout {
                spacing: 0
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredWidth: 1
                    opacity: fila.estado === "solo_b" ? 0.25 : 1
                    Item { Layout.preferredWidth: fila.profundidad * Kirigami.Units.gridUnit * 0.8 }
                    Kirigami.Icon { source: fila.tipo === "carpeta" ? "folder" : fila.tipo === "enlace" ? "edit-link" : "text-x-generic"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                    QQC2.Label { text: fila.rel.split("/").pop(); elide: Text.ElideMiddle; Layout.fillWidth: true }
                    QQC2.Label { text: fila.textoA; font.features: { "tnum": 1 }; color: Kirigami.Theme.disabledTextColor }
                }
                // «igual» casi no se ve (es lo normal); lo que difiere, como etiqueta de su nivel
                Item {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 7
                    implicitHeight: estadoEtiqueta.implicitHeight
                    QQC2.Label { anchors.centerIn: parent; visible: fila.estado === "igual"; text: "="; color: Kirigami.Theme.disabledTextColor; Accessible.name: "igual" }
                    EtiquetaNivel { id: estadoEtiqueta; anchors.centerIn: parent; visible: fila.estado !== "igual"; text: raiz.texto(fila.estado); nivel: raiz.nivel(fila.estado) }
                }
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredWidth: 1
                    opacity: fila.estado === "solo_a" ? 0.25 : 1
                    Item { Layout.preferredWidth: fila.profundidad * Kirigami.Units.gridUnit * 0.8 }
                    Kirigami.Icon { source: fila.tipo === "carpeta" ? "folder" : fila.tipo === "enlace" ? "edit-link" : "text-x-generic"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                    QQC2.Label { text: fila.rel.split("/").pop(); elide: Text.ElideMiddle; Layout.fillWidth: true }
                    QQC2.Label { text: fila.textoB; font.features: { "tnum": 1 }; color: Kirigami.Theme.disabledTextColor }
                }
            }
        }
        Kirigami.PlaceholderMessage { anchors.centerIn: parent; visible: lista.count === 0; text: raiz.cuenta.hay ? "Nada con ese estado" : "Elija la carpeta B y compare"; explanation: raiz.cuenta.hay ? "" : "A es la carpeta de análisis; B, la que se compara con ella, lado a lado."; icon.name: "view-split-left-right" }
    }
    MenuRuta { id: menuRuta }
}
