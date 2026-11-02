// OpcionesCrear — Crear hardlinks › Opciones: el nombre exacto (o «Elegir archivo…»), las exclusiones, la simulación y
// el resumen del plan. F5 busca duplicados por SHA-256 (solo lee); Ctrl+Intro enlaza tras confirmar.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

PaginaOpciones {
    readonly property var h: studio.hardlinks
    CampoRuta {
        Kirigami.FormData.label: "Nombre exacto:"
        Layout.fillWidth: true
        carpeta: false
        texto: h.nombre
        marcador: "p. ej. _metadata.yml (sin ruta)"
        titulo: "Elegir archivo de referencia"
        nombreAccesible: "Nombre exacto del archivo"
        onTextoChanged: if (texto !== h.nombre && texto.indexOf("/") < 0) h.nombre = texto
        onAceptada: t => { if (t.indexOf("/") >= 0) h.elegirArchivo(t); else h.nombre = t }
    }
    QQC2.TextField { Kirigami.FormData.label: "Excluir carpetas:"; Layout.fillWidth: true; text: h.exclusiones; onEditingFinished: h.exclusiones = text; Accessible.name: "Excluir carpetas" }
    QQC2.CheckBox { Kirigami.FormData.label: "Simulación:"; text: "Aplicar solo simula (nada se escribe)"; checked: h.simulacion; onToggled: h.simulacion = checked }
    QQC2.Label { Kirigami.FormData.label: "Plan:"; visible: h.resumenPlan !== ""; text: h.resumenPlan; wrapMode: Text.WordWrap; Layout.fillWidth: true; color: Kirigami.Theme.disabledTextColor }
    QQC2.Label { Kirigami.FormData.label: ""; text: "Enlace atómico del creador de terminal (script_hardlinks-creator): renombra, enlaza y solo entonces borra; si falla, restaura."; wrapMode: Text.WordWrap; Layout.fillWidth: true; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor }
}
