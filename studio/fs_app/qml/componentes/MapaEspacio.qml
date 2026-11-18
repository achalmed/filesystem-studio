// MapaEspacio — el mapa del espacio de una carpeta (treemap de dos niveles, como WizTree o SpaceSniffer): cada carpeta y
// archivo es un rectángulo de área proporcional a lo que ocupa; dentro de cada carpeta, los suyos. Los archivos llevan
// el color de su categoría (del tema); las carpetas, el fondo alterno con su nombre. Clic en una carpeta entra en ella;
// clic en un archivo lo elige; menú contextual: abrir, mostrar en Dolphin, usar como carpeta de análisis, copiar ruta.
// La disposición la calcula Python (`laboratorio.mapa(ancho, alto)`, algoritmo squarified).
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Item {
    id: raiz

    property var laboratorio
    property string elegido: ""
    signal elegir(string ruta, bool carpeta)
    signal menu(string ruta, bool carpeta)
    property var rects: []
    readonly property ColoresCategoria colores: ColoresCategoria {}

    clip: true
    Accessible.role: Accessible.Graphic
    Accessible.name: "Mapa del espacio de " + (laboratorio && laboratorio.nodoActual.nombre ? laboratorio.nodoActual.nombre : "la carpeta")

    function recalcular() { rects = laboratorio && width > 10 && height > 10 ? laboratorio.mapa(width, height) : [] }
    Timer { id: espera; interval: 120; onTriggered: raiz.recalcular() }
    onWidthChanged: espera.restart()
    onHeightChanged: espera.restart()
    Connections { target: raiz.laboratorio; function onActualCambiado() { raiz.recalcular() } }
    Component.onCompleted: recalcular()

    Repeater {
        model: raiz.rects
        delegate: Rectangle {
            id: celda
            required property var modelData
            readonly property bool carpeta: modelData.carpeta
            readonly property bool grande: modelData.w > Kirigami.Units.gridUnit * 3 && modelData.h > Kirigami.Units.gridUnit * 1.2
            x: modelData.x; y: modelData.y; width: modelData.w; height: modelData.h
            visible: width >= 1 && height >= 1
            // carpeta de primer nivel: el marco; subcarpeta: el color de lo que más pesa dentro, tenue
            color: carpeta ? (modelData.nivel === 1 ? Kirigami.Theme.alternateBackgroundColor : Qt.alpha(raiz.colores.color(modelData.dominante || "otros"), 0.35))
                           : Qt.alpha(raiz.colores.color(modelData.categoria), modelData.nivel === 1 ? 0.75 : 0.55)
            border.width: modelData.ruta === raiz.elegido ? 2 : 1
            border.color: modelData.ruta === raiz.elegido ? Kirigami.Theme.highlightColor : Kirigami.Theme.backgroundColor
            z: modelData.nivel
            QQC2.Label {
                visible: celda.grande && (celda.carpeta || celda.modelData.nivel === 1 || celda.height > Kirigami.Units.gridUnit * 2)
                anchors { left: parent.left; right: parent.right; top: parent.top; leftMargin: Kirigami.Units.smallSpacing; rightMargin: Kirigami.Units.smallSpacing }
                text: celda.modelData.nombre + (celda.carpeta || celda.height > Kirigami.Units.gridUnit * 2 ? "  " + celda.modelData.texto : "")
                elide: Text.ElideRight
                font: celda.carpeta ? Kirigami.Theme.defaultFont : Kirigami.Theme.smallFont
                color: Kirigami.Theme.textColor
            }
            HoverHandler { id: encima }
            QQC2.ToolTip.visible: encima.hovered
            QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
            QQC2.ToolTip.text: modelData.nombre + " · " + modelData.texto + (carpeta ? " · carpeta (clic: entrar)" : "")
            TapHandler { onTapped: raiz.elegir(celda.modelData.ruta, celda.carpeta && !celda.modelData.resto) }
            TapHandler { acceptedButtons: Qt.RightButton; onTapped: raiz.menu(celda.modelData.ruta, celda.carpeta) }
        }
    }
    Kirigami.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 4
        visible: raiz.rects.length === 0
        text: raiz.laboratorio && raiz.laboratorio.hayAnalisis ? "Carpeta vacía" : "Analice la carpeta (F5) para ver cómo se reparte su espacio"
        icon.name: "office-chart-pie"
    }
}
