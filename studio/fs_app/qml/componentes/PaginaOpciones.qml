// PaginaOpciones — una página de Opciones de los detalles: un formulario desplazable con márgenes y el pie de botones.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

QQC2.ScrollView {
    id: pagina
    property bool conAplicar: true
    default property alias contenido: formulario.data
    contentWidth: availableWidth
    QQC2.ScrollBar.horizontal.policy: QQC2.ScrollBar.AlwaysOff
    ColumnLayout {
        width: pagina.availableWidth - Kirigami.Units.largeSpacing * 2
        x: Kirigami.Units.largeSpacing
        y: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.largeSpacing
        Kirigami.FormLayout { id: formulario; Layout.fillWidth: true }
        BotonesHerramienta { conAplicar: pagina.conAplicar }
        Item { Layout.preferredHeight: Kirigami.Units.largeSpacing }
    }
}
