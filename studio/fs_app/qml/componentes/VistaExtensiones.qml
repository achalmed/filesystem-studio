// VistaExtensiones — qué tipos de archivo ocupan la carpeta: las doce extensiones que más pesan en barras (Grafico de
// gui-comun, MB), las categorías con su parte del total y la tabla completa (archivos y bytes por extensión), que se
// exporta a CSV.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

QQC2.SplitView {
    id: raiz
    property var laboratorio
    readonly property ColoresCategoria colores: ColoresCategoria {}
    orientation: Qt.Horizontal

    ColumnLayout {
        QQC2.SplitView.fillWidth: true
        spacing: 0
        Grafico {
            Layout.fillWidth: true
            Layout.fillHeight: true
            barras: raiz.laboratorio.barrasExtensiones.categorias ? raiz.laboratorio.barrasExtensiones : null
            yMinimo: 0
            yMaximo: raiz.laboratorio.barrasExtensiones.maximo || 1
            etiquetaY: "MB"
            anotacion: "las doce extensiones que más ocupan"
            mensajeVacio: "Analice la carpeta (F5)"
            nombreAccesible: "Espacio por extensión"
        }
        Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Por categoría" }
        Repeater {
            model: raiz.laboratorio.categorias
            delegate: RowLayout {
                required property string categoria
                required property string nombre
                required property string texto
                required property real fraccion
                Layout.fillWidth: true
                Layout.leftMargin: Kirigami.Units.largeSpacing
                Layout.rightMargin: Kirigami.Units.largeSpacing
                QQC2.Label { text: nombre; Layout.preferredWidth: Kirigami.Units.gridUnit * 7 }
                Item {
                    Layout.fillWidth: true
                    implicitHeight: Kirigami.Units.gridUnit * 0.7
                    Rectangle { anchors.fill: parent; radius: 2; color: Qt.alpha(Kirigami.Theme.textColor, 0.08) }
                    Rectangle { width: parent.width * fraccion; height: parent.height; radius: 2; color: Qt.alpha(raiz.colores.color(categoria), 0.8) }
                }
                QQC2.Label { text: texto; color: Kirigami.Theme.disabledTextColor; Layout.preferredWidth: Kirigami.Units.gridUnit * 10; horizontalAlignment: Text.AlignRight }
            }
        }
        Item { Layout.preferredHeight: Kirigami.Units.smallSpacing }
    }
    ColumnLayout {
        QQC2.SplitView.preferredWidth: Kirigami.Units.gridUnit * 26
        spacing: 0
        QQC2.ToolBar {
            Layout.fillWidth: true
            RowLayout {
                anchors.fill: parent
                QQC2.Label { text: "Todas las extensiones"; font.bold: true; Layout.fillWidth: true; Layout.leftMargin: Kirigami.Units.smallSpacing }
                QQC2.ToolButton { text: "Exportar…"; icon.name: "document-export"; display: QQC2.AbstractButton.TextBesideIcon; enabled: raiz.laboratorio.hayAnalisis; onClicked: guardar.abrir("", raiz.laboratorio.rutaSugeridaExtensiones().split("/").pop()) }
            }
        }
        TablaDatos {
            Layout.fillWidth: true
            Layout.fillHeight: true
            modelo: raiz.laboratorio.extensiones
            mensajeVacio: "Sin analizar"
            columnas: [{ ancho: 0, minimo: 6, mono: true }, { ancho: 7, secundaria: true }, { ancho: 4.5, alinear: "derecha" }, { ancho: 5, alinear: "derecha", mono: true }, { ancho: 4, alinear: "derecha", secundaria: true }]
        }
    }
    GuardarComo {
        id: guardar
        titulo: "Exportar las extensiones"
        filtros: ["CSV (*.csv)", "Markdown (*.md)", "Excel (*.xlsx)"]
        sufijo: "csv"
        carpetaInicial: raiz.laboratorio.rutaSugeridaExtensiones().split("/").slice(0, -1).join("/")
        onElegido: ruta => { const e = raiz.laboratorio.exportarExtensiones(ruta); if (e) studio.espacio.aviso(e, "error") }
    }
}
