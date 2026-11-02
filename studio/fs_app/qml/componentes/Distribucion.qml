// Distribucion — Extensiones › Distribución: las diez extensiones más frecuentes (y «otras») como barras
// proporcionales con el color de realce del tema; lo que era el gráfico de la página de Widgets.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

ListView {
    id: lista
    clip: true
    model: studio.extensiones.distribucion
    topMargin: Kirigami.Units.largeSpacing
    QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
    delegate: Item {
        id: fila
        required property string nombre
        required property real porcentaje
        required property string texto
        width: ListView.view.width
        height: Kirigami.Units.gridUnit * 2
        Accessible.name: nombre + ": " + texto
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: Kirigami.Units.largeSpacing
            anchors.rightMargin: Kirigami.Units.largeSpacing
            spacing: Kirigami.Units.smallSpacing
            QQC2.Label { text: fila.nombre; Layout.preferredWidth: Kirigami.Units.gridUnit * 6; elide: Text.ElideRight; font.family: Kirigami.Theme.fixedWidthFont.family }
            Item {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 0.8
                Rectangle { anchors.fill: parent; color: Kirigami.Theme.alternateBackgroundColor; radius: Kirigami.Units.cornerRadius }
                Rectangle { height: parent.height; width: Math.max(2, parent.width * fila.porcentaje / 100); color: Kirigami.Theme.highlightColor; radius: Kirigami.Units.cornerRadius }
            }
            QQC2.Label { text: fila.texto; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor; Layout.preferredWidth: Kirigami.Units.gridUnit * 6; horizontalAlignment: Text.AlignRight }
        }
    }
    Kirigami.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 2
        visible: lista.count === 0
        text: "Escanea la carpeta (F5) para ver su distribución"
        icon.name: "office-chart-bar"
    }
}
