// VistaOperaciones — las escrituras del laboratorio, en seis pasos visibles (PasosEscritura de gui-comun): elegir la
// operación (crear carpetas en lote, enlazar con hardlinks las copias de un nombre —la del tema de los sitios—, unir
// duplicados, quitarlos a la papelera, renombrar en lote, mover en lote) y recorrer 1 Plan · 2 Afectados · 3 Conflictos ·
// 4 Ejecutar (con confirmación; quitar duplicados se confirma como eliminación) · 5 Verificar · 6 Informe. Nada se
// escribe hasta el 4; un conflicto que bloquea (falta `gio`, no existe el destino) no deja ejecutar.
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
    function plan() {
        const e = eleccion === "carpetas" ? operacion.planificarCarpetas() : eleccion === "renombrar" ? operacion.planificarRenombrar()
                : eleccion === "mover" ? operacion.planificarMover() : operacion.planificarHardlinks()
        if (e) ventana.notificar(e, "aviso")
    }
    function ejecutar() {
        if (!operacion.puedeEjecutar) return
        const eliminacion = operacion.estadoOperacion === "eliminacion"
        ventana.confirmar({ titulo: operacion.titulo, operacion: operacion.estadoOperacion, operacionTexto: eliminacion ? "Eliminación" : "Escritura",
                            consecuencias: operacion.consecuencias(), textoAceptar: eliminacion ? "Mandar a la papelera" : "Ejecutar",
                            icono: raiz.iconos[operacion.tipo] || "system-run", destructiva: eliminacion }, () => operacion.ejecutar())
    }
    Connections {
        target: raiz.operacion
        function onCambiada() { raiz.pasoVisto = Math.max(0, Math.min(raiz.operacion.paso, 6) - 1); if (raiz.operacion.tipo) raiz.eleccion = raiz.operacion.tipo === "papelera" ? "unir" : raiz.operacion.tipo }
    }

    QQC2.ToolBar {
        Layout.fillWidth: true
        RowLayout {
            anchors.fill: parent
            QQC2.ToolButton { text: "Crear carpetas en lote"; icon.name: "folder-new"; checkable: true; checked: raiz.eleccion === "carpetas"; onClicked: raiz.eleccion = "carpetas" }
            QQC2.ToolButton { text: "Enlazar copias de un nombre"; icon.name: "insert-link"; checkable: true; checked: raiz.eleccion === "hardlinks"; onClicked: raiz.eleccion = "hardlinks" }
            QQC2.ToolButton { text: "Duplicados"; icon.name: "edit-copy"; checkable: true; checked: raiz.eleccion === "unir"; onClicked: raiz.eleccion = "unir" }
            QQC2.ToolButton { text: "Renombrar en lote"; icon.name: "edit-rename"; checkable: true; checked: raiz.eleccion === "renombrar"; onClicked: raiz.eleccion = "renombrar" }
            QQC2.ToolButton { text: "Mover en lote"; icon.name: "transform-move"; checkable: true; checked: raiz.eleccion === "mover"; onClicked: raiz.eleccion = "mover" }
            Item { Layout.fillWidth: true }
            QQC2.ToolButton { visible: raiz.operacion.hayDeshacer; text: raiz.operacion.textoDeshacer; icon.name: "edit-undo"; display: QQC2.AbstractButton.TextBesideIcon; onClicked: studio.acciones.ejecutar("op.deshacer") }
        }
    }

    // ------------------------------------------------------------ 1 · el plan: las opciones de la operación
    Kirigami.FormLayout {
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.largeSpacing
        visible: raiz.operacion.paso === 0 || raiz.pasoVisto === 0
        QQC2.Label { Kirigami.FormData.label: "Carpeta:"; text: studio.espacio.carpeta; elide: Text.ElideMiddle; Layout.maximumWidth: Kirigami.Units.gridUnit * 30 }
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
        QQC2.Label { visible: raiz.eleccion === "unir"; text: "Elija en Duplicados un grupo (o todos) y pulse «Unir…» (hardlinks) o «Quitar las copias…» (a la papelera): el plan aparece aquí."; wrapMode: Text.WordWrap; Layout.maximumWidth: Kirigami.Units.gridUnit * 30 }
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
        QQC2.Button { visible: raiz.eleccion !== "unir"; text: "Planificar (solo lee)"; icon.name: "view-list-details"; onClicked: raiz.plan() }
    }

    Kirigami.Separator { Layout.fillWidth: true; visible: raiz.operacion.paso > 0 }
    PasosEscritura {
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.smallSpacing
        visible: raiz.operacion.paso > 0
        pasos: raiz.operacion.pasos
        bloqueado: raiz.operacion.bloqueado
        alcanzado: raiz.operacion.paso
        actual: raiz.pasoVisto
        cuentas: ["", String(raiz.operacion.afectados.filas), String(raiz.operacion.conflictos.filas), raiz.operacion.resultado.hechos !== undefined ? String(raiz.operacion.resultado.hechos) : "",
                  raiz.operacion.resultado.verificado === undefined ? "" : (raiz.operacion.resultado.verificado ? "✓" : "✗"), ""]
        onElegido: paso => raiz.pasoVisto = paso
    }
    Kirigami.InlineMessage {
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.smallSpacing
        visible: raiz.operacion.paso > 0 && raiz.pasoVisto === 0
        type: Kirigami.MessageType.Information
        text: "<b>" + raiz.operacion.titulo + "</b> · " + raiz.operacion.descripcion
        actions: [Kirigami.Action { text: "Descartar el plan"; icon.name: "edit-clear"; onTriggered: raiz.operacion.descartar() }]
    }

    StackLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        visible: raiz.operacion.paso > 0
        currentIndex: raiz.pasoVisto
        // 1 · plan: el resumen de lo que viene
        ColumnLayout {
            Kirigami.PlaceholderMessage {
                Layout.fillWidth: true; Layout.fillHeight: true
                text: raiz.operacion.afectados.filas + " se escribirán · " + raiz.operacion.conflictos.filas + " se omiten"
                explanation: "Revise los afectados (2) y los conflictos (3); después, Ejecutar (4)."
                icon.name: "view-list-details"
                helpfulAction: Kirigami.Action { text: "Ver los afectados"; icon.name: "go-next"; onTriggered: raiz.pasoVisto = 1 }
            }
        }
        // 2 · afectados
        ListaRutas { modelo: raiz.operacion.afectados; campo: "accion"; vacio: "Nada que escribir" ; icono: raiz.iconos[raiz.operacion.tipo] || "system-run" }
        // 3 · conflictos
        ListaRutas { modelo: raiz.operacion.conflictos; campo: "motivo"; vacio: "Sin conflictos"; icono: "dialog-warning"; color: Kirigami.Theme.neutralTextColor }
        // 4 · ejecutar
        Kirigami.PlaceholderMessage {
            text: raiz.operacion.paso >= 4 ? "Ejecutado: " + (raiz.operacion.resultado.detalle || "") + (raiz.operacion.resultado.errores ? " · " + raiz.operacion.resultado.errores + " errores" : "")
                                           : "Listo para escribir " + raiz.operacion.afectados.filas + " elemento(s)"
            explanation: raiz.operacion.paso >= 4 ? "La verificación (5) comprueba en el disco que todo quedó como se esperaba." : raiz.operacion.consecuencias()
            icon.name: raiz.operacion.paso >= 4 ? "dialog-ok-apply" : "system-run"
            helpfulAction: Kirigami.Action { text: "Ejecutar… (Ctrl+Intro)"; icon.name: "system-run"; enabled: raiz.operacion.puedeEjecutar; onTriggered: raiz.ejecutar() }
        }
        // 5 · verificar
        ColumnLayout {
            Kirigami.InlineMessage {
                Layout.fillWidth: true
                visible: raiz.operacion.resultado.verificado !== undefined
                type: raiz.operacion.resultado.verificado ? Kirigami.MessageType.Positive : Kirigami.MessageType.Error
                text: (raiz.operacion.resultado.verificado ? "Verificación superada: " : "Verificación NO superada: ") + (raiz.operacion.resultado.textoVerificacion || "")
            }
            ListaRutas { Layout.fillWidth: true; Layout.fillHeight: true; modelo: raiz.operacion.comprobados; campo: "detalle"; vacio: "Sin comprobaciones"; icono: "checkmark" }
        }
        // 6 · informe
        ColumnLayout {
            RowLayout {
                Layout.margins: Kirigami.Units.smallSpacing
                QQC2.Label { text: raiz.operacion.rutaInforme ? "Guardado en " + raiz.operacion.rutaInforme.split("/").pop() : ""; Layout.fillWidth: true; elide: Text.ElideMiddle }
                QQC2.Button { text: "Mostrar en Dolphin"; icon.name: "system-file-manager"; enabled: raiz.operacion.rutaInforme !== ""; onClicked: studio.espacio.abrirDolphin(raiz.operacion.rutaInforme) }
            }
            VistaTexto { Layout.fillWidth: true; Layout.fillHeight: true; texto: raiz.operacion.informe; markdown: true; mensajeVacio: "El informe aparece al terminar"; nombreAccesible: "Informe de la operación" }
        }
    }
    Kirigami.PlaceholderMessage {
        Layout.fillWidth: true
        Layout.fillHeight: true
        visible: raiz.operacion.paso === 0
        text: "Nada planificado"
        explanation: "Elija la operación, rellene el plan y pulse «Planificar»: no se escribe nada hasta el paso 4."
        icon.name: "view-list-details"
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
            onDoubleClicked: studio.espacio.abrirDolphin(model.ruta)
            Accessible.name: model.rel + ": " + model[lista.campo]
            contentItem: RowLayout {
                Kirigami.Icon { source: f.model.ok === false ? "emblem-error" : lista.icono; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                QQC2.Label { text: f.model.rel; elide: Text.ElideMiddle; Layout.fillWidth: true; font.family: Kirigami.Theme.fixedWidthFont.family }
                QQC2.Label { text: (f.model[lista.campo] || "") + (lista.campo === "accion" && f.model.detalle ? " " + f.model.detalle : ""); color: f.model.ok === false ? Kirigami.Theme.negativeTextColor : lista.color; elide: Text.ElideRight; Layout.maximumWidth: Kirigami.Units.gridUnit * 24 }
            }
        }
        Kirigami.PlaceholderMessage { anchors.centerIn: parent; visible: lista.count === 0; text: lista.vacio }
    }
}
