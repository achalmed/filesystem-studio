// ColoresCategoria — el color de cada categoría de archivo (documentos, imágenes, código, datos, audio y vídeo,
// comprimidos, otros), igual en el mapa, los anillos, la leyenda y las extensiones. Desde el 2026-11-03 lo da la
// PaletaCategorica de gui-comun 3.1 (de aquí salió): el acento del tema girado en séptimos; aquí queda qué número tiene
// cada categoría y su nombre. «Otros» es el gris del texto atenuado; las carpetas, el fondo alterno.
import QtQuick
import org.kde.kirigami as Kirigami
import GuiComun

QtObject {
    readonly property PaletaCategorica paleta: PaletaCategorica {}
    readonly property var orden: ({ documentos: 0, multimedia: 1, imagenes: 3, codigo: 4, datos: 5, comprimidos: 6 })
    function color(categoria) {
        if (categoria === "carpeta") return Kirigami.Theme.alternateBackgroundColor
        if (!(categoria in orden)) return Kirigami.Theme.disabledTextColor
        return paleta.indice(orden[categoria])
    }
    readonly property var nombres: ({ documentos: "Documentos", imagenes: "Imágenes", codigo: "Código", datos: "Datos",
                                      multimedia: "Audio y vídeo", comprimidos: "Comprimidos", otros: "Otros" })
}
