"""Arma la presentación de la sustentación del Avance 6.

Toma de la presentación final las fuentes, las capturas, el paisaje, a Copi, la navegación y
el guion por teclado, y le pone las láminas, los estilos y los globos de laminas.html. Las
imágenes nuevas van incrustadas, así el HTML se abre solo, sin red.

Uso: python3 armar-presentacion.py
"""

import base64
import json
import re
from html import unescape
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ENTREGAS = AQUI.parent
BASE = ENTREGAS / "presentacion-final" / "Acopio - Presentación.html"
SALIDA = AQUI / "Acopio - Sustentación Avance 6.html"
EVIDENCIA = ENTREGAS / "avance-6-sprint-3" / "evidencia"
DIAGRAMAS = ENTREGAS.parent / "assets" / "diagramas"
IMAGENES = {
    "codo": EVIDENCIA / "carga" / "codo.png",
    "entrega": EVIDENCIA / "entrega.png",
    "hu01": EVIDENCIA / "review" / "review-hu01-ficha-redacopio.png",
    "hu04": EVIDENCIA / "review" / "review-hu04-entrada.png",
    "hu05": EVIDENCIA / "review" / "review-hu05-inventario.png",
    "hu07-seguimiento": EVIDENCIA / "review" / "review-hu07-seguimiento.png",
    "componentes": DIAGRAMAS / "arquitectura-05-componentes-y-conectores.png",
    "despliegue": DIAGRAMAS / "arquitectura-06-despliegue.png",
}


def entre(texto, inicio, fin):
    i = texto.index(inicio) + len(inicio)
    return texto[i : texto.index(fin, i)]


def incrustar(texto):
    def dato(m):
        ruta = IMAGENES[m.group(2)]  # KeyError si una lámina nombra una imagen sin declarar
        return m.group(1) + "data:image/png;base64," + base64.b64encode(ruta.read_bytes()).decode()

    return re.sub(r'(src="|url\()@([\w-]+)', dato, texto)


def main():
    base = BASE.read_text(encoding="utf-8")
    fuente = re.sub(r"<!--.*?-->", "", (AQUI / "laminas.html").read_text(encoding="utf-8"), flags=re.S)

    estilos = entre(fuente, "<style>", "</style>")
    guion = json.loads(entre(fuente, '<script type="application/json" id="guion">', "</script>"))
    laminas = fuente[fuente.index("<section") : fuente.rindex("</section>") + len("</section>")]
    titulos = re.findall(r'aria-label="Diapositiva (\d+) de (\d+): ([^"]+)"', laminas)

    # El paisaje de la original tiene un objeto por parada: las láminas deben ser las mismas.
    paradas = base.count('href="#')
    assert len(titulos) == len(guion) == paradas, (len(titulos), len(guion), paradas)
    assert all(int(n) == k + 1 and int(t) == paradas for k, (n, t, _) in enumerate(titulos))
    assert "—" not in fuente and "–" not in fuente, "R-02: sin rayas en el texto"

    nav = "".join(f'<a href="#{n}" aria-label="Diapositiva {n}: {t}" title="{t}"></a>' for n, _, t in titulos)
    inicio = base[: base.index("<section")]
    inicio = inicio.replace("</style>", estilos + "</style>", 1)
    inicio = inicio.replace("<title>Acopio: presentación</title>", "<title>Acopio: sustentación del Avance 6</title>", 1)
    copi = base[base.index('<div class="guia">') : base.index("<nav")]
    resto = base[base.index('<div class="camara">') :]
    resto, cambios = re.subn(
        r"const GUION=.*?;let actual",
        lambda _: "const GUION=" + json.dumps(guion, ensure_ascii=False) + ";let actual",
        resto,
        count=1,
        flags=re.S,
    )
    assert cambios == 1, "no encontré el guion de Copi en la presentación final"

    html = inicio + incrustar(laminas) + copi + f'<nav aria-label="Diapositivas">{nav}</nav>' + resto
    assert "@" not in re.sub(r"data:[^\"')]+", "", entre(html, "<body>", "<script>")).replace("@media", "")
    SALIDA.write_text(html, encoding="utf-8")
    print(f"{SALIDA.name}: {len(titulos)} láminas, {len(html) / 1e6:.1f} MB")
    for n, _, t in titulos:
        print(f"  {n}. {unescape(t)}")


if __name__ == "__main__":
    main()
