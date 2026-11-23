// VistaSimbolicos — los enlaces simbólicos de la carpeta con su destino, marcando los rotos (negativo) y los que salen
// de la carpeta (neutro). Salió de «Enlaces» el 2026-11-18, cuando los hardlinks pasaron a tener vista propia.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: raiz
    property var laboratorio
    spacing: 0

    Kirigami.ListSectionHeader {
        Layout.fillWidth: true
        text: "Enlaces simbólicos (" + raiz.laboratorio.simbolicos.filas + ")" + (raiz.laboratorio.cifras.rotos ? " · " + raiz.laboratorio.cifras.rotos + " rotos" : "")
    }
    ListView {
        id: lista
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        model: raiz.laboratorio.simbolicos
        QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
        Accessible.name: "Enlaces simbólicos"
        delegate: QQC2.ItemDelegate {
            id: fila
            required property string ruta
            required property string rel
            required property string destino
            required property bool roto
            required property bool fuera
            width: ListView.view.width
            hoverEnabled: true
            leftInset: Kirigami.Units.smallSpacing / 2
            rightInset: Kirigami.Units.smallSpacing / 2
            leftPadding: Kirigami.Units.largeSpacing
            background: FondoSeleccion { elegida: fila.highlighted; sobre: fila.hovered; pulsada: fila.pressed; foco: fila.visualFocus }
            onDoubleClicked: studio.espacio.abrirDolphin(ruta)
            TapHandler { acceptedButtons: Qt.RightButton; onTapped: menuRuta.abrirEn(fila.ruta, false) }
            Accessible.name: rel + " apunta a " + destino + (roto ? ", roto" : "")
            contentItem: RowLayout {
                // el mismo icono monocromo para todos: el estado lo dice su etiqueta (antes, un círculo rojo de error)
                Kirigami.Icon { source: "edit-link"; isMask: true; color: fila.roto ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.disabledTextColor; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                QQC2.Label { text: fila.rel; elide: Text.ElideMiddle; Layout.fillWidth: true }
                QQC2.Label { text: "→ " + fila.destino; font.family: Kirigami.Theme.fixedWidthFont.family; elide: Text.ElideMiddle; Layout.maximumWidth: Kirigami.Units.gridUnit * 20; color: fila.roto ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.disabledTextColor }
                EtiquetaNivel { visible: fila.roto || fila.fuera; text: fila.roto ? "roto" : "fuera de la carpeta"; nivel: fila.roto ? "negativo" : "neutro" }
            }
        }
        Kirigami.PlaceholderMessage { anchors.centerIn: parent; visible: lista.count === 0; text: raiz.laboratorio.hayAnalisis ? "Sin enlaces simbólicos" : "Analice la carpeta (F5)"; icon.name: "edit-link" }
    }
    MenuRuta { id: menuRuta }
}
