// SeleccionExtension — Extensiones › Selección: la extensión elegida en la tabla y sus cifras.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Item {
    readonly property var s: studio.extensiones.seleccion
    Kirigami.FormLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing
        visible: s.extension !== undefined
        QQC2.Label { Kirigami.FormData.label: "Extensión:"; text: s.extension || ""; font.family: Kirigami.Theme.fixedWidthFont.family }
        QQC2.Label { Kirigami.FormData.label: "Archivos:"; text: s.cantidad || "" }
        QQC2.Label { Kirigami.FormData.label: "Tamaño:"; text: s.tamano || "" }
        QQC2.Label { Kirigami.FormData.label: "Proporción:"; text: s.porcentaje || "" }
    }
    Kirigami.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 2
        visible: s.extension === undefined
        text: "Selecciona una extensión en la tabla"
        icon.name: "office-chart-bar"
    }
}
