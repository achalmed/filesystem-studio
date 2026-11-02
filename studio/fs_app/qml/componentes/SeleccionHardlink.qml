// SeleccionHardlink — Detectar y Crear › Selección: el conjunto, el grupo o la ruta elegida en el árbol.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

QQC2.ScrollView {
    id: pagina
    readonly property var s: studio.hardlinks.seleccion
    readonly property bool hay: s.ruta !== undefined
    contentWidth: availableWidth
    QQC2.ScrollBar.horizontal.policy: QQC2.ScrollBar.AlwaysOff
    ColumnLayout {
        width: pagina.availableWidth - Kirigami.Units.largeSpacing * 2
        x: Kirigami.Units.largeSpacing
        y: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.largeSpacing
        Kirigami.PlaceholderMessage { Layout.fillWidth: true; visible: !pagina.hay; text: "Selecciona un conjunto, un grupo o una ruta en el árbol"; icon.name: "link" }
        Kirigami.FormLayout {
            Layout.fillWidth: true
            visible: pagina.hay
            QQC2.Label { Kirigami.FormData.label: "Elemento:"; text: pagina.s.valores ? pagina.s.valores[0] : ""; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true }
            QQC2.Label { Kirigami.FormData.label: "Ruta:"; text: pagina.s.ruta || ""; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true }
            QQC2.Label { Kirigami.FormData.label: "Inodo:"; visible: pagina.s.inodo !== undefined; text: String(pagina.s.inodo || ""); font.family: Kirigami.Theme.fixedWidthFont.family }
            QQC2.Label { Kirigami.FormData.label: "Enlaces:"; visible: pagina.s.enlaces !== undefined; text: String(pagina.s.enlaces || "") + (pagina.s.fuera > 0 ? " (" + pagina.s.fuera + " fuera del directorio)" : "") }
            QQC2.Label { Kirigami.FormData.label: "Tamaño:"; visible: pagina.s.tamano !== undefined; text: pagina.s.tamano || "" }
            QQC2.Label { Kirigami.FormData.label: "Ahorro:"; visible: pagina.s.ahorro !== undefined; text: pagina.s.ahorro || "" }
            QQC2.Label { Kirigami.FormData.label: "SHA-256:"; visible: pagina.s.hash !== undefined; text: pagina.s.hash || ""; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true; font.family: Kirigami.Theme.fixedWidthFont.family }
            QQC2.Label { Kirigami.FormData.label: "Fuente:"; visible: pagina.s.fuente !== undefined; text: pagina.s.fuente || ""; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true }
            QQC2.Label { Kirigami.FormData.label: "Estado:"; visible: pagina.s.valores !== undefined && pagina.s.valores.length === 2 && pagina.s.hash === undefined; text: pagina.s.valores ? pagina.s.valores[1] : "" }
        }
        ColumnLayout {
            visible: pagina.hay && pagina.s.rutas !== undefined
            Layout.fillWidth: true
            spacing: 0
            Kirigami.ListSectionHeader { text: "Rutas del conjunto"; Layout.fillWidth: true }
            Repeater {
                model: pagina.s.rutas || []
                delegate: QQC2.Label { required property string modelData; text: modelData; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true; font: Kirigami.Theme.smallFont }
            }
        }
        RowLayout {
            visible: pagina.hay
            Layout.fillWidth: true
            Item { Layout.fillWidth: true }
            BotonAccion { accion: studio.acciones.accion("archivo.copiar") }
            BotonAccion { accion: studio.acciones.accion("archivo.dolphin"); conTexto: false }
        }
    }
}
