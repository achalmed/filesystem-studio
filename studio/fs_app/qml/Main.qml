// Main.qml — Filesystem Studio: un laboratorio de sistemas de archivos sobre GuiComun.VentanaBase (reingeniería del
// 2026-11-02), con la forma propia aprobada el 2026-11-18, como Filelight: arriba, la carpeta de análisis, «Analizar»
// (F5) y los instrumentos (Mapa · Extensiones · Duplicados · Hardlinks · Simbólicos · Comparar · Operaciones · Informes)
// y, debajo, la ruta como migas con las cifras de la carpeta; en el centro mandan los anillos del espacio (tocar un
// anillo entra en esa carpeta) con lo más pesado a la derecha; abajo, en todas las vistas, la operación en sus seis
// pasos (BandaOperacion). La salida, plegada (F4). Cero colores propios: los del tema y su paleta categórica. Ninguna
// llamada al disco aquí: todo lo hacen los controladores de Python (studio.*). Ver docs/reingenieria.md.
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
        { nombre: "hardlinks", texto: "Hardlinks", icono: "link" },
        { nombre: "simbolicos", texto: "Simbólicos", icono: "edit-link" },
        { nombre: "comparar", texto: "Comparar", icono: "view-split-left-right" },
        { nombre: "operaciones", texto: "Operaciones", icono: "system-run" },
        { nombre: "informes", texto: "Informes", icono: "view-list-text" }
    ]
    property string instrumento: "mapa"
    property bool mostrarSalida: false
    readonly property int indice: Math.max(0, instrumentos.findIndex(i => i.nombre === instrumento))
    readonly property bool ancha: width >= Kirigami.Units.gridUnit * 72          // los instrumentos con su texto
    property real inicioTarea: 0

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
            case "instrumento": ventana.instrumento = datos.nombre === "enlaces" ? "hardlinks" : datos.nombre; if (datos.ver) vistaInformes.viendo = datos.ver; break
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
    // una lectura larga (analizar, buscar duplicados, detectar hardlinks) que termina con la ventana sin foco se avisa
    // por las notificaciones de KDE; las escrituras ya las avisa la base, con foco o sin él
    Connections {
        target: studio.tareas
        function onCambiada() { if (studio.tareas.activa && ventana.inicioTarea === 0) ventana.inicioTarea = Date.now() }
        function onResultado(r) {
            const larga = ventana.inicioTarea > 0 && Date.now() - ventana.inicioTarea > 5000
            ventana.inicioTarea = 0
            if (larga && !ventana.active && r.nivel === "ok" && (r.operacion === "lectura" || !r.operacion))
                ventana.notificar("Terminó: " + r.nombre + (r.duracion ? " (" + r.duracion + ")" : ""), "informacion")
        }
    }

    // ------------------------------------------------------------------ cabecera: carpeta, analizar, instrumentos; migas y cifras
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
                // los ocho instrumentos, en un pozo (gui-comun 4.2): el elegido teñido y con borde; ← → y Ctrl+1…8
                SelectorSegmentado {
                    id: selectorInstrumentos
                    Layout.leftMargin: Kirigami.Units.smallSpacing
                    titulo: "Instrumentos"
                    compacto: !ventana.ancha
                    opciones: ventana.instrumentos.map((i, n) => ({ clave: i.nombre, texto: ventana.ancha ? i.texto : "", icono: i.icono,
                                                                    descripcion: i.texto, atajo: "Ctrl+" + (n + 1) }))
                    onElegida: clave => ventana.instrumento = clave
                    Binding on actual { value: ventana.instrumento }     // también cuando cambia por atajo o por menú
                }
                Item { Layout.fillWidth: true }
                BotonAccion { accion: ventana.registro.accion("ver.salida"); conTexto: false }
            }
        }
        // la ruta como migas (tocar una entra en esa carpeta, en el mapa) y, a la derecha, las cifras de la carpeta
        RowLayout {
            id: filaRuta
            Layout.fillWidth: true
            Layout.leftMargin: Kirigami.Units.smallSpacing
            Layout.rightMargin: Kirigami.Units.largeSpacing
            Layout.topMargin: Kirigami.Units.smallSpacing
            Layout.bottomMargin: Kirigami.Units.smallSpacing
            spacing: 0
            readonly property var c: ventana.lab.cifras
            QQC2.ToolButton {
                icon.name: "go-up"; text: "Subir"; display: QQC2.AbstractButton.IconOnly
                enabled: ventana.lab.hayAnalisis && !ventana.lab.nodoActual.esRaiz
                onClicked: { ventana.lab.subir(); ventana.instrumento = "mapa" }
                QQC2.ToolTip.text: "Subir a la carpeta superior (Alt+↑)"; QQC2.ToolTip.visible: hovered
                Accessible.name: "Subir a la carpeta superior"
            }
            Flickable {
                id: migas
                Layout.fillWidth: true
                Layout.preferredHeight: filaMigas.implicitHeight
                contentWidth: filaMigas.implicitWidth
                clip: true
                interactive: contentWidth > width
                boundsBehavior: Flickable.StopAtBounds
                onContentWidthChanged: contentX = Math.max(0, contentWidth - width)       // se ve el final de la ruta
                Accessible.role: Accessible.ToolBar
                Accessible.name: "Ruta de la carpeta del mapa"
                RowLayout {
                    id: filaMigas
                    spacing: 0
                    Repeater {
                        model: ventana.lab.migas
                        delegate: RowLayout {
                            required property var modelData
                            required property int index
                            spacing: 0
                            Kirigami.Icon { visible: index > 0; source: "go-next-symbolic"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth; color: Kirigami.Theme.disabledTextColor }
                            QQC2.ToolButton {
                                text: modelData.nombre
                                icon.name: index === 0 ? "folder" : ""
                                font.bold: index === ventana.lab.migas.length - 1
                                checked: index === ventana.lab.migas.length - 1
                                onClicked: { ventana.lab.irA(modelData.ruta); ventana.instrumento = "mapa" }
                                Accessible.name: "Ir a " + modelData.nombre
                            }
                        }
                    }
                    QQC2.Label {
                        visible: !ventana.lab.hayAnalisis
                        text: "Sin analizar: pulse Analizar (F5)"
                        color: Kirigami.Theme.disabledTextColor
                        Layout.leftMargin: Kirigami.Units.smallSpacing
                    }
                }
            }
            RowLayout {
                spacing: Kirigami.Units.largeSpacing
                Layout.leftMargin: Kirigami.Units.largeSpacing
                Cifra { valor: filaRuta.c.tamano || ""; etiqueta: "ocupado"; destacado: true; primera: true }
                Cifra { valor: filaRuta.c.archivos !== undefined ? filaRuta.c.archivos.toLocaleString(Qt.locale(), "f", 0) : ""; etiqueta: "archivos" }
                Cifra { valor: filaRuta.c.carpetas !== undefined ? filaRuta.c.carpetas.toLocaleString(Qt.locale(), "f", 0) : ""; etiqueta: "carpetas" }
                Cifra { visible: !!filaRuta.c.hayAhorro; valor: filaRuta.c.ahorro || ""; etiqueta: "por hardlinks" }
                Cifra { visible: !!filaRuta.c.desperdicio; valor: filaRuta.c.desperdicio || ""; etiqueta: "en duplicados"; nivel: "neutro" }
                Cifra { visible: (filaRuta.c.rotos || 0) > 0; valor: String(filaRuta.c.rotos || 0); etiqueta: "enlaces rotos"; nivel: "negativo" }
                Cifra { visible: (filaRuta.c.ilegibles || 0) > 0; valor: String(filaRuta.c.ilegibles || 0); etiqueta: "sin permiso"; nivel: "neutro" }
            }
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
            VistaHardlinks {
                laboratorio: ventana.lab
                onEnlazar: { vistaOperaciones.eleccion = "hardlinks"; vistaOperaciones.pasoVisto = 0; ventana.instrumento = "operaciones" }
            }
            VistaSimbolicos { laboratorio: ventana.lab }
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

    // abajo, en todas las vistas, la operación en sus seis pasos; debajo, la barra de estado
    footer: ColumnLayout {
        spacing: 0
        BandaOperacion {
            Layout.fillWidth: true
            operacion: studio.operacion
            acciones: ventana.registro
            iconos: vistaOperaciones.iconos
            actual: vistaOperaciones.pasoVisto
            onElegido: paso => { vistaOperaciones.pasoVisto = paso; ventana.instrumento = "operaciones" }
        }
        BarraEstado {
            Layout.fillWidth: true
            resumen: ventana.espacio.carpetaCorta
            // 2026-11-19: las cifras de la carpeta ya están arriba; aquí, la carpeta del mapa cuando se ha entrado en una
            contexto: ventana.lab.hayAnalisis && !ventana.lab.nodoActual.esRaiz && ventana.lab.nodoActual.nombre
                      ? ventana.lab.nodoActual.nombre + " · " + (ventana.lab.nodoActual.tamano || "") + " · " + (ventana.lab.nodoActual.porcentaje || "") + " del total" : ""
            tareas: studio.tareas
            onProgresoPulsado: ventana.mostrarSalida = true
        }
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

    // una cifra de la carpeta: el número en cifras tabulares sobre su leyenda tenue, separada de la anterior por una raya
    component Cifra: RowLayout {
        id: cifra
        property string valor: ""
        property string etiqueta: ""
        property bool destacado: false
        property bool primera: false
        property string nivel: ""
        spacing: Kirigami.Units.largeSpacing
        visible: valor !== ""
        Accessible.name: etiqueta + ": " + valor
        Kirigami.Separator {
            visible: !cifra.primera
            Layout.fillHeight: true
            Layout.topMargin: Kirigami.Units.smallSpacing
            Layout.bottomMargin: Kirigami.Units.smallSpacing
        }
        ColumnLayout {
            spacing: 0
            Kirigami.Heading {
                level: cifra.destacado ? 3 : 4
                text: cifra.valor
                font.features: { "tnum": 1 }
                color: cifra.nivel === "negativo" ? Kirigami.Theme.negativeTextColor : cifra.nivel === "neutro" ? Kirigami.Theme.neutralTextColor : Kirigami.Theme.textColor
            }
            QQC2.Label { text: cifra.etiqueta; color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
        }
    }
}
