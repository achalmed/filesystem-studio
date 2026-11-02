// OpcionesCarpetas — Carpetas en lote › Opciones: la lista de carpetas (una por línea, # comenta; importar con
// Ctrl+I), la simulación y el resumen del plan o del resultado. F5 planifica (sin tocar el disco) y Ctrl+Intro crea.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: pagina
    readonly property var c: studio.carpetas
    spacing: Kirigami.Units.smallSpacing
    RowLayout {
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.rightMargin: Kirigami.Units.largeSpacing
        Layout.topMargin: Kirigami.Units.largeSpacing
        QQC2.Label { text: "Lista de carpetas (una por línea; # comenta; a/b crea anidadas):"; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        BotonAccion { accion: studio.acciones.accion("editar.importar"); conTexto: false }
    }
    QQC2.ScrollView {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.rightMargin: Kirigami.Units.largeSpacing
        Kirigami.Theme.colorSet: Kirigami.Theme.View
        Kirigami.Theme.inherit: false
        QQC2.TextArea {
            id: lista
            text: pagina.c.lista
            placeholderText: "docs\nsrc/modulo\n# un comentario"
            font: Kirigami.Theme.fixedWidthFont
            wrapMode: TextEdit.NoWrap
            onTextChanged: if (text !== pagina.c.lista) pagina.c.lista = text
            Accessible.name: "Lista de carpetas"
        }
    }
    Kirigami.FormLayout {
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.rightMargin: Kirigami.Units.largeSpacing
        QQC2.CheckBox { Kirigami.FormData.label: "Simulación:"; text: "Aplicar solo simula (nada se escribe)"; checked: pagina.c.simulacion; onToggled: pagina.c.simulacion = checked }
        QQC2.Label { Kirigami.FormData.label: "Plan:"; visible: pagina.c.resumen !== ""; text: pagina.c.resumen; wrapMode: Text.WordWrap; Layout.fillWidth: true; color: Kirigami.Theme.disabledTextColor }
    }
    RowLayout {
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.smallSpacing
        BotonAccion { accion: studio.acciones.accion("herr.deshacer"); conTexto: false }
        BotonesHerramienta {}
    }
}
