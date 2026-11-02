// OpcionesDetectar — Detectar hardlinks › Opciones: el mínimo de enlaces y el resumen; generar el reporte de auditoría.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

PaginaOpciones {
    readonly property var h: studio.hardlinks
    conAplicar: false
    QQC2.SpinBox { Layout.minimumWidth: Kirigami.Units.gridUnit * 7; Kirigami.FormData.label: "Mínimo de enlaces:"; from: 2; to: 1000; value: h.minimo; onValueModified: h.minimo = value; Accessible.name: "Mínimo de enlaces" }
    QQC2.Label { Kirigami.FormData.label: "Última detección:"; visible: h.resumenDeteccion !== ""; text: h.resumenDeteccion; wrapMode: Text.WordWrap; Layout.fillWidth: true; color: Kirigami.Theme.disabledTextColor }
    BotonAccion { Kirigami.FormData.label: "Reporte:"; accion: studio.acciones.accion("herr.reporte") }
    QQC2.Label { Kirigami.FormData.label: "Exportar:"; text: "Ctrl+E: CSV o JSON, con el esquema del detector de terminal"; wrapMode: Text.WordWrap; Layout.fillWidth: true; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor }
}
