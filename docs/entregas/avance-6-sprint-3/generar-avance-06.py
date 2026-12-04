# -*- coding: utf-8 -*-
"""Genera el Word del Avance 6 (Sprint 3) con el formato del Avance 1.

El texto sale de avance-06-sprint3.md, desde «## 1. Incremento funcional» hasta el
final; lo de antes es el tablero de trabajo y no va al Word. Las imágenes del Markdown
(`![pie](ruta)`) entran como figuras y un párrafo que empieza con «Pendiente:» sale como
recuadro. Además usa evidencia/backlog.png, seguimiento.png y entrega.png si existen
(capturas del equipo; mientras falten, el Word deja un recuadro que dice qué va ahí).
Usa «Avance 1 - Sprint 0 - Acopio.docx» como plantilla: estilos, márgenes y pie.

Uso: python generar-avance-06.py   (desde docs/entregas/avance-6-sprint-3; requiere python-docx)
Después se corre unificar-avances.py para el Word que va a OneDrive.
"""
import copy
import re
import struct
from pathlib import Path

import docx
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
DOCS = AQUI.parents[1]
PLANTILLA = AQUI.parent / "avance-1-sprint-0" / "Avance 1 - Sprint 0 - Acopio.docx"
SALIDA = AQUI / "Avance 6 - Sprint 3 - Acopio.docx"
EVIDENCIA = AQUI / "evidencia"
NOTA = (AQUI / "avance-06-sprint3.md").read_text(encoding="utf-8")
REPO = "https://github.com/Proyecto-IngSoftware/acopio"

MARCA = "0F6E6E"
TINTA_2 = RGBColor(0x57, 0x53, 0x4E)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)

# ── Documento a partir de la plantilla, vacío pero con su pie y sus estilos ──
doc = docx.Document(str(PLANTILLA))
body = doc.element.body
refs = [copy.deepcopy(e) for e in doc.sections[0]._sectPr
        if e.tag in (qn("w:headerReference"), qn("w:footerReference"))]
final = body.find(qn("w:sectPr"))
for el in list(body):
    if el is not final:
        body.remove(el)
for e in list(final):
    if e.tag in (qn("w:headerReference"), qn("w:footerReference")):
        final.remove(e)
for i, r in enumerate(refs):
    final.insert(i, r)


def orientar(sec, horizontal):
    ancho, alto = sec.page_width, sec.page_height
    if (horizontal and ancho < alto) or (not horizontal and ancho > alto):
        sec.page_width, sec.page_height = alto, ancho
    sec.orientation = WD_ORIENT.LANDSCAPE if horizontal else WD_ORIENT.PORTRAIT


def util(sec):
    """Ancho y alto útiles en cm."""
    return ((sec.page_width - sec.left_margin - sec.right_margin) / 360000,
            (sec.page_height - sec.top_margin - sec.bottom_margin) / 360000)


def nueva_seccion(horizontal):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    orientar(sec, horizontal)
    return sec


orientar(doc.sections[-1], False)
# Fija Arial y quita *Theme para que Word no sustituya la fuente (docx-extras §6)
for nombre_estilo in ("Normal", "Title", "Heading 1", "Heading 2", "Heading 3", "Vineta", "Metadatos"):
    if nombre_estilo in doc.styles:
        st = doc.styles[nombre_estilo]
        st.font.name = "Arial"
        rPr = st._element.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.insert(0, rFonts)
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:csTheme"):
            rFonts.attrib.pop(qn(attr), None)
        for attr in ("w:ascii", "w:hAnsi", "w:cs"):
            rFonts.set(qn(attr), "Arial")
doc.styles["Normal"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
doc.styles["Normal"].paragraph_format.space_after = Pt(6)
doc.styles["Vineta"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

# ── Texto con formato en línea: **negrita**, *cursiva*, `código`, [enlace](url) ──
TOKEN = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|<https?://[^>]+>|\*[^*\s][^*]*\*)")


def escribir(p, texto, tam=None, color=None, negrita=False):
    texto = re.sub(r"\s*\n\s*", " ", texto).strip()
    for trozo in TOKEN.split(texto):
        if not trozo:
            continue
        estilo = {}
        if trozo.startswith("**"):
            trozo, estilo = trozo[2:-2].replace("`", ""), {"b": True}
        elif trozo.startswith("`"):
            trozo, estilo = trozo[1:-1], {"code": True}
        elif trozo.startswith("["):
            trozo = re.match(r"\[([^\]]+)\]", trozo).group(1)
        elif trozo.startswith("<http"):
            trozo = trozo[1:-1]
        elif trozo.startswith("*") and trozo.endswith("*") and len(trozo) > 2:
            trozo, estilo = trozo[1:-1], {"i": True}
        r = p.add_run(trozo)
        if negrita or estilo.get("b"):
            r.bold = True
        if estilo.get("i"):
            r.italic = True
        if estilo.get("code"):
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
            r.font.size = Pt((tam or 11) - 1.5)
        elif tam:
            r.font.size = Pt(tam)
        if color is not None:
            r.font.color.rgb = color
    return p


def parrafo(texto, estilo=None, **kw):
    p = doc.add_paragraph(style=estilo) if estilo else doc.add_paragraph()
    return escribir(p, texto, **kw)


def titulo(texto, nivel):
    return doc.add_paragraph(texto, style=f"Heading {nivel}")


def vineta(texto, marca="•  "):
    p = doc.add_paragraph(style="Vineta")
    p.add_run(marca)
    return escribir(p, texto)


def metadato(etiqueta, valor):
    p = doc.add_paragraph(style="Metadatos")
    p.add_run(f"{etiqueta}: ").bold = True
    escribir(p, valor)


def salto_pagina():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ── Tablas con el formato del Avance 1 ───────────────────────────────────────
def sombrear(celda, color):
    tcPr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def fijar_ancho_celda(celda, cm):
    tcPr = celda._tc.get_or_add_tcPr()
    for viejo in tcPr.findall(qn("w:tcW")):
        tcPr.remove(viejo)
    tcW = OxmlElement("w:tcW")
    tcW.set(qn("w:w"), str(int(round(cm * 567))))
    tcW.set(qn("w:type"), "dxa")
    tcPr.append(tcW)


def estilizar_tabla(t, anchos):
    t.autofit = False
    tblPr = t._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout", "w:tblBorders", "w:tblCellMar"):
        for viejo in tblPr.findall(qn(tag)):
            tblPr.remove(viejo)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(int(round(sum(anchos) * 567))))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    borders = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), "D6D3D1")
        borders.append(b)
    tblPr.append(borders)
    mar = OxmlElement("w:tblCellMar")
    for lado, val in (("top", "55"), ("bottom", "55"), ("left", "95"), ("right", "95")):
        m = OxmlElement(f"w:{lado}")
        m.set(qn("w:w"), val)
        m.set(qn("w:type"), "dxa")
        mar.append(m)
    tblPr.append(mar)
    tblGrid = t._tbl.tblGrid
    for viejo in list(tblGrid):
        tblGrid.remove(viejo)
    for w in anchos:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(int(round(w * 567))))
        tblGrid.append(col)


def tabla(filas, anchos, centradas=(), tam=8, relleno_fila=None):
    t = doc.add_table(rows=len(filas), cols=len(filas[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    estilizar_tabla(t, anchos)
    for i, fila in enumerate(filas):
        trPr = t.rows[i]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for j, texto in enumerate(fila):
            celda = t.cell(i, j)
            fijar_ancho_celda(celda, anchos[j])
            p = celda.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 or j in centradas else WD_ALIGN_PARAGRAPH.LEFT
            if i == 0:
                sombrear(celda, MARCA)
                escribir(p, texto, tam=tam, color=BLANCO, negrita=True)
            else:
                escribir(p, texto, tam=tam)
                if relleno_fila and relleno_fila(i):
                    sombrear(celda, "E6F4F4")
                elif i % 2 == 0:
                    sombrear(celda, "F8FAFA")
    encabezado = t.rows[0]._tr.get_or_add_trPr()
    encabezado.append(OxmlElement("w:tblHeader"))
    p_sep = doc.add_paragraph()
    p_sep.paragraph_format.space_before = Pt(0)
    p_sep.paragraph_format.space_after = Pt(2)
    return t


def recuadro(texto):
    """Lugar reservado para una captura que todavía no existe."""
    ancho = util(doc.sections[-1])[0]
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    estilizar_tabla(t, [ancho])
    celda = t.cell(0, 0)
    fijar_ancho_celda(celda, ancho)
    sombrear(celda, "FFF4E5")
    p = celda.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    escribir(p, texto, tam=9, negrita=True)
    p_sep = doc.add_paragraph()
    p_sep.paragraph_format.space_before = Pt(0)
    p_sep.paragraph_format.space_after = Pt(2)


# ── Figuras ──────────────────────────────────────────────────────────────────
n_figura = 0


def tam_png(ruta):
    with open(ruta, "rb") as f:
        cabecera = f.read(24)
    return struct.unpack(">II", cabecera[16:24])


def figura(ruta, pie, alto_max=None):
    global n_figura
    n_figura += 1
    w, h = tam_png(ruta)
    ancho_util, alto_util = util(doc.sections[-1])
    alto_max = alto_max or alto_util - 4.5  # deja sitio al título y al párrafo que la presentan
    ancho = min(ancho_util, alto_max * w / h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(ruta), width=Cm(ancho))
    if not pie:
        p.paragraph_format.space_after = Pt(10)
        n_figura -= 1
        return
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(f"Figura {n_figura}. ")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(9), TINTA_2
    escribir(c, pie, tam=9, color=TINTA_2)


def galeria(imagenes, por_fila=3):
    """Capturas de teléfono en filas de `por_fila`, cada una con su pie, en una tabla sin bordes."""
    global n_figura
    # El texto que presenta la galería no queda solo al pie de una página
    if doc.paragraphs:
        doc.paragraphs[-1].paragraph_format.keep_with_next = True
    ancho_util = util(doc.sections[-1])[0]
    ancho_celda = ancho_util / por_fila
    for i in range(0, len(imagenes), por_fila):
        fila = imagenes[i:i + por_fila]
        t = doc.add_table(rows=1, cols=por_fila)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for j, (pie, ruta) in enumerate(fila):
            n_figura += 1
            celda = t.rows[0].cells[j]
            celda.width = Cm(ancho_celda)
            p = celda.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(str(ruta), width=Cm(ancho_celda - 0.8))
            c = celda.add_paragraph()
            c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = c.add_run(f"Figura {n_figura}. ")
            r.bold, r.font.size, r.font.color.rgb = True, Pt(8), TINTA_2
            escribir(c, pie, tam=8, color=TINTA_2)
        # La fila no se parte entre páginas
        trPr = t.rows[0]._tr.get_or_add_trPr()
        no_partir_fila = OxmlElement("w:cantSplit")
        no_partir_fila.set(qn("w:val"), "true")
        trPr.append(no_partir_fila)
        doc.add_paragraph().paragraph_format.space_after = Pt(4)


def captura_o_recuadro(nombre, pie, falta, alto_max=None):
    ruta = EVIDENCIA / nombre
    if ruta.exists():
        figura(ruta, pie, alto_max)
    else:
        recuadro(f"Pendiente: {falta}")


# ── Markdown de la bóveda → bloques del documento ────────────────────────────
def bloques_md(md):
    """Devuelve [(tipo, dato)]: h2, h3, h4, p, ul, ol, tabla. Omite código, citas y comentarios."""
    salida, parr, lista, tipo_lista, tabla_md = [], [], [], None, []
    en_codigo = False

    def cerrar():
        nonlocal parr, lista, tipo_lista, tabla_md
        if parr:
            salida.append(("p", " ".join(parr)))
        if lista:
            salida.append((tipo_lista, lista))
        if tabla_md:
            salida.append(("tabla", tabla_md))
        parr, lista, tipo_lista, tabla_md = [], [], None, []

    for linea in re.sub(r"<!--.*?-->", "", md, flags=re.S).split("\n"):
        if linea.startswith("```"):
            cerrar()
            en_codigo = not en_codigo
            continue
        if en_codigo:
            continue
        s = linea.strip()
        if not s or s == "---":
            cerrar()
            continue
        if s.startswith(">"):
            continue
        m = re.match(r"^!\[(.*)\]\((.+)\)$", s)
        if m:
            cerrar()
            salida.append(("img", (m.group(1), m.group(2))))
            continue
        m = re.match(r"^(#{2,4}) (.+)$", s)
        if m:
            cerrar()
            salida.append((f"h{len(m.group(1))}", m.group(2).replace("`", "")))
            continue
        if s.startswith("|"):
            if parr or lista:
                cerrar()
            tabla_md.append(s)
            continue
        if tabla_md:
            cerrar()
        m = re.match(r"^(- |\d+\. )(.*)$", s)
        if m and not linea.startswith("  "):
            if parr:
                salida.append(("p", " ".join(parr)))
                parr = []
            tipo = "ul" if m.group(1) == "- " else "ol"
            if lista and tipo != tipo_lista:
                cerrar()
            tipo_lista = tipo
            lista.append(m.group(2))
            continue
        if lista and linea.startswith("  "):
            lista[-1] += " " + s
            continue
        parr.append(s)
    cerrar()
    return salida


def filas_tabla(lineas):
    filas, centradas = [], set()
    for l in lineas:
        celdas = [c.strip() for c in l.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c) for c in celdas if c):
            centradas = {j for j, c in enumerate(celdas) if c.startswith(":") and c.endswith(":")}
            continue
        filas.append(celdas)
    return filas, centradas


def anchos_para(filas):
    n = len(filas[0])
    ancho = util(doc.sections[-1])[0]
    cab = " ".join(filas[0]).lower()
    if n == 6 and "escenario" in cab:
        return [2.35, 2.8, 2.8, 3.15, 3.15, ancho - 14.25]
    if n == 4 and "integrante" in cab:
        return [2.2, (ancho - 2.2) * 0.36, (ancho - 2.2) * 0.34, (ancho - 2.2) * 0.30]
    if n == 4 and "cambio" in cab:
        return [ancho - 8.4, 2.0, 4.2, 2.2]
    if n == 4 and "suite" in cab:
        return [ancho - 8.2, 4.2, 2.0, 2.0]
    if n == 3 and "historia" in cab:
        return [4.1, 2.0, ancho - 6.1]
    if n == 3 and "recorrido" in cab:
        return [3.5, ancho - 6.9, 3.4]
    if n == 3 and "suite" in cab:
        return [4.4, 4.1, ancho - 8.5]
    if n == 2:
        col1 = 4.2 if ancho > 20 else 3.6
        return [col1, ancho - col1]
    return [ancho / n] * n


def volcar_md(md, nivel_base=1, alto_img=None):
    """Vuelca Markdown. «## X» queda en el nivel `nivel_base`, «###» uno más abajo."""
    md = re.sub(r"<(https?://[^>]+)>", r"[\1](\1)", md)
    bloques = bloques_md(md)
    capturas = []

    def soltar():
        # Las capturas seguidas van en galería; un diagrama, solo y a todo el ancho
        if capturas:
            galeria(capturas)
            capturas.clear()

    for idx, (tipo, dato) in enumerate(bloques):
        siguiente = bloques[idx + 1][0] if idx + 1 < len(bloques) else None
        # Los diagramas y el gráfico del codo van solos y a todo el ancho
        if tipo == "img" and "assets/diagramas" not in dato[1] and "codo" not in dato[1]:
            capturas.append((dato[0], AQUI / dato[1]))
            continue
        soltar()
        if tipo in ("h2", "h3", "h4"):
            titulo(dato, min(3, nivel_base + int(tipo[1]) - 2))
        elif tipo == "img":
            figura(AQUI / dato[1], dato[0], alto_max=alto_img)
        elif tipo == "p" and dato.startswith("Pendiente:"):
            recuadro(dato)
        elif tipo == "p":
            p = parrafo(dato)
            # Evita dejar un título de subsección o nota introductoria huérfana al final de página
            anterior = bloques[idx - 1][0] if idx > 0 else None
            if siguiente in ("tabla", "img") or (len(dato) < 120 and siguiente == "p" and (anterior in ("h2", "h3", "h4") or dato.startswith("**"))):
                p.paragraph_format.keep_with_next = True
        elif tipo == "ul":
            for item in dato:
                vineta(item)
        elif tipo == "ol":
            for k, item in enumerate(dato, 1):
                vineta(item, f"{k}. ")
        elif tipo == "tabla":
            filas, centradas = filas_tabla(dato)
            tam = 7.5 if len(filas[0]) >= 6 else 8.5
            tabla(filas, anchos_para(filas), centradas, tam=tam)
    soltar()


# ── Partes de la nota ────────────────────────────────────────────────────────
# El título va al inicio de una línea; la introducción de la nota lo cita entre comillas
cuerpo = NOTA[NOTA.index("\n## 1. Incremento funcional") + 1:]


def parte(desde, hasta=None):
    i = cuerpo.index(desde)
    j = cuerpo.index(hasta, i) if hasta else len(cuerpo)
    return cuerpo[i:j]


# ═════════════════════════════════════════════════════════════════════════════
# Portada
# ═════════════════════════════════════════════════════════════════════════════
p_titulo = doc.add_paragraph("Avance de proyecto #6 · Sprint 3: pruebas, entrega y despliegue", style="Title")
p_titulo.paragraph_format.space_before = Pt(36)
metadato("Asignatura", "Ingeniería de Software I")
metadato("Docente", "Juan Pablo Bustamante Moreno")
metadato("Institución", "Escuela Tecnológica Instituto Técnico Central (ETITC)")
metadato("Integrantes", "Joseph · Brayan · Alejandra · Michael")
metadato("Sprint", "3 · del 26 de octubre al 22 de noviembre de 2026; entrega el 4 de diciembre")
metadato("Versión", "1.1.2 (base del sprint: 1.0.0)")
metadato("Repositorio", REPO)
salto_pagina()

# 1. Incremento funcional y 2. Pruebas de software
volcar_md(parte("## 1. Incremento funcional", "## 3. Registro documental del Sprint 3"))
captura_o_recuadro("entrega.png", "Run de entrega.yml: verificación, aprobación, despliegue y comprobación.",
                   "captura del primer run de entrega.yml (evidencia/entrega.png).")

# 3. Registro documental del Sprint
volcar_md(parte("## 3. Registro documental del Sprint 3", "### 3b."))
captura_o_recuadro("backlog.png", "Tablero del Project con la vista del Sprint 3.",
                   "captura del tablero del Project con la vista del Sprint 3 (evidencia/backlog.png).")
volcar_md(parte("### 3b.", "### 3c."), nivel_base=1)
captura_o_recuadro("seguimiento.png", "Reunión de seguimiento del Sprint 3.",
                   "captura o foto de la reunión de seguimiento (evidencia/seguimiento.png).")
volcar_md(parte("### 3c.", "## 4. Vista de componentes y conectores"), nivel_base=1)

# 4: diagrama ancho en página horizontal, ADR-003 en vertical
nueva_seccion(True)
volcar_md(parte("## 4. Vista de componentes y conectores", "### ADR-003"), alto_img=12.8)
nueva_seccion(False)
volcar_md(parte("### ADR-003", "## 5. Despliegue"))

# 5: tabla y notas en su propia página vertical; diagrama de despliegue maximizado en horizontal
salto_pagina()
volcar_md(parte("## 5. Despliegue", "![Despliegue de Acopio"))
nueva_seccion(True)
volcar_md(parte("![Despliegue de Acopio"), alto_img=14.6)

# Los comentarios de la plantilla no van; Joseph los borró a mano en el Word
for rid, rel in list(doc.part.rels.items()):
    if rel.reltype.endswith(("/comments", "/commentsExtended", "/commentsIds", "/commentsExtensible", "/people")):
        doc.part.drop_rel(rid)
doc.core_properties.title = "Avance de proyecto #6 · Sprint 3"
doc.core_properties.subject = "Acopio · Ingeniería de Software I · ETITC"
doc.save(str(SALIDA))
print(f"ok: {SALIDA.name} · {n_figura} figuras · {len(doc.tables)} tablas · {len(doc.sections)} secciones")
