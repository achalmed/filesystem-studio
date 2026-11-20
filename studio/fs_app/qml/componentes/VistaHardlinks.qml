// VistaHardlinks — los hardlinks de la carpeta, vista propia (rediseño del 2026-11-18; antes compartía «Enlaces» con los
// simbólicos): los conjuntos de nombres de un mismo inodo (la detección de siempre, con su reporte de auditoría y su
// exportación CSV/JSON), con lo que ya comparten y, para crear más, «Enlazar copias de un nombre…», que lleva a la
// operación en seis pasos (aquí no se escribe nada).
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: raiz
    property var laboratorio
    property var hardlinks: studio.hardlinks
    signal enlazar()
    spacing: 0

    QQC2.ToolBar {
        Layout.fillWidth: true
        RowLayout {
            anchors.fill: parent
            QQC2.Label { text: "Conjuntos con"; color: Kirigami.Theme.disabledTextColor; Layout.leftMargin: Kirigami.Units.largeSpacing }
            QQC2.SpinBox { from: 2; to: 99; value: raiz.hardlinks.minimo; onValueModified: raiz.hardlinks.minimo = value; Accessible.name: "Nombres mínimos por conjunto" }
            QQC2.Label { text: "nombres o más"; color: Kirigami.Theme.disabledTextColor }
            BotonPrincipal { text: "Detectar"; icon.name: "edit-find"; Layout.leftMargin: Kirigami.Units.smallSpacing; onClicked: raiz.hardlinks.detectar() }
            Item { Layout.fillWidth: true }
            QQC2.ToolButton { text: "Reporte de auditoría"; icon.name: "view-list-text"; display: QQC2.AbstractButton.TextBesideIcon; enabled: raiz.hardlinks.hayDeteccion; onClicked: raiz.hardlinks.generarReporte() }
            QQC2.ToolButton { text: "Exportar…"; icon.name: "document-export"; display: QQC2.AbstractButton.TextBesideIcon; enabled: raiz.hardlinks.hayDeteccion; onClicked: exportar.abrir("", raiz.hardlinks.rutaSugeridaDeteccion("csv").split("/").pop()) }
            QQC2.ToolSeparator {}
            QQC2.ToolButton {
                text: "Enlazar copias de un nombre…"; icon.name: "insert-link"; display: QQC2.AbstractButton.TextBesideIcon; onClicked: raiz.enlazar()
                QQC2.ToolTip.text: "Convierte en hardlinks las copias idénticas de un archivo (p. ej. _metadata.yml), en seis pasos con su plan"
                QQC2.ToolTip.visible: hovered
                QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
            }
        }
    }
    // lo que ya comparten los hardlinks de la carpeta y el resumen de la detección, en una línea tenue
    QQC2.Label {
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.rightMargin: Kirigami.Units.largeSpacing
        Layout.topMargin: Kirigami.Units.largeSpacing
        Layout.bottomMargin: Kirigami.Units.smallSpacing
        visible: text !== ""
        wrapMode: Text.WordWrap
        font.weight: Font.DemiBold
        text: [raiz.laboratorio.cifras.hayAhorro ? raiz.laboratorio.cifras.ahorro + " compartidos por hardlinks en la carpeta" : "",
               raiz.hardlinks.resumenDeteccion].filter(t => t).join(" · ")
    }
    ArbolDatos {
        id: arbolHl
        Layout.fillWidth: true
        Layout.fillHeight: true
        modelo: raiz.hardlinks.deteccion
        expandirAlCargar: 1                       // 2026-11-19: los conjuntos abiertos, con sus nombres a la vista
        mensajeVacio: "Detecte los hardlinks de la carpeta"
        iconoVacio: "link"
        columnas: [{ ancho: 0, minimo: 12, conIcono: true }, { ancho: 6, mono: true, secundaria: true }, { ancho: 3.5, alinear: "derecha" }, { ancho: 5, alinear: "derecha", mono: true }, { ancho: 5, alinear: "derecha", mono: true, semantica: true }]
        onFilaActualCambiada: fila => raiz.hardlinks.seleccionarDeteccion(arbolHl.indiceDe(fila))
        onActivada: indice => { raiz.hardlinks.seleccionarDeteccion(indice); if (raiz.hardlinks.rutaSeleccionada) studio.espacio.abrirDolphin(raiz.hardlinks.rutaSeleccionada) }
    }
    GuardarComo {
        id: exportar
        titulo: "Exportar los hardlinks"
        filtros: ["CSV (*.csv)", "JSON (*.json)"]
        carpetaInicial: raiz.hardlinks.rutaSugeridaDeteccion("csv").split("/").slice(0, -1).join("/")
        onElegido: ruta => raiz.hardlinks.exportarDeteccion(ruta, ruta.endsWith(".json") ? "json" : "csv")
    }
}
