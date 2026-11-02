// ColoresCategoria — el color de cada categoría de archivo (documentos, imágenes, código, datos, audio y vídeo,
// comprimidos, otros) tomado del tema (Kirigami.Theme), igual en el mapa, la leyenda y las extensiones. Ninguno propio.
import QtQuick
import org.kde.kirigami as Kirigami

QtObject {
    function color(categoria) {
        switch (categoria) {
        case "documentos": return Kirigami.Theme.highlightColor
        case "imagenes": return Kirigami.Theme.positiveTextColor
        // dos mezclas de colores del tema, para que código y datos no se confundan con documentos (todos derivan del tema)
        case "codigo": return Qt.tint(Kirigami.Theme.neutralTextColor, Qt.alpha(Kirigami.Theme.positiveTextColor, 0.55))
        case "datos": return Qt.tint(Kirigami.Theme.negativeTextColor, Qt.alpha(Kirigami.Theme.highlightColor, 0.6))
        case "multimedia": return Kirigami.Theme.neutralTextColor
        case "comprimidos": return Kirigami.Theme.negativeTextColor
        case "carpeta": return Kirigami.Theme.alternateBackgroundColor
        default: return Kirigami.Theme.disabledTextColor
        }
    }
    readonly property var nombres: ({ documentos: "Documentos", imagenes: "Imágenes", codigo: "Código", datos: "Datos",
                                      multimedia: "Audio y vídeo", comprimidos: "Comprimidos", otros: "Otros" })
}
