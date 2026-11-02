// ListaActividad — la pestaña «Actividad» del panel inferior: el historial persistente de operaciones (lo que era la
// lista del tablero), lo más reciente arriba; doble clic abre la ruta de la operación.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

ListView {
    id: lista
    clip: true
    model: studio.espacio.actividad
    QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
    delegate: QQC2.ItemDelegate {
        id: fila
        required property string cuando
        required property string modulo
        required property string descripcion
        required property string ruta
        width: ListView.view.width
        text: descripcion
        onDoubleClicked: if (ruta) studio.espacio.abrir(ruta)
        Accessible.name: cuando + " " + modulo + ": " + descripcion
        contentItem: RowLayout {
            spacing: Kirigami.Units.largeSpacing
            QQC2.Label { text: fila.cuando; font.family: Kirigami.Theme.fixedWidthFont.family; color: Kirigami.Theme.disabledTextColor }
            QQC2.Label { text: fila.modulo; Layout.preferredWidth: Kirigami.Units.gridUnit * 7; elide: Text.ElideRight }
            QQC2.Label { text: fila.descripcion; Layout.fillWidth: true; elide: Text.ElideRight }
            QQC2.Label { text: fila.ruta; elide: Text.ElideMiddle; Layout.maximumWidth: Kirigami.Units.gridUnit * 24; color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
        }
    }
    Kirigami.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 2
        visible: lista.count === 0
        text: "Todavía no hay operaciones: lo que hagan las herramientas aparecerá aquí"
        icon.name: "view-history"
    }
}
