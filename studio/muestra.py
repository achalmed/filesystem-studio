#!/usr/bin/python3
"""studio/muestra.py — una carpeta de muestra para las capturas y las pruebas de interfaz de Filesystem Studio:
inventada, en una carpeta temporal (unos 12 MB): un proyecto de investigación con datos, figuras, capítulos, audio,
copias duplicadas, un conjunto de hardlinks, enlaces simbólicos (uno roto) y una segunda versión para comparar. Nada
toca los archivos del autor.

    /usr/bin/python3 studio/muestra.py <carpeta>      # crea <carpeta>/Documentos/proyecto-consumo y …-v2
"""

from __future__ import annotations

import os
import random
import shutil
import sys
from pathlib import Path


def _bytes(n: int, semilla: int) -> bytes:
    r = random.Random(semilla)
    return bytes(r.getrandbits(8) for _ in range(n)) if n < 200_000 else os.urandom(n)


def crear(base: Path) -> Path:
    p = base / "Documentos" / "proyecto-consumo"
    for d in ("datos/crudos", "datos/procesados", "figuras", "capitulos", "bibliografia", "entrevistas/audio",
              "presentacion", "codigo", "respaldo"):
        (p / d).mkdir(parents=True, exist_ok=True)
    (p / "datos/crudos/enaho-2024-modulo34.csv").write_bytes(_bytes(3_200_000, 1))
    (p / "datos/crudos/enaho-2023-modulo34.csv").write_bytes(_bytes(2_100_000, 2))
    (p / "datos/procesados/panel-hogares.parquet").write_bytes(_bytes(1_400_000, 3))
    (p / "datos/procesados/diccionario.csv").write_text("variable,etiqueta\ngasto,Gasto del hogar\n" * 400, encoding="utf-8")
    for i in range(1, 7):
        (p / f"figuras/figura-{i}.png").write_bytes(_bytes(90_000 * i, 10 + i))
    (p / "figuras/mapa-regiones.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'>" + "<rect/>" * 3000 + "</svg>", encoding="utf-8")
    for i in range(1, 5):
        (p / f"capitulos/capitulo-{i}.tex").write_text(f"\\chapter{{Capítulo {i}}}\n" + "El consumo de los hogares. " * 900, encoding="utf-8")
    (p / "capitulos/main.tex").write_text("\\documentclass{book}\n\\begin{document}\n\\end{document}\n", encoding="utf-8")
    (p / "bibliografia/referencias.bib").write_text("@book{deaton1992, year={1992}}\n" * 300, encoding="utf-8")
    (p / "entrevistas/audio/entrevista-01.ogg").write_bytes(_bytes(1_800_000, 30))
    (p / "entrevistas/audio/entrevista-02.ogg").write_bytes(_bytes(1_300_000, 31))
    (p / "entrevistas/transcripcion-01.md").write_text("# Entrevista 1\n\n" + "Respuesta. " * 800, encoding="utf-8")
    (p / "presentacion/defensa.pdf").write_bytes(_bytes(700_000, 40))
    (p / "codigo/modelo.py").write_text("import pandas as pd\n" * 200, encoding="utf-8")
    (p / "codigo/graficos.R").write_text("library(ggplot2)\n" * 150, encoding="utf-8")
    (p / "notas.zip").write_bytes(_bytes(400_000, 50))
    # duplicados por contenido: copias olvidadas
    shutil.copy2(p / "datos/crudos/enaho-2023-modulo34.csv", p / "respaldo/enaho-2023-modulo34 (copia).csv")
    shutil.copy2(p / "presentacion/defensa.pdf", p / "respaldo/defensa-final.pdf")
    shutil.copy2(p / "presentacion/defensa.pdf", p / "presentacion/defensa (1).pdf")
    shutil.copy2(p / "figuras/figura-3.png", p / "capitulos/figura-3.png")
    # un conjunto de hardlinks (el mismo archivo con tres nombres) y enlaces simbólicos, uno roto
    (p / "bibliografia/estilo.csl").write_text("<style/>\n" * 2000, encoding="utf-8")
    for destino in ("capitulos/estilo.csl", "presentacion/estilo.csl"):
        os.link(p / "bibliografia/estilo.csl", p / destino)
    os.symlink("../datos/procesados/panel-hogares.parquet", p / "codigo/panel.parquet")
    os.symlink("/media/disco-externo/encuesta-2022.csv", p / "datos/crudos/encuesta-2022.csv")
    # la segunda versión, para comparar: una copia con cambios
    v2 = base / "Documentos" / "proyecto-consumo-v2"
    shutil.copytree(p, v2, symlinks=True)
    (v2 / "capitulos/capitulo-4.tex").write_text("\\chapter{Capítulo 4}\nReescrito tras la revisión.\n", encoding="utf-8")
    (v2 / "capitulos/capitulo-5.tex").write_text("\\chapter{Capítulo 5}\nNuevo.\n", encoding="utf-8")
    os.remove(v2 / "notas.zip")
    shutil.rmtree(v2 / "respaldo")
    return p


if __name__ == "__main__":
    print(crear(Path(sys.argv[1]).resolve()))
