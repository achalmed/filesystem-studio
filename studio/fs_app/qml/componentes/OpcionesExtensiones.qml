// OpcionesExtensiones — Extensiones › Opciones: exclusiones y el resumen del último escaneo.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

PaginaOpciones {
    readonly property var e: studio.extensiones
    conAplicar: false
    QQC2.TextField { Kirigami.FormData.label: "Excluir carpetas:"; Layout.fillWidth: true; text: e.excluirCarpetas; placeholderText: ".git, node_modules"; onEditingFinished: e.excluirCarpetas = text; Accessible.name: "Excluir carpetas" }
    QQC2.Label { Kirigami.FormData.label: "Último escaneo:"; visible: e.resumen !== ""; text: e.resumen; wrapMode: Text.WordWrap; Layout.fillWidth: true; color: Kirigami.Theme.disabledTextColor }
    QQC2.Label { Kirigami.FormData.label: "Exportar:"; text: "Ctrl+E: CSV, Markdown o Excel (Excel pide python3-openpyxl)"; wrapMode: Text.WordWrap; Layout.fillWidth: true; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor }
}
