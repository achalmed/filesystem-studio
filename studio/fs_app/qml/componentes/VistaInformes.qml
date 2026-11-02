// VistaInformes — lo que queda escrito: el informe de auditoría de la carpeta (tamaños, tipos, duplicados, enlaces) en
// Markdown, la estructura de la carpeta (script_proyect_tree: vista previa y guardar estructura.txt) y los reportes
// anteriores (abrirlos, mostrarlos en Dolphin, quitarlos de la lista).
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

QQC2.SplitView {
    id: raiz
    property var laboratorio
    property string viendo: "auditoria"           // auditoria · estructura · reporte
    property int fila: -1
    orientation: Qt.Horizontal

    ColumnLayout {
        QQC2.SplitView.preferredWidth: Kirigami.Units.gridUnit * 22
        spacing: 0
        Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Generar" }
        QQC2.ItemDelegate {
            Layout.fillWidth: true; text: "Informe de auditoría de la carpeta"; icon.name: "text-markdown"; highlighted: raiz.viendo === "auditoria"
            onClicked: { raiz.viendo = "auditoria"; raiz.laboratorio.generarInforme() }
        }
        QQC2.ItemDelegate {
            Layout.fillWidth: true; text: "Estructura de la carpeta (árbol)"; icon.name: "view-list-tree"; highlighted: raiz.viendo === "estructura"
            onClicked: { raiz.viendo = "estructura"; studio.arbol.ejecutar() }
        }
        Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Reportes anteriores" }
        ListView {
            id: lista
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            model: studio.reportes.modelo
            QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
            Accessible.name: "Reportes anteriores"
            delegate: QQC2.ItemDelegate {
                id: rep
                required property int index
                readonly property var d: studio.reportes.datos(studio.reportes.modelo.filaOrigen(index))
                width: ListView.view.width
                highlighted: raiz.viendo === "reporte" && raiz.fila === index
                onClicked: { raiz.fila = index; studio.reportes.fijarFila(index); raiz.viendo = "reporte" }
                Accessible.name: (d.nombre || "") + ", " + (d.cuando || "")
                contentItem: ColumnLayout {
                    spacing: 0
                    QQC2.Label { text: rep.d.nombre || ""; elide: Text.ElideMiddle; Layout.fillWidth: true; opacity: rep.d.existe ? 1 : 0.5 }
                    QQC2.Label { text: (rep.d.modulo || "") + " · " + (rep.d.cuando || "") + (rep.d.existe ? "" : " · ya no existe"); color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
                }
            }
        }
    }
    ColumnLayout {
        QQC2.SplitView.fillWidth: true
        spacing: 0
        QQC2.ToolBar {
            Layout.fillWidth: true
            RowLayout {
                anchors.fill: parent
                QQC2.Label {
                    Layout.fillWidth: true; Layout.leftMargin: Kirigami.Units.smallSpacing; elide: Text.ElideMiddle; font.bold: true
                    text: raiz.viendo === "auditoria" ? (raiz.laboratorio.rutaInforme ? raiz.laboratorio.rutaInforme.split("/").pop() : "Informe de auditoría")
                        : raiz.viendo === "estructura" ? "Estructura (profundidad " + studio.arbol.profundidad + ")"
                        : (studio.reportes.datos(studio.reportes.filaActual).nombre || "")
                }
                QQC2.ToolButton { visible: raiz.viendo === "estructura"; text: "Guardar estructura.txt"; icon.name: "document-save"; display: QQC2.AbstractButton.TextBesideIcon; onClicked: studio.arbol.aplicar() }
                QQC2.ToolButton {
                    text: "Abrir"; icon.name: "document-open"; display: QQC2.AbstractButton.TextBesideIcon
                    enabled: raiz.viendo === "reporte" || (raiz.viendo === "auditoria" && raiz.laboratorio.rutaInforme !== "")
                    onClicked: raiz.viendo === "reporte" ? studio.reportes.abrir(studio.reportes.filaActual) : studio.espacio.abrir(raiz.laboratorio.rutaInforme)
                }
                QQC2.ToolButton {
                    text: "Mostrar en Dolphin"; icon.name: "system-file-manager"; display: QQC2.AbstractButton.TextBesideIcon
                    enabled: raiz.viendo === "reporte" || (raiz.viendo === "auditoria" && raiz.laboratorio.rutaInforme !== "")
                    onClicked: studio.espacio.abrirDolphin(raiz.viendo === "reporte" ? studio.reportes.datos(studio.reportes.filaActual).ruta : raiz.laboratorio.rutaInforme)
                }
                QQC2.ToolButton { visible: raiz.viendo === "reporte"; text: "Quitar de la lista"; icon.name: "list-remove"; display: QQC2.AbstractButton.TextBesideIcon; onClicked: { studio.reportes.quitar(studio.reportes.filaActual); raiz.fila = -1 } }
            }
        }
        VistaTexto {
            Layout.fillWidth: true
            Layout.fillHeight: true
            markdown: raiz.viendo !== "estructura" && (raiz.viendo === "auditoria" || studio.reportes.esMarkdown(studio.reportes.filaActual))
            texto: raiz.viendo === "auditoria" ? raiz.laboratorio.informe : raiz.viendo === "estructura" ? studio.arbol.texto : studio.reportes.contenido(studio.reportes.filaActual)
            mensajeVacio: raiz.viendo === "auditoria" ? "Analice la carpeta (F5) y genere el informe" : raiz.viendo === "estructura" ? "Genere la estructura" : "Elija un reporte"
            nombreAccesible: "Informe"
        }
    }
}
