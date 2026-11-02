// OpcionesProyectos — Árbol › Proyectos: el backend `script_proyect_tree/main.sh` intacto (grupos del espacio de
// trabajo, simulación por defecto), con su salida íntegra en el panel inferior.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

QQC2.ScrollView {
    id: pagina
    readonly property var a: studio.arbol
    contentWidth: availableWidth
    QQC2.ScrollBar.horizontal.policy: QQC2.ScrollBar.AlwaysOff
    ColumnLayout {
        width: pagina.availableWidth - Kirigami.Units.largeSpacing * 2
        x: Kirigami.Units.largeSpacing
        y: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.largeSpacing
        QQC2.Label { Layout.fillWidth: true; wrapMode: Text.WordWrap; text: "Escribe estructura.<formato> en cada proyecto del grupo elegido del espacio de trabajo con script_proyect_tree (usa la profundidad y el formato de Opciones). Con «Simulación» solo dice qué haría." }
        Kirigami.FormLayout {
            Layout.fillWidth: true
            QQC2.ComboBox { Kirigami.FormData.label: "Grupo (target):"; model: pagina.a.targets; currentIndex: pagina.a.targets.indexOf(pagina.a.target); onActivated: pagina.a.target = currentText; Accessible.name: "Grupo de proyectos" }
            QQC2.CheckBox { Kirigami.FormData.label: "Simulación:"; text: "--dry-run (no escribe)"; checked: pagina.a.simularBackend; onToggled: pagina.a.simularBackend = checked }
        }
        RowLayout {
            Layout.fillWidth: true
            Item { Layout.fillWidth: true }
            QQC2.Button {
                readonly property var acc: studio.acciones.accion("herr.proyectos")
                text: "Actualizar estructuras" + (pagina.a.simularBackend ? " (simulación)" : "")
                icon.name: "view-list-tree"
                highlighted: !pagina.a.simularBackend
                enabled: !studio.tareas.activa
                onClicked: pagina.a.actualizarProyectos()
                QQC2.ToolTip.text: acc.descripcion; QQC2.ToolTip.visible: hovered
            }
        }
    }
}
