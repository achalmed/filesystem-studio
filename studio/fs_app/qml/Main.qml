// Main.qml — Filesystem Studio (reingeniería 2026-11-02): un laboratorio de sistemas de archivos sobre
// GuiComun.VentanaBase, no una variación de Dolphin ni de Git Studio. Arriba, la carpeta de análisis, «Analizar» (F5) y
// los instrumentos (Mapa · Extensiones · Duplicados · Enlaces · Comparar · Operaciones · Informes); debajo, las cifras
// de la carpeta. El Mapa (árbol con tamaños + treemap + inspector, como Baobab y WizTree) es el protagonista; las
// escrituras van en seis pasos visibles (Operaciones). La salida, plegada (F4). Ninguna llamada al disco aquí: todo lo
// hacen los controladores de Python (studio.*). Ver docs/reingenieria.md.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtCore
import org.kde.kirigami as Kirigami
import GuiComun
import "componentes"

VentanaBase {
    id: ventana

    readonly property var espacio: studio.espacio
    readonly property var lab: studio.laboratorio
    readonly property var registro: studio.acciones
    readonly property var instrumentos: [
        { nombre: "mapa", texto: "Mapa", icono: "office-chart-pie" },
        { nombre: "extensiones", texto: "Extensiones", icono: "office-chart-bar" },
        { nombre: "duplicados", texto: "Duplicados", icono: "edit-copy" },
        { nombre: "enlaces", texto: "Enlaces", icono: "link" },
        { nombre: "comparar", texto: "Comparar", icono: "document-compare" },
        { nombre: "operaciones", texto: "Operaciones", icono: "system-run" },
        { nombre: "informes", texto: "Informes", icono: "text-markdown" }
    ]
    property string instrumento: "mapa"
    property bool mostrarSalida: false
    readonly property int indice: Math.max(0, instrumentos.findIndex(i => i.nombre === instrumento))

    title: espacio.nombreCarpeta + " — Filesystem Studio"
    width: 1360
    height: 860
    minimumWidth: 960
    acciones: registro
    tareas: studio.tareas
    consola: studio.consola
    descripcion: descripcionStudio
    autor: "Edison Achalma (@achalmed)"
    claveAjustes: "ventana"

    Settings {
        category: "laboratorio"
        property alias instrumento: ventana.instrumento
        property alias salida: ventana.mostrarSalida
    }
    onInstrumentoChanged: { for (const i of instrumentos) registro.marcar("ver.instr." + i.nombre, i.nombre === instrumento) }
    onMostrarSalidaChanged: registro.marcar("ver.salida", mostrarSalida)
    Component.onCompleted: { for (const i of instrumentos) registro.marcar("ver.instr." + i.nombre, i.nombre === instrumento); registro.marcar("ver.salida", mostrarSalida) }

    // ------------------------------------------------------------------ lo que Python pide a la interfaz
    Connections {
        target: studio.interfaz
        function onPedir(nombre, datos) {
            switch (nombre) {
            case "carpeta": selectorCarpeta.abrir(ventana.espacio.carpeta); break
            case "instrumento": ventana.instrumento = datos.nombre; if (datos.ver) vistaInformes.viendo = datos.ver; break
            case "salida": ventana.mostrarSalida = !ventana.mostrarSalida; break
            case "ejecutar": ventana.instrumento = "operaciones"; vistaOperaciones.ejecutar(); break
            case "paleta": ventana.paleta.abrir(datos.texto || ""); break
            case "unir": ventana.instrumento = "operaciones"; break
            }
        }
    }
    Connections { target: ventana.espacio; function onAviso(texto, tipo) { ventana.notificar(texto, tipo) } }
    Connections { target: ventana.lab; function onAviso(texto, tipo) { ventana.notificar(texto, tipo) } }
    Connections { target: studio.operacion; function onAviso(texto, tipo) { ventana.notificar(texto, tipo) } }
    Connections { target: studio.hardlinks; function onAviso(texto, tipo) { ventana.notificar(texto, tipo) } }
    Connections { target: studio.arbol; ignoreUnknownSignals: true; function onAviso(texto, tipo) { ventana.notificar(texto, tipo) } }

    // ------------------------------------------------------------------ cabecera: carpeta, analizar, instrumentos, cifras
    header: ColumnLayout {
        spacing: 0
        QQC2.ToolBar {
            Layout.fillWidth: true
            RowLayout {
                anchors.fill: parent
                spacing: Kirigami.Units.smallSpacing
                QQC2.ToolButton {
                    id: botonCarpeta
                    icon.name: "folder-open"
                    text: ventana.espacio.nombreCarpeta
                    display: QQC2.AbstractButton.TextBesideIcon
                    font.bold: true
                    onClicked: menuCarpeta.popup(botonCarpeta, 0, botonCarpeta.height)
                    QQC2.ToolTip.text: ventana.espacio.carpeta + " · cambiar la carpeta de análisis (Ctrl+O)"
                    QQC2.ToolTip.visible: hovered
                    Accessible.name: "Carpeta de análisis: " + ventana.espacio.carpeta
                }
                BotonAccion { accion: ventana.registro.accion("lab.analizar"); conTexto: true }
                QQC2.ToolSeparator {}
                Repeater {
                    model: ventana.instrumentos
                    delegate: QQC2.ToolButton {
                        required property var modelData
                        required property int index
                        text: modelData.texto
                        icon.name: modelData.icono
                        checkable: true
                        checked: ventana.instrumento === modelData.nombre
                        display: QQC2.AbstractButton.TextBesideIcon
                        onClicked: ventana.instrumento = modelData.nombre
                        QQC2.ToolTip.text: modelData.texto + " (Ctrl+" + (index + 1) + ")"
                        QQC2.ToolTip.visible: hovered
                        QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
                    }
                }
                Item { Layout.fillWidth: true }
                BotonAccion { accion: ventana.registro.accion("ver.salida"); conTexto: false }
            }
        }
        // las cifras de la carpeta: lo que un administrador quiere saber de un vistazo
        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: Kirigami.Units.largeSpacing
            Layout.rightMargin: Kirigami.Units.largeSpacing
            Layout.topMargin: Kirigami.Units.smallSpacing
            Layout.bottomMargin: Kirigami.Units.smallSpacing
            spacing: Kirigami.Units.gridUnit
            readonly property var c: ventana.lab.cifras
            Cifra { valor: parent.c.tamano || "—"; etiqueta: "ocupado"; destacado: true }
            Cifra { valor: parent.c.archivos !== undefined ? parent.c.archivos.toLocaleString(Qt.locale(), "f", 0) : "—"; etiqueta: "archivos" }
            Cifra { valor: parent.c.carpetas !== undefined ? parent.c.carpetas.toLocaleString(Qt.locale(), "f", 0) : "—"; etiqueta: "carpetas" }
            Cifra { visible: !!parent.c.hayAhorro; valor: parent.c.ahorro || ""; etiqueta: "compartido por hardlinks" }
            Cifra { visible: !!parent.c.desperdicio; valor: parent.c.desperdicio || ""; etiqueta: "en duplicados (" + (parent.c.gruposDuplicados || 0) + " grupos)"; nivel: "neutro" }
            Cifra { visible: (parent.c.rotos || 0) > 0; valor: String(parent.c.rotos || 0); etiqueta: "enlaces rotos"; nivel: "negativo" }
            Cifra { visible: (parent.c.ilegibles || 0) > 0; valor: String(parent.c.ilegibles || 0); etiqueta: "sin permiso de lectura"; nivel: "neutro" }
            Item { Layout.fillWidth: true }
            QQC2.Label { visible: !ventana.lab.hayAnalisis; text: "Sin analizar: pulse Analizar (F5)"; color: Kirigami.Theme.disabledTextColor }
        }
        Kirigami.Separator { Layout.fillWidth: true }
    }

    // ------------------------------------------------------------------ los instrumentos
    QQC2.SplitView {
        anchors.fill: parent
        orientation: Qt.Vertical
        StackLayout {
            QQC2.SplitView.fillHeight: true
            currentIndex: ventana.indice
            VistaMapa { laboratorio: ventana.lab }
            VistaExtensiones { laboratorio: ventana.lab }
            VistaDuplicados {
                laboratorio: ventana.lab
                onUnir: indices => { const e = studio.operacion.planificarUnion(indices); if (e) ventana.notificar(e, "aviso"); else ventana.instrumento = "operaciones" }
                onQuitar: indices => { const e = studio.operacion.planificarPapelera(indices); if (e) ventana.notificar(e, "aviso"); else ventana.instrumento = "operaciones" }
            }
            VistaEnlaces { laboratorio: ventana.lab }
            VistaComparar { laboratorio: ventana.lab }
            VistaOperaciones { id: vistaOperaciones; operacion: studio.operacion; ventana: ventana }
            VistaInformes { id: vistaInformes; laboratorio: ventana.lab }
        }
        PanelInferior {
            id: salida
            visible: ventana.mostrarSalida
            QQC2.SplitView.preferredHeight: Kirigami.Units.gridUnit * 9
            QQC2.SplitView.minimumHeight: Kirigami.Units.gridUnit * 5
            consola: studio.consola
            onCerrar: ventana.mostrarSalida = false
        }
    }

    footer: BarraEstado {
        resumen: ventana.espacio.carpetaCorta
        contexto: ventana.lab.resumen
        tareas: studio.tareas
        onProgresoPulsado: ventana.mostrarSalida = true
    }

    // ------------------------------------------------------------------ carpeta de análisis
    QQC2.Menu {
        id: menuCarpeta
        QQC2.MenuItem { text: "Elegir otra carpeta…"; icon.name: "folder-open"; onTriggered: selectorCarpeta.abrir(ventana.espacio.carpeta) }
        QQC2.MenuItem { text: "Carpeta superior"; icon.name: "go-up"; onTriggered: ventana.espacio.subir() }
        QQC2.MenuItem { text: "Carpeta personal"; icon.name: "go-home"; onTriggered: ventana.espacio.inicio() }
        QQC2.MenuItem { text: ventana.espacio.esFavorita ? "Quitar de favoritas" : "Añadir a favoritas"; icon.name: "folder-favorites"; onTriggered: ventana.espacio.alternarFavorita() }
        QQC2.MenuItem { text: "Mostrar en Dolphin"; icon.name: "system-file-manager"; onTriggered: ventana.espacio.abrirDolphin(ventana.espacio.carpeta) }
        QQC2.MenuSeparator { visible: ventana.espacio.favoritas.length > 0 }
        Instantiator {
            model: ventana.espacio.favoritas
            delegate: QQC2.MenuItem {
                required property var modelData
                text: modelData.texto
                icon.name: "folder-favorites"
                onTriggered: ventana.espacio.fijarCarpeta(modelData.ruta)
            }
            onObjectAdded: (i, o) => menuCarpeta.insertItem(menuCarpeta.count, o)
            onObjectRemoved: (i, o) => menuCarpeta.removeItem(o)
        }
    }
    ElegirCarpeta {
        id: selectorCarpeta
        titulo: "Carpeta de análisis"
        onElegida: ruta => { const e = ventana.espacio.fijarCarpeta(ruta); if (e) ventana.error("No se pudo usar esa carpeta", e, ruta, "Elija una carpeta que exista.", "") }
    }
    dialogoAjustes: DialogoAjustesStudio {}

    component Cifra: ColumnLayout {
        property string valor: ""
        property string etiqueta: ""
        property bool destacado: false
        property string nivel: ""
        spacing: 0
        Kirigami.Heading {
            level: destacado ? 2 : 4
            text: valor
            color: nivel === "negativo" ? Kirigami.Theme.negativeTextColor : nivel === "neutro" ? Kirigami.Theme.neutralTextColor : Kirigami.Theme.textColor
        }
        QQC2.Label { text: etiqueta; color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
    }
}
