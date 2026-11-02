// OpcionesArbol — Árbol › Opciones: profundidad, formato, tamaños y fechas, exclusiones; el último archivo guardado.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

PaginaOpciones {
    readonly property var a: studio.arbol
    QQC2.SpinBox { Layout.minimumWidth: Kirigami.Units.gridUnit * 7; Kirigami.FormData.label: "Profundidad:"; from: 1; to: 50; value: a.profundidad; onValueModified: a.profundidad = value; Accessible.name: "Profundidad" }
    QQC2.ComboBox { Kirigami.FormData.label: "Formato:"; model: a.formatos; currentIndex: a.formatos.indexOf(a.formato); onActivated: a.formato = currentText; Accessible.name: "Formato" }
    QQC2.CheckBox { Kirigami.FormData.label: "Metadatos:"; text: "Tamaños y fechas (txt y md)"; checked: a.conMeta; onToggled: a.conMeta = checked }
    QQC2.TextField { Kirigami.FormData.label: "Excluir carpetas:"; Layout.fillWidth: true; text: a.excluirCarpetas; placeholderText: ".git, node_modules, _site"; onEditingFinished: a.excluirCarpetas = text; Accessible.name: "Excluir carpetas" }
    QQC2.TextField { Kirigami.FormData.label: "Excluir archivos:"; Layout.fillWidth: true; text: a.excluirArchivos; placeholderText: "*.log, *.aux"; onEditingFinished: a.excluirArchivos = text; Accessible.name: "Excluir archivos" }
    QQC2.Label { Kirigami.FormData.label: "Último guardado:"; visible: a.ultimoArchivo !== ""; text: a.ultimoArchivo; elide: Text.ElideMiddle; Layout.fillWidth: true; color: Kirigami.Theme.disabledTextColor }
}
