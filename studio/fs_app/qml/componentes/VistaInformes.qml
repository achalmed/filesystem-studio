// VistaInformes — lo que queda escrito: el informe de auditoría de la carpeta (tamaños, tipos, duplicados, enlaces) en
// Markdown, la estructura de la carpeta (el árbol: profundidad, formato, metadatos y exclusiones; vista previa,
// guardar estructura.<formato> en la carpeta, exportar, y el modo Proyectos con script_proyect_tree) y los reportes
// anteriores (abrirlos, mostrarlos en Dolphin, quitarlos de la lista).
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

QQC2.SplitView {
    id: raiz
    property var laboratorio
    property string viendo: "auditoria"           // auditoria · estructura · reporte
    property int fila: -1
    orientation: Qt.Horizontal

    ColumnLayout {
        QQC2.SplitView.preferredWidth: Kirigami.Units.gridUnit * 22
        spacing: 0
        Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Generar" }
        QQC2.ItemDelegate {
            Layout.fillWidth: true; text: "Informe de auditoría de la carpeta"; icon.name: "text-markdown"; highlighted: raiz.viendo === "auditoria"
            onClicked: { raiz.viendo = "auditoria"; raiz.laboratorio.generarInforme() }
        }
        QQC2.ItemDelegate {
            Layout.fillWidth: true; text: "Árbol de la carpeta (estructura)"; icon.name: "view-list-tree"; highlighted: raiz.viendo === "estructura"
            onClicked: { raiz.viendo = "estructura"; studio.arbol.ejecutar() }
        }
        Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Reportes anteriores" }
        ListView {
            id: lista
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            model: studio.reportes.modelo
            QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
            Accessible.name: "Reportes anteriores"
            delegate: QQC2.ItemDelegate {
                id: rep
                required property int index
                readonly property var d: studio.reportes.datos(studio.reportes.modelo.filaOrigen(index))
                width: ListView.view.width
                highlighted: raiz.viendo === "reporte" && raiz.fila === index
                onClicked: { raiz.fila = index; studio.reportes.fijarFila(index); raiz.viendo = "reporte" }
                Accessible.name: (d.nombre || "") + ", " + (d.cuando || "")
                contentItem: ColumnLayout {
                    spacing: 0
                    QQC2.Label { text: rep.d.nombre || ""; elide: Text.ElideMiddle; Layout.fillWidth: true; opacity: rep.d.existe ? 1 : 0.5 }
                    QQC2.Label { text: (rep.d.modulo || "") + " · " + (rep.d.cuando || "") + (rep.d.existe ? "" : " · ya no existe"); color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
                }
            }
        }
    }
    ColumnLayout {
        QQC2.SplitView.fillWidth: true
        spacing: 0
        QQC2.ToolBar {
            Layout.fillWidth: true
            RowLayout {
                anchors.fill: parent
                QQC2.Label {
                    Layout.fillWidth: true; Layout.leftMargin: Kirigami.Units.smallSpacing; elide: Text.ElideMiddle; font.bold: true
                    text: raiz.viendo === "auditoria" ? (raiz.laboratorio.rutaInforme ? raiz.laboratorio.rutaInforme.split("/").pop() : "Informe de auditoría")
                        : raiz.viendo === "estructura" ? "Estructura (profundidad " + studio.arbol.profundidad + ")"
                        : (studio.reportes.datos(studio.reportes.filaActual).nombre || "")
                }
                QQC2.ToolButton { visible: raiz.viendo === "estructura"; text: "Guardar estructura." + studio.arbol.formato; icon.name: "document-save"; display: QQC2.AbstractButton.TextBesideIcon; enabled: !studio.tareas.activa; onClicked: studio.arbol.aplicar() }
                QQC2.ToolButton { visible: raiz.viendo === "estructura"; text: "Exportar…"; icon.name: "document-export"; display: QQC2.AbstractButton.TextBesideIcon; enabled: !studio.tareas.activa; onClicked: exportarArbol.abrir("", studio.arbol.rutaSugerida().split("/").pop()) }
                QQC2.ToolButton {
                    text: "Abrir"; icon.name: "document-open"; display: QQC2.AbstractButton.TextBesideIcon
                    enabled: raiz.viendo === "reporte" || (raiz.viendo === "auditoria" && raiz.laboratorio.rutaInforme !== "")
                    onClicked: raiz.viendo === "reporte" ? studio.reportes.abrir(studio.reportes.filaActual) : studio.espacio.abrir(raiz.laboratorio.rutaInforme)
                }
                QQC2.ToolButton {
                    text: "Mostrar en Dolphin"; icon.name: "system-file-manager"; display: QQC2.AbstractButton.TextBesideIcon
                    enabled: raiz.viendo === "reporte" || (raiz.viendo === "auditoria" && raiz.laboratorio.rutaInforme !== "")
                    onClicked: studio.espacio.abrirDolphin(raiz.viendo === "reporte" ? studio.reportes.datos(studio.reportes.filaActual).ruta : raiz.laboratorio.rutaInforme)
                }
                QQC2.ToolButton { visible: raiz.viendo === "reporte"; text: "Quitar de la lista"; icon.name: "list-remove"; display: QQC2.AbstractButton.TextBesideIcon; onClicked: { studio.reportes.quitar(studio.reportes.filaActual); raiz.fila = -1 } }
            }
        }
        // Las opciones del árbol (las de la herramienta Árbol de antes de la reingeniería; `controladores/arbol.py`)
        QQC2.Pane {
            id: opcionesArbol
            readonly property var a: studio.arbol
            Layout.fillWidth: true
            visible: raiz.viendo === "estructura"
            padding: Kirigami.Units.smallSpacing
            GridLayout {
                anchors.fill: parent
                columns: 2
                columnSpacing: Kirigami.Units.largeSpacing
                rowSpacing: Kirigami.Units.smallSpacing
                QQC2.Label { text: "Opciones:" }
                Flow {
                    Layout.fillWidth: true
                    spacing: Kirigami.Units.largeSpacing
                    RowLayout {
                        QQC2.Label { text: "Profundidad" }
                        QQC2.SpinBox { from: 1; to: 50; value: opcionesArbol.a.profundidad; editable: true; onValueModified: opcionesArbol.a.profundidad = value; Accessible.name: "Profundidad" }
                    }
                    RowLayout {
                        QQC2.Label { text: "Formato" }
                        QQC2.ComboBox { model: opcionesArbol.a.formatos; currentIndex: opcionesArbol.a.formatos.indexOf(opcionesArbol.a.formato); onActivated: opcionesArbol.a.formato = currentText; Accessible.name: "Formato" }
                    }
                    QQC2.CheckBox { text: "Tamaños y fechas (txt y md)"; checked: opcionesArbol.a.conMeta; onToggled: opcionesArbol.a.conMeta = checked }
                    QQC2.Button { text: "Generar vista previa"; icon.name: "view-refresh"; enabled: !studio.tareas.activa; onClicked: opcionesArbol.a.ejecutar() }
                }
                QQC2.Label { text: "Excluir carpetas:" }
                QQC2.TextField {
                    Layout.fillWidth: true; text: opcionesArbol.a.excluirCarpetas; placeholderText: ".git, node_modules, _site"
                    onTextChanged: if (!activeFocus) cursorPosition = 0; onEditingFinished: opcionesArbol.a.excluirCarpetas = text; onAccepted: opcionesArbol.a.ejecutar(); Accessible.name: "Excluir carpetas"
                }
                QQC2.Label { text: "Excluir archivos:" }
                QQC2.TextField {
                    Layout.fillWidth: true; text: opcionesArbol.a.excluirArchivos; placeholderText: "*.log, *.aux"
                    onTextChanged: if (!activeFocus) cursorPosition = 0; onEditingFinished: opcionesArbol.a.excluirArchivos = text; onAccepted: opcionesArbol.a.ejecutar(); Accessible.name: "Excluir archivos"
                }
                QQC2.Label { text: "Proyectos:" }
                Flow {
                    Layout.fillWidth: true
                    spacing: Kirigami.Units.largeSpacing
                    RowLayout {
                        QQC2.Label { text: "script_proyect_tree, grupo" }
                        QQC2.ComboBox { model: opcionesArbol.a.targets; currentIndex: opcionesArbol.a.targets.indexOf(opcionesArbol.a.target); onActivated: opcionesArbol.a.target = currentText; Accessible.name: "Grupo de proyectos" }
                    }
                    QQC2.CheckBox { text: "Simulación (--dry-run, no escribe)"; checked: opcionesArbol.a.simularBackend; onToggled: opcionesArbol.a.simularBackend = checked }
                    QQC2.Button {
                        text: "Actualizar estructuras" + (opcionesArbol.a.simularBackend ? " (simulación)" : "")
                        icon.name: "view-list-tree"; highlighted: !opcionesArbol.a.simularBackend; enabled: !studio.tareas.activa
                        onClicked: opcionesArbol.a.actualizarProyectos()
                        QQC2.ToolTip.text: "Escribe estructura.<formato> en cada proyecto del grupo con la profundidad y el formato de arriba; la salida va al panel inferior"
                        QQC2.ToolTip.visible: hovered
                    }
                }
                QQC2.Label { text: "Último guardado:"; visible: opcionesArbol.a.ultimoArchivo !== "" }
                QQC2.Label { visible: opcionesArbol.a.ultimoArchivo !== ""; text: opcionesArbol.a.ultimoArchivo; elide: Text.ElideMiddle; Layout.fillWidth: true; color: Kirigami.Theme.disabledTextColor }
            }
        }
        Kirigami.Separator { Layout.fillWidth: true; visible: opcionesArbol.visible }
        VistaTexto {
            Layout.fillWidth: true
            Layout.fillHeight: true
            markdown: raiz.viendo !== "estructura" && (raiz.viendo === "auditoria" || studio.reportes.esMarkdown(studio.reportes.filaActual))
            texto: raiz.viendo === "auditoria" ? raiz.laboratorio.informe : raiz.viendo === "estructura" ? studio.arbol.texto : studio.reportes.contenido(studio.reportes.filaActual)
            mensajeVacio: raiz.viendo === "auditoria" ? "Analice la carpeta (F5) y genere el informe" : raiz.viendo === "estructura" ? "Genere la estructura" : "Elija un reporte"
            nombreAccesible: "Informe"
        }
    }
    GuardarComo {
        id: exportarArbol
        titulo: "Exportar el árbol"
        filtros: studio.arbol.filtrosExportar
        carpetaInicial: studio.arbol.rutaSugerida().split("/").slice(0, -1).join("/")
        onElegido: ruta => studio.arbol.exportar(ruta)
    }
}
