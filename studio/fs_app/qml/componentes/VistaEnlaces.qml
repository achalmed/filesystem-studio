// VistaEnlaces — los enlaces de la carpeta: arriba, los conjuntos de hardlinks (un inodo con varios nombres; la detección
// de siempre, con su reporte de auditoría y su exportación CSV/JSON); abajo, los enlaces simbólicos con su destino,
// marcando los rotos y los que salen de la carpeta.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

QQC2.SplitView {
    id: raiz
    property var laboratorio
    property var hardlinks: studio.hardlinks
    orientation: Qt.Vertical

    ColumnLayout {
        QQC2.SplitView.fillHeight: true
        spacing: 0
        QQC2.ToolBar {
            Layout.fillWidth: true
            RowLayout {
                anchors.fill: parent
                Kirigami.Heading { level: 4; text: "Hardlinks"; Layout.leftMargin: Kirigami.Units.smallSpacing }
                QQC2.Label { text: "con"; color: Kirigami.Theme.disabledTextColor }
                QQC2.SpinBox { from: 2; to: 99; value: raiz.hardlinks.minimo; onValueModified: raiz.hardlinks.minimo = value; Accessible.name: "Enlaces mínimos" }
                QQC2.Label { text: "nombres o más"; color: Kirigami.Theme.disabledTextColor }
                QQC2.Button { text: "Detectar"; icon.name: "edit-find"; onClicked: raiz.hardlinks.detectar() }
                Item { Layout.fillWidth: true }
                QQC2.ToolButton { text: "Reporte de auditoría"; icon.name: "text-markdown"; display: QQC2.AbstractButton.TextBesideIcon; enabled: raiz.hardlinks.hayDeteccion; onClicked: raiz.hardlinks.generarReporte() }
                QQC2.ToolButton { text: "Exportar…"; icon.name: "document-export"; display: QQC2.AbstractButton.TextBesideIcon; enabled: raiz.hardlinks.hayDeteccion; onClicked: exportar.abrir("", raiz.hardlinks.rutaSugeridaDeteccion("csv").split("/").pop()) }
            }
        }
        QQC2.Label { visible: text !== ""; text: raiz.hardlinks.resumenDeteccion; color: Kirigami.Theme.disabledTextColor; Layout.margins: Kirigami.Units.smallSpacing; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        ArbolDatos {
            id: arbolHl
            Layout.fillWidth: true
            Layout.fillHeight: true
            modelo: raiz.hardlinks.deteccion
            mensajeVacio: "Detecte los hardlinks de la carpeta"
            iconoVacio: "link"
            columnas: [{ ancho: 0, minimo: 12, conIcono: true }, { ancho: 6, mono: true, secundaria: true }, { ancho: 3.5, alinear: "derecha" }, { ancho: 5, alinear: "derecha", mono: true }, { ancho: 5, alinear: "derecha", mono: true, semantica: true }]
            onFilaActualCambiada: fila => raiz.hardlinks.seleccionarDeteccion(arbolHl.indiceDe(fila))
            onActivada: indice => { raiz.hardlinks.seleccionarDeteccion(indice); if (raiz.hardlinks.rutaSeleccionada) studio.espacio.abrirDolphin(raiz.hardlinks.rutaSeleccionada) }
        }
    }
    ColumnLayout {
        QQC2.SplitView.preferredHeight: Kirigami.Units.gridUnit * 12
        spacing: 0
        Kirigami.ListSectionHeader {
            Layout.fillWidth: true
            text: "Enlaces simbólicos (" + raiz.laboratorio.simbolicos.filas + ")" + (raiz.laboratorio.cifras.rotos ? " · " + raiz.laboratorio.cifras.rotos + " rotos" : "")
        }
        ListView {
            id: lista
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            model: raiz.laboratorio.simbolicos
            QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
            Accessible.name: "Enlaces simbólicos"
            delegate: QQC2.ItemDelegate {
                id: fila
                required property string ruta
                required property string rel
                required property string destino
                required property bool roto
                required property bool fuera
                width: ListView.view.width
                onDoubleClicked: studio.espacio.abrirDolphin(ruta)
                TapHandler { acceptedButtons: Qt.RightButton; onTapped: menuRuta.abrirEn(fila.ruta, false) }
                Accessible.name: rel + " apunta a " + destino + (roto ? ", roto" : "")
                contentItem: RowLayout {
                    Kirigami.Icon { source: fila.roto ? "emblem-error" : "emblem-symbolic-link"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                    QQC2.Label { text: fila.rel; elide: Text.ElideMiddle; Layout.fillWidth: true }
                    QQC2.Label { text: "→ " + fila.destino; font.family: Kirigami.Theme.fixedWidthFont.family; elide: Text.ElideMiddle; Layout.maximumWidth: Kirigami.Units.gridUnit * 20; color: fila.roto ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.disabledTextColor }
                    QQC2.Label { visible: fila.roto || fila.fuera; text: fila.roto ? "roto" : "fuera de la carpeta"; color: fila.roto ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.neutralTextColor; font: Kirigami.Theme.smallFont }
                }
            }
            Kirigami.PlaceholderMessage { anchors.centerIn: parent; visible: lista.count === 0; text: raiz.laboratorio.hayAnalisis ? "Sin enlaces simbólicos" : "Analice la carpeta (F5)"; icon.name: "emblem-symbolic-link" }
        }
    }
    MenuRuta { id: menuRuta }
    GuardarComo {
        id: exportar
        titulo: "Exportar los hardlinks"
        filtros: ["CSV (*.csv)", "JSON (*.json)"]
        carpetaInicial: raiz.hardlinks.rutaSugeridaDeteccion("csv").split("/").slice(0, -1).join("/")
        onElegido: ruta => raiz.hardlinks.exportarDeteccion(ruta, ruta.endsWith(".json") ? "json" : "csv")
    }
}
