// ColoresCategoria — el color de cada categoría de archivo (documentos, imágenes, código, datos, audio y vídeo,
// comprimidos, otros), igual en el mapa, la leyenda y las extensiones. Se deriva del acento del tema
// (Kirigami.Theme.highlightColor): su tono girado en séptimos, con su misma saturación y una luminosidad media, así
// salen siete colores distintos y en armonía en claro y en oscuro (el esquema oscuro de Lliphi solo trae rojo, naranja y
// verde entre sus colores semánticos). «Otros» es el gris del texto atenuado; las carpetas, el fondo alterno.
import QtQuick
import org.kde.kirigami as Kirigami

QtObject {
    readonly property color acento: Kirigami.Theme.highlightColor
    readonly property var orden: ({ documentos: 0, multimedia: 1, imagenes: 3, codigo: 4, datos: 5, comprimidos: 6 })
    function color(categoria) {
        if (categoria === "carpeta") return Kirigami.Theme.alternateBackgroundColor
        if (!(categoria in orden)) return Kirigami.Theme.disabledTextColor
        const h = acento.hslHue < 0 ? 0 : acento.hslHue
        const s = Math.max(0.45, Math.min(0.75, acento.hslSaturation))
        return Qt.hsla((h + orden[categoria] / 7) % 1, s, 0.55, 1)
    }
    readonly property var nombres: ({ documentos: "Documentos", imagenes: "Imágenes", codigo: "Código", datos: "Datos",
                                      multimedia: "Audio y vídeo", comprimidos: "Comprimidos", otros: "Otros" })
}
