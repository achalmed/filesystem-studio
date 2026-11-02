// SeleccionReporte — Reportes › Selección: el reporte elegido y, si es Markdown o texto, su contenido.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: pagina
    readonly property var r: studio.reportes
    readonly property int fila: r.filaActual
    readonly property var d: r.datos(fila)
    readonly property string contenido: fila >= 0 ? r.contenido(fila) : ""
    spacing: 0
    Kirigami.PlaceholderMessage { Layout.fillWidth: true; Layout.fillHeight: true; Layout.margins: Kirigami.Units.largeSpacing; visible: pagina.fila < 0; text: "Selecciona un reporte"; explanation: "Intro lo abre con el sistema; Ctrl+E convierte un reporte Markdown a HTML o PDF."; icon.name: "view-list-details" }
    Kirigami.FormLayout {
        visible: pagina.fila >= 0
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.largeSpacing
        QQC2.Label { Kirigami.FormData.label: "Fecha:"; text: pagina.d.cuando || "" }
        QQC2.Label { Kirigami.FormData.label: "Herramienta:"; text: pagina.d.modulo || "" }
        QQC2.Label { Kirigami.FormData.label: "Descripción:"; visible: (pagina.d.descripcion || "") !== ""; text: pagina.d.descripcion || ""; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        QQC2.Label { Kirigami.FormData.label: "Archivo:"; text: pagina.d.ruta || ""; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true; color: pagina.d.existe ? Kirigami.Theme.textColor : Kirigami.Theme.negativeTextColor }
    }
    Kirigami.Separator { visible: pagina.fila >= 0; Layout.fillWidth: true }
    QQC2.ScrollView {
        visible: pagina.fila >= 0
        Layout.fillWidth: true
        Layout.fillHeight: true
        Kirigami.Theme.colorSet: Kirigami.Theme.View
        Kirigami.Theme.inherit: false
        QQC2.TextArea {
            readOnly: true
            text: pagina.contenido
            textFormat: pagina.fila >= 0 && pagina.r.esMarkdown(pagina.fila) ? TextEdit.MarkdownText : TextEdit.PlainText
            wrapMode: TextEdit.Wrap
            selectByMouse: true
            background: null
            placeholderText: pagina.d.existe ? "Este reporte no se muestra aquí (ábrelo con Intro)" : "El archivo ya no existe"
            Accessible.name: "Contenido del reporte"
        }
    }
    RowLayout {
        visible: pagina.fila >= 0
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.largeSpacing
        Item { Layout.fillWidth: true }
        BotonAccion { accion: studio.acciones.accion("reporte.quitar"); conTexto: false }
        BotonAccion { accion: studio.acciones.accion("herr.exportar") }
        BotonAccion { accion: studio.acciones.accion("reporte.abrir") }
    }
}
