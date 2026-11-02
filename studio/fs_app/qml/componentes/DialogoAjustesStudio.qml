// DialogoAjustesStudio — «Configurar Filesystem Studio…» (Ctrl+Mayús+,): General, Carpetas favoritas y Exclusiones.
// Las mismas claves de QSettings que 1.x; idioma, tema, iconos e hilos ya no se configuran (no hacían nada).
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kirigamiaddons.formcard as FormCard
import GuiComun

DialogoAjustes {
    id: dialogo
    title: "Configurar Filesystem Studio"
    readonly property var a: studio.ajustes
    modulos: [
        { titulo: "General", icono: "configure", pagina: paginaGeneral },
        { titulo: "Carpetas favoritas", icono: "folder-favorites", pagina: paginaFavoritas },
        { titulo: "Exclusiones", icono: "view-filter", pagina: paginaExclusiones }
    ]
    onGuardado: { dialogo.a.guardar(); ventana.mensajes.mostrar("Preferencias guardadas.", "positivo") }

    Component {
        id: paginaGeneral
        ColumnLayout {
            function guardar() { dialogo.a.profundidad = profundidad.value; dialogo.a.formato = formato.currentText; dialogo.a.carpetaReportes = reportes.texto; dialogo.a.carpetaTemporal = temporal.texto }
            FormCard.FormHeader { title: "Árbol y exportación" }
            FormCard.FormCard {
                FormCard.FormSpinBoxDelegate { id: profundidad; label: "Profundidad predeterminada"; from: 1; to: 50; value: dialogo.a.profundidad }
                FormCard.FormComboBoxDelegate { id: formato; text: "Formato de exportación"; model: ["csv", "json", "md", "xlsx"]; currentIndex: Math.max(0, ["csv", "json", "md", "xlsx"].indexOf(dialogo.a.formato)) }
            }
            FormCard.FormHeader { title: "Carpetas" }
            FormCard.FormCard {
                FormCard.AbstractFormDelegate {
                    background: null
                    contentItem: RowLayout {
                        QQC2.Label { text: "Reportes:" }
                        CampoRuta { id: reportes; Layout.fillWidth: true; texto: dialogo.a.carpetaReportes; nombreAccesible: "Carpeta de reportes" }
                    }
                }
                FormCard.AbstractFormDelegate {
                    background: null
                    contentItem: RowLayout {
                        QQC2.Label { text: "Temporal:" }
                        CampoRuta { id: temporal; Layout.fillWidth: true; texto: dialogo.a.carpetaTemporal; nombreAccesible: "Carpeta temporal" }
                    }
                }
            }
        }
    }
    Component {
        id: paginaFavoritas
        ColumnLayout {
            function guardar() {}
            FormCard.FormHeader { title: "Carpetas favoritas (panel de navegación)" }
            FormCard.FormCard {
                Repeater {
                    model: dialogo.a.favoritas
                    delegate: FormCard.AbstractFormDelegate {
                        required property int index
                        required property string ruta
                        background: null
                        contentItem: RowLayout {
                            Kirigami.Icon { source: "folder-favorites"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                            QQC2.Label { text: ruta; Layout.fillWidth: true; elide: Text.ElideMiddle }
                            QQC2.ToolButton { icon.name: "list-remove"; text: "Quitar"; display: QQC2.AbstractButton.IconOnly; Accessible.name: text; QQC2.ToolTip.text: text; QQC2.ToolTip.visible: hovered; onClicked: dialogo.a.quitarFavorita(index) }
                        }
                    }
                }
                FormCard.FormTextDelegate { visible: dialogo.a.favoritas.filas === 0; text: "Sin favoritas: añade una abajo o con Ctrl+D sobre la carpeta de trabajo." }
                FormCard.AbstractFormDelegate {
                    background: null
                    contentItem: RowLayout {
                        CampoRuta { id: nueva; Layout.fillWidth: true; marcador: "Carpeta que añadir…"; nombreAccesible: "Carpeta favorita nueva"; onAceptada: t => { dialogo.a.anadirFavorita(t); texto = "" } }
                        QQC2.Button { text: "Añadir"; icon.name: "list-add"; enabled: nueva.texto !== ""; onClicked: { dialogo.a.anadirFavorita(nueva.texto); nueva.texto = "" } }
                    }
                }
            }
        }
    }
    Component {
        id: paginaExclusiones
        ColumnLayout {
            function guardar() { dialogo.a.excluirCarpetas = carpetas.text; dialogo.a.excluirArchivos = archivos.text }
            FormCard.FormHeader { title: "Carpetas excluidas por defecto (una por línea)" }
            FormCard.FormCard {
                FormCard.AbstractFormDelegate { background: null; contentItem: QQC2.TextArea { id: carpetas; text: dialogo.a.excluirCarpetas; font: Kirigami.Theme.fixedWidthFont; Layout.fillWidth: true; implicitHeight: Kirigami.Units.gridUnit * 8; Accessible.name: "Carpetas excluidas" } }
            }
            FormCard.FormHeader { title: "Patrones de archivo excluidos por defecto (uno por línea)" }
            FormCard.FormCard {
                FormCard.AbstractFormDelegate { background: null; contentItem: QQC2.TextArea { id: archivos; text: dialogo.a.excluirArchivos; font: Kirigami.Theme.fixedWidthFont; Layout.fillWidth: true; implicitHeight: Kirigami.Units.gridUnit * 8; Accessible.name: "Patrones excluidos" } }
            }
            FormCard.FormTextDelegate { text: "Son los valores iniciales de la estructura (árbol) y de «Enlazar copias de un nombre»; el análisis del espacio no excluye nada: cuenta todo lo que ocupa." }
        }
    }
}
