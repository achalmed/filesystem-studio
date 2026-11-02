// Propiedades — la pestaña Selección de Explorar: las propiedades del elemento (ruta, tipo, tamaño, inodo, enlaces,
// permisos, propietario, fechas), lo que era el diálogo de propiedades; y las acciones sobre él.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

QQC2.ScrollView {
    id: pagina
    readonly property var ex: studio.explorador
    contentWidth: availableWidth
    QQC2.ScrollBar.horizontal.policy: QQC2.ScrollBar.AlwaysOff
    ColumnLayout {
        width: pagina.availableWidth - Kirigami.Units.largeSpacing * 2
        x: Kirigami.Units.largeSpacing
        y: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.largeSpacing
        Kirigami.PlaceholderMessage {
            Layout.fillWidth: true
            visible: pagina.ex.rutaSeleccionada === ""
            text: "Selecciona un archivo o carpeta"
            explanation: "Doble clic en una carpeta la hace carpeta de trabajo; en un archivo, lo abre con el sistema."
            icon.name: "document-properties"
        }
        Kirigami.FormLayout {
            Layout.fillWidth: true
            visible: pagina.ex.rutaSeleccionada !== ""
            Repeater {
                model: pagina.ex.propiedades
                delegate: QQC2.Label {
                    required property var modelData
                    Kirigami.FormData.label: modelData.etiqueta + ":"
                    text: modelData.valor
                    wrapMode: Text.WrapAnywhere
                    Layout.fillWidth: true
                    Accessible.name: modelData.etiqueta + ": " + modelData.valor
                }
            }
        }
        RowLayout {
            visible: pagina.ex.rutaSeleccionada !== ""
            Layout.fillWidth: true
            spacing: Kirigami.Units.smallSpacing
            Item { Layout.fillWidth: true }
            BotonAccion { accion: studio.acciones.accion("explorar.usar") }
            BotonAccion { accion: studio.acciones.accion("archivo.copiar") }
            BotonAccion { accion: studio.acciones.accion("explorar.favorita"); conTexto: false }
        }
    }
}
