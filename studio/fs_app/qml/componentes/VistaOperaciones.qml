// VistaOperaciones — las escrituras del laboratorio: elegir la operación (crear carpetas en lote, enlazar con hardlinks
// las copias de un nombre, la del tema de los sitios; unir duplicados, quitarlos a la papelera, renombrar en lote, mover
// en lote) y ver el contenido de cada uno de los seis pasos, que se recorren en la banda de abajo (BandaOperacion, desde
// el rediseño del 2026-11-18): 1 Planear (las opciones) · 2 Simular (lo que se escribe y lo que se omite) · 3 Respaldar
// (con qué se vuelve atrás) · 4 Aplicar (con confirmación; quitar duplicados se confirma como eliminación) · 5 Verificar
// (en el disco, y el informe) · 6 Deshacer. Nada se escribe hasta el 4; un conflicto que bloquea (falta `gio`, no existe
// el destino) no deja aplicar.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: raiz
    property var operacion
    property var ventana
    property string eleccion: "carpetas"
    property int pasoVisto: 0
    spacing: 0

    readonly property var iconos: ({ carpetas: "folder-new", hardlinks: "insert-link", unir: "insert-link", papelera: "user-trash",
                                     renombrar: "edit-rename", mover: "transform-move" })
    readonly property bool hayPlan: operacion.paso > 0
    function plan() {
        const e = eleccion === "carpetas" ? operacion.planificarCarpetas() : eleccion === "renombrar" ? operacion.planificarRenombrar()
                : eleccion === "mover" ? operacion.planificarMover() : operacion.planificarHardlinks()
        if (e) ventana.notificar(e, "aviso")
    }
    function ejecutar() {
        if (!operacion.puedeEjecutar) return
        const eliminacion = operacion.estadoOperacion === "eliminacion"
        ventana.confirmar({ titulo: operacion.titulo, operacion: operacion.estadoOperacion, operacionTexto: eliminacion ? "Eliminación" : "Escritura",
                            consecuencias: operacion.consecuencias(), textoAceptar: eliminacion ? "Mandar a la papelera" : "Aplicar",
                            icono: raiz.iconos[operacion.tipo] || "system-run", destructiva: eliminacion }, () => operacion.ejecutar())
    }
    // tras planear se ve la simulación; tras aplicar, la verificación; tras deshacer, el deshacer
    Connections {
        target: raiz.operacion
        function onCambiada() {
            const op = raiz.operacion
            raiz.pasoVisto = op.paso === 0 ? 0 : op.alcanzado >= 6 ? 5 : op.paso >= 4 ? 4 : Math.max(raiz.pasoVisto, 1)
            if (op.tipo) raiz.eleccion = op.tipo === "papelera" ? "unir" : op.tipo
        }
    }

    // las operaciones, en un pozo (gui-comun 4.2): la elegida teñida y con borde
    QQC2.ToolBar {
        Layout.fillWidth: true
        RowLayout {
            anchors.fill: parent
            SelectorSegmentado {
                Layout.leftMargin: Kirigami.Units.smallSpacing
                titulo: "Operación"
                opciones: [{ clave: "carpetas", texto: "Crear carpetas en lote", icono: "folder-new" },
                           { clave: "hardlinks", texto: "Enlazar copias de un nombre", icono: "insert-link" },
                           { clave: "unir", texto: "Duplicados", icono: "edit-copy", descripcion: "Unir duplicados con hardlinks o mandar las copias a la papelera" },
                           { clave: "renombrar", texto: "Renombrar en lote", icono: "edit-rename" },
                           { clave: "mover", texto: "Mover en lote", icono: "transform-move" }]
                onElegida: clave => { raiz.eleccion = clave; raiz.pasoVisto = 0 }
                Binding on actual { value: raiz.eleccion }
            }
            Item { Layout.fillWidth: true }
        }
    }

    // el paso que se ve y el plan, en una cabecera con aire (los seis pasos están en la banda de abajo)
    ColumnLayout {
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.rightMargin: Kirigami.Units.largeSpacing
        Layout.topMargin: Kirigami.Units.largeSpacing
        Layout.bottomMargin: Kirigami.Units.smallSpacing
        visible: raiz.hayPlan
        spacing: Kirigami.Units.smallSpacing
        RowLayout {
            Layout.fillWidth: true
            Kirigami.Heading { level: 3; text: (raiz.pasoVisto + 1) + " · " + raiz.operacion.pasos[raiz.pasoVisto]; Layout.fillWidth: true; elide: Text.ElideRight }
            QQC2.Button { visible: raiz.operacion.paso < 4; text: "Descartar el plan"; icon.name: "edit-clear"; onClicked: raiz.operacion.descartar() }
        }
        QQC2.Label {
            Layout.fillWidth: true
            text: "<b>" + raiz.operacion.titulo + "</b> · " + raiz.operacion.descripcion
            textFormat: Text.StyledText
            color: Kirigami.Theme.disabledTextColor
            wrapMode: Text.WordWrap
            maximumLineCount: 3
            elide: Text.ElideRight
        }
    }
    Kirigami.Separator { Layout.fillWidth: true; visible: raiz.hayPlan }

    StackLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        currentIndex: raiz.pasoVisto
        // 1 · planear: las opciones de la operación
        ColumnLayout {
            Kirigami.FormLayout {
                Layout.fillWidth: true
                Layout.margins: Kirigami.Units.largeSpacing
                QQC2.Label { Kirigami.FormData.label: "Carpeta:"; text: studio.espacio.carpetaCorta; font.weight: Font.DemiBold; elide: Text.ElideMiddle; Layout.maximumWidth: Kirigami.Units.gridUnit * 30 }
                QQC2.ScrollView {
                    visible: raiz.eleccion === "carpetas"
                    Kirigami.FormData.label: "Carpetas (una por línea):"
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 30
                    Layout.preferredHeight: Kirigami.Units.gridUnit * 8
                    QQC2.TextArea { text: raiz.operacion.lista; onTextChanged: raiz.operacion.lista = text; placeholderText: "capitulo-1\ncapitulo-2/figuras\ndatos/crudos"; font: Kirigami.Theme.fixedWidthFont; Accessible.name: "Carpetas que se crean" }
                }
                QQC2.Button { visible: raiz.eleccion === "carpetas"; text: "Importar una lista…"; icon.name: "document-import"; onClicked: importar.abrir(studio.espacio.carpeta) }
                QQC2.TextField { visible: raiz.eleccion === "hardlinks"; Kirigami.FormData.label: "Nombre exacto:"; text: raiz.operacion.nombre; onTextEdited: raiz.operacion.nombre = text; placeholderText: "_metadata.yml"; Layout.preferredWidth: Kirigami.Units.gridUnit * 18 }
                QQC2.TextField { visible: raiz.eleccion === "hardlinks"; Kirigami.FormData.label: "Excluir carpetas:"; text: raiz.operacion.exclusiones; onTextEdited: raiz.operacion.exclusiones = text; Layout.preferredWidth: Kirigami.Units.gridUnit * 24 }
                QQC2.Label { visible: raiz.eleccion === "unir"; text: raiz.hayPlan ? "El plan de los duplicados está hecho: en «2 Simular» se ve qué se escribe y qué se omite."
                                          : "Elija en Duplicados un grupo (o todos) y pulse «Unir…» (hardlinks) o «Quitar las copias…» (a la papelera): el plan aparece aquí."; wrapMode: Text.WordWrap; Layout.maximumWidth: Kirigami.Units.gridUnit * 30 }
                QQC2.TextField {
                    visible: raiz.eleccion === "renombrar"; Kirigami.FormData.label: "Buscar (expresión regular):"
                    text: raiz.operacion.buscar; onTextEdited: raiz.operacion.buscar = text; placeholderText: "^IMG_(\\d+)"; font: Kirigami.Theme.fixedWidthFont
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 18
                }
                QQC2.TextField {
                    visible: raiz.eleccion === "renombrar"; Kirigami.FormData.label: "Reemplazar por:"
                    text: raiz.operacion.reemplazo; onTextEdited: raiz.operacion.reemplazo = text; placeholderText: "foto-{n}-\\1"; font: Kirigami.Theme.fixedWidthFont
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 18
                }
                QQC2.Label { visible: raiz.eleccion === "renombrar"; text: "\\1, \\2… son los grupos; {n} numera (1, 2, 3… con ceros según cuántos sean). Solo se tocan los nombres que cambian."; color: Kirigami.Theme.disabledTextColor; wrapMode: Text.WordWrap; Layout.maximumWidth: Kirigami.Units.gridUnit * 30 }
                RowLayout {
                    visible: raiz.eleccion === "mover"; Kirigami.FormData.label: "Destino:"
                    QQC2.TextField { text: raiz.operacion.destino; onTextEdited: raiz.operacion.destino = text; placeholderText: "la carpeta adonde van"; Layout.preferredWidth: Kirigami.Units.gridUnit * 22 }
                    QQC2.Button { text: "Elegir…"; icon.name: "folder-open"; onClicked: elegirDestino.abrir(raiz.operacion.destino || studio.espacio.carpeta) }
                }
                QQC2.TextField {
                    visible: raiz.eleccion === "renombrar" || raiz.eleccion === "mover"; Kirigami.FormData.label: "Archivos:"
                    text: raiz.operacion.filtro; onTextEdited: raiz.operacion.filtro = text; placeholderText: "*.jpg"; Layout.preferredWidth: Kirigami.Units.gridUnit * 12
                }
                QQC2.CheckBox { visible: raiz.eleccion === "renombrar" || raiz.eleccion === "mover"; text: "También en las subcarpetas"; checked: raiz.operacion.recursivo; onToggled: raiz.operacion.recursivo = checked }
                BotonPrincipal { visible: raiz.eleccion !== "unir"; text: "Planear y simular (solo lee)"; icon.name: "view-list-details"; onClicked: raiz.plan() }
            }
            QQC2.Label {
                Layout.fillWidth: true
                Layout.leftMargin: Kirigami.Units.largeSpacing * 2
                Layout.rightMargin: Kirigami.Units.largeSpacing
                text: "Nada se escribe hasta «Aplicar» (paso 4), que se confirma antes; después se verifica en el disco y queda el informe."
                color: Kirigami.Theme.disabledTextColor
                wrapMode: Text.WordWrap
            }
            Item { Layout.fillHeight: true }
        }
        // 2 · simular: lo que se escribiría y lo que se omite
        ColumnLayout {
            spacing: 0
            Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Se escriben (" + raiz.operacion.afectados.filas + ")" }
            ListaRutas { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredHeight: Kirigami.Units.gridUnit * 12; Layout.maximumHeight: Math.max(contentHeight, Kirigami.Units.gridUnit * 4); modelo: raiz.operacion.afectados; campo: "accion"; vacio: "Nada que escribir"; icono: raiz.iconos[raiz.operacion.tipo] || "system-run" }
            Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Se omiten (" + raiz.operacion.conflictos.filas + ")" + (raiz.operacion.bloqueado ? " · uno bloquea: no se puede aplicar" : "") }
            ListaRutas { Layout.fillWidth: true; Layout.preferredHeight: Math.min(Math.max(contentHeight, Kirigami.Units.gridUnit * 3), Kirigami.Units.gridUnit * 10); modelo: raiz.operacion.conflictos; campo: "motivo"; vacio: "Sin conflictos"; icono: "dialog-warning"; color: Kirigami.Theme.neutralTextColor }
            Item { Layout.fillHeight: true }
        }
        // 3 · respaldar: con qué se vuelve atrás, antes de escribir
        Kirigami.PlaceholderMessage {
            text: "Antes de escribir"
            explanation: raiz.operacion.respaldo
            icon.name: raiz.operacion.tipo === "papelera" ? "user-trash" : "edit-undo"
            helpfulAction: Kirigami.Action { text: "Aplicar… (Ctrl+Intro)"; icon.name: "system-run"; enabled: raiz.operacion.puedeEjecutar; onTriggered: raiz.ejecutar() }
        }
        // 4 · aplicar
        Kirigami.PlaceholderMessage {
            text: raiz.operacion.paso >= 4 ? "Aplicado: " + (raiz.operacion.resultado.detalle || "") + (raiz.operacion.resultado.errores ? " · " + raiz.operacion.resultado.errores + " errores" : "")
                                           : "Listo para escribir " + raiz.operacion.afectados.filas + " elemento(s)"
            explanation: raiz.operacion.paso >= 4 ? "La verificación (5) comprueba en el disco que todo quedó como se esperaba." : raiz.operacion.consecuencias()
            icon.name: raiz.operacion.paso >= 4 ? "dialog-ok-apply" : "system-run"
            helpfulAction: Kirigami.Action { text: "Aplicar… (Ctrl+Intro)"; icon.name: "system-run"; enabled: raiz.operacion.puedeEjecutar; onTriggered: raiz.ejecutar() }
        }
        // 5 · verificar: lo comprobado en el disco y el informe
        ColumnLayout {
            spacing: 0
            RowLayout {
                Layout.fillWidth: true
                Layout.margins: Kirigami.Units.smallSpacing
                visible: raiz.operacion.resultado.verificado !== undefined
                Kirigami.Icon {
                    source: raiz.operacion.resultado.verificado ? "checkmark" : "dialog-error"
                    color: raiz.operacion.resultado.verificado ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.negativeTextColor
                    implicitWidth: Kirigami.Units.iconSizes.small
                    implicitHeight: implicitWidth
                }
                QQC2.Label {
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    text: (raiz.operacion.resultado.verificado ? "Verificación superada: " : "Verificación NO superada: ") + (raiz.operacion.resultado.textoVerificacion || "")
                    color: raiz.operacion.resultado.verificado ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.negativeTextColor
                }
            }
            ListaRutas {
                Layout.fillWidth: true
                Layout.preferredHeight: Math.min(Math.max(contentHeight, Kirigami.Units.gridUnit * 3), Kirigami.Units.gridUnit * 10)
                modelo: raiz.operacion.comprobados; campo: "detalle"; vacio: "Sin comprobaciones"; icono: "checkmark"
            }
            Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Informe" + (raiz.operacion.rutaInforme ? " · " + raiz.operacion.rutaInforme.split("/").pop() : "") }
            RowLayout {
                Layout.margins: Kirigami.Units.smallSpacing
                visible: raiz.operacion.rutaInforme !== ""
                QQC2.Button { text: "Mostrar en Dolphin"; icon.name: "folder-open-symbolic"; onClicked: studio.espacio.abrirDolphin(raiz.operacion.rutaInforme) }
            }
            VistaInforme { Layout.fillWidth: true; Layout.fillHeight: true; texto: raiz.operacion.informe; mensajeVacio: "El informe aparece al terminar"; nombreAccesible: "Informe de la operación" }
        }
        // 6 · deshacer
        Kirigami.PlaceholderMessage {
            text: raiz.operacion.alcanzado >= 6 ? "Deshecho" : raiz.operacion.hayDeshacer ? "Se puede deshacer" : "Deshacer"
            explanation: raiz.operacion.comoDeshacer
            icon.name: "edit-undo"
            helpfulAction: Kirigami.Action { text: "Deshacer…"; icon.name: "edit-undo"; enabled: raiz.operacion.hayDeshacer; onTriggered: studio.acciones.ejecutar("op.deshacer") }
        }
    }

    ElegirCarpeta { id: elegirDestino; titulo: "La carpeta adonde se mueven"; onElegida: ruta => raiz.operacion.destino = ruta }
    ElegirArchivos {
        id: importar
        titulo: "Importar una lista de carpetas"
        filtros: [{ nombre: "Listas", patrones: ["*.txt", "*.csv", "*.md"] }]
        onElegido: ruta => { const e = raiz.operacion.importar(ruta); if (e) raiz.ventana.notificar(e, "error") }
    }

    component ListaRutas: ListView {
        id: lista
        property var modelo
        property string campo: "detalle"
        property string vacio: ""
        property string icono: "text-x-generic"
        property color color: Kirigami.Theme.disabledTextColor
        clip: true
        model: modelo
        QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
        delegate: QQC2.ItemDelegate {
            id: f
            required property var model
            width: ListView.view.width
            hoverEnabled: true
            leftInset: Kirigami.Units.smallSpacing / 2
            rightInset: Kirigami.Units.smallSpacing / 2
            background: FondoSeleccion { elegida: f.highlighted; sobre: f.hovered; pulsada: f.pressed; foco: f.visualFocus }
            onDoubleClicked: studio.espacio.abrirDolphin(model.ruta)
            Accessible.name: model.rel + ": " + model[lista.campo]
            contentItem: RowLayout {
                Kirigami.Icon { source: f.model.ok === false ? "emblem-error" : lista.icono; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                QQC2.Label { text: f.model.rel; elide: Text.ElideMiddle; Layout.fillWidth: true; font.family: Kirigami.Theme.fixedWidthFont.family }
                QQC2.Label { text: (f.model[lista.campo] || "") + (lista.campo === "accion" && f.model.detalle ? " " + f.model.detalle : ""); color: f.model.ok === false ? Kirigami.Theme.negativeTextColor : lista.color; elide: Text.ElideRight; Layout.maximumWidth: Kirigami.Units.gridUnit * 24 }
            }
        }
        QQC2.Label {
            anchors.left: parent.left
            anchors.leftMargin: Kirigami.Units.largeSpacing
            anchors.verticalCenter: parent.verticalCenter
            visible: lista.count === 0
            text: lista.vacio
            color: Kirigami.Theme.disabledTextColor
        }
    }
}
