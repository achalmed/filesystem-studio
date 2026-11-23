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
        Opcion {
            text: "Informe de auditoría de la carpeta"; icon.name: "view-list-text"; highlighted: raiz.viendo === "auditoria"
            onClicked: { raiz.viendo = "auditoria"; raiz.laboratorio.generarInforme() }
        }
        Opcion {
            text: "Árbol de la carpeta (estructura)"; icon.name: "view-list-tree"; highlighted: raiz.viendo === "estructura"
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
            delegate: Opcion {
                id: rep
                required property int index
                readonly property var d: studio.reportes.datos(studio.reportes.modelo.filaOrigen(index))
                width: ListView.view.width
                highlighted: raiz.viendo === "reporte" && raiz.fila === index
                onClicked: { raiz.fila = index; studio.reportes.fijarFila(index); raiz.viendo = "reporte" }
                Accessible.name: (d.nombre || "") + ", " + (d.cuando || "")
                contentItem: ColumnLayout {
                    spacing: 0
                    QQC2.Label { text: rep.d.nombre || ""; elide: Text.ElideMiddle; Layout.fillWidth: true; opacity: rep.d.existe ? 1 : 0.5; font.weight: rep.highlighted ? Font.DemiBold : Font.Normal }
                    QQC2.Label { text: (rep.d.modulo || "") + " · " + (rep.d.cuando || "") + (rep.d.existe ? "" : " · ya no existe"); color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont; elide: Text.ElideRight; Layout.fillWidth: true }
                }
            }
            Kirigami.PlaceholderMessage {
                anchors.centerIn: parent
                width: parent.width - Kirigami.Units.gridUnit * 2
                visible: lista.count === 0
                icon.name: "document-open-recent-symbolic"
                text: "Aún no hay reportes"
                explanation: "Cada informe, árbol o detección que se guarde aparece aquí para volver a leerlo."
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
                    text: "Mostrar en Dolphin"; icon.name: "folder-open-symbolic"; display: QQC2.AbstractButton.TextBesideIcon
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
            padding: Kirigami.Units.largeSpacing
            background: Rectangle { color: Kirigami.ColorUtils.linearInterpolation(Kirigami.Theme.backgroundColor, Kirigami.Theme.textColor, 0.03) }
            GridLayout {
                anchors.fill: parent
                columns: 2
                columnSpacing: Kirigami.Units.largeSpacing
                rowSpacing: Kirigami.Units.smallSpacing
                QQC2.Label { text: "Opciones:"; color: Kirigami.Theme.disabledTextColor; Layout.alignment: Qt.AlignRight | Qt.AlignVCenter }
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
                    BotonPrincipal { text: "Generar vista previa"; icon.name: "view-refresh"; enabled: !studio.tareas.activa; onClicked: opcionesArbol.a.ejecutar() }
                }
                QQC2.Label { text: "Excluir carpetas:"; color: Kirigami.Theme.disabledTextColor; Layout.alignment: Qt.AlignRight | Qt.AlignVCenter }
                QQC2.TextField {
                    Layout.fillWidth: true; text: opcionesArbol.a.excluirCarpetas; QQC2.ToolTip.text: text; QQC2.ToolTip.visible: hovered && text !== ""; QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay; placeholderText: ".git, node_modules, _site"
                    onTextChanged: if (!activeFocus) cursorPosition = 0; onEditingFinished: opcionesArbol.a.excluirCarpetas = text; onAccepted: opcionesArbol.a.ejecutar(); Accessible.name: "Excluir carpetas"
                }
                QQC2.Label { text: "Excluir archivos:"; color: Kirigami.Theme.disabledTextColor; Layout.alignment: Qt.AlignRight | Qt.AlignVCenter }
                QQC2.TextField {
                    Layout.fillWidth: true; text: opcionesArbol.a.excluirArchivos; QQC2.ToolTip.text: text; QQC2.ToolTip.visible: hovered && text !== ""; QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay; placeholderText: "*.log, *.aux"
                    onTextChanged: if (!activeFocus) cursorPosition = 0; onEditingFinished: opcionesArbol.a.excluirArchivos = text; onAccepted: opcionesArbol.a.ejecutar(); Accessible.name: "Excluir archivos"
                }
                QQC2.Label { text: "Proyectos:"; color: Kirigami.Theme.disabledTextColor; Layout.alignment: Qt.AlignRight | Qt.AlignVCenter }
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
        // el informe y los reportes en Markdown se leen como documento (VistaInforme); el árbol y lo demás, como texto
        readonly property bool comoDocumento: raiz.viendo === "auditoria" || (raiz.viendo === "reporte" && studio.reportes.esMarkdown(studio.reportes.filaActual))
        VistaInforme {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: parent.comoDocumento
            texto: !visible ? "" : raiz.viendo === "auditoria" ? raiz.laboratorio.informe : studio.reportes.contenido(studio.reportes.filaActual)
            mensajeVacio: raiz.viendo === "auditoria" ? "Analice la carpeta (F5) y genere el informe" : "Elija un reporte"
            nombreAccesible: "Informe"
        }
        VistaTexto {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: !parent.comoDocumento
            texto: !visible ? "" : raiz.viendo === "estructura" ? studio.arbol.texto : studio.reportes.contenido(studio.reportes.filaActual)
            mensajeVacio: raiz.viendo === "estructura" ? "Genere la estructura" : "Elija un reporte"
            iconoVacio: "view-list-tree"
            nombreAccesible: raiz.viendo === "estructura" ? "Estructura de la carpeta" : "Reporte"
        }
    }
    GuardarComo {
        id: exportarArbol
        titulo: "Exportar el árbol"
        filtros: studio.arbol.filtrosExportar
        carpetaInicial: studio.arbol.rutaSugerida().split("/").slice(0, -1).join("/")
        onElegido: ruta => studio.arbol.exportar(ruta)
    }

    // una entrada de la lista de la izquierda, con la elegida teñida y su marca
    component Opcion: QQC2.ItemDelegate {
        id: opcion
        Layout.fillWidth: true
        hoverEnabled: true
        leftInset: Kirigami.Units.smallSpacing / 2
        rightInset: Kirigami.Units.smallSpacing / 2
        topInset: 1
        bottomInset: 1
        leftPadding: Kirigami.Units.largeSpacing
        font.weight: highlighted ? Font.DemiBold : Font.Normal
        background: FondoSeleccion { elegida: opcion.highlighted; sobre: opcion.hovered; pulsada: opcion.pressed; foco: opcion.visualFocus }
        // el texto conserva su color sobre el tinte (el del estilo pasaría al de la selección, pensado para el bloque lleno)
        contentItem: RowLayout {
            spacing: Kirigami.Units.smallSpacing
            Kirigami.Icon {
                visible: opcion.icon.name !== ""
                source: opcion.icon.name
                implicitWidth: Kirigami.Units.iconSizes.small
                implicitHeight: implicitWidth
                color: Kirigami.Theme.textColor
                isMask: true
            }
            QQC2.Label { text: opcion.text; font: opcion.font; elide: Text.ElideRight; Layout.fillWidth: true }
        }
    }
}
