# -*- coding: utf-8 -*-
"""Pasa a un Word ya armado el formato que tiene el del Avance 6.

Lo usan los generadores de los avances 2 a 5 y del complemento justo antes de guardar:
    sys.path.insert(0, str(AQUI.parent / "herramientas")); from formato_avance6 import pulir
    pulir(doc)
El generador del Avance 6 hace lo mismo dentro de sus propias funciones.
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

MARCA = "0F6E6E"
RECUADRO = "FFF4E5"
ESTILOS_ARIAL = ("Normal", "Title", "Heading 1", "Heading 2", "Heading 3", "Vineta", "Metadatos")
ORDEN_TBLPR = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize",
               "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]
COMENTARIOS = ("/comments", "/commentsExtended", "/commentsIds", "/commentsExtensible", "/people")


def _fuente_arial(doc):
    # Fija Arial y quita *Theme para que Word no sustituya la fuente (docx-extras §6)
    for nombre in ESTILOS_ARIAL:
        if nombre not in doc.styles:
            continue
        st = doc.styles[nombre]
        st.font.name = "Arial"
        rFonts = st._element.get_or_add_rPr().find(qn("w:rFonts"))
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:csTheme"):
            rFonts.attrib.pop(qn(attr), None)
        for attr in ("w:ascii", "w:hAnsi", "w:cs"):
            rFonts.set(qn(attr), "Arial")
    doc.styles["Normal"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    doc.styles["Normal"].paragraph_format.space_after = Pt(6)
    if "Vineta" in doc.styles:
        doc.styles["Vineta"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT


def _relleno(tc):
    shd = tc.find(qn("w:tcPr") + "/" + qn("w:shd"))
    return shd.get(qn("w:fill")) if shd is not None else None


def _sombrear(tc, color):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tc.get_or_add_tcPr().append(shd)


def _marco(tbl):
    """Bordes, márgenes y ancho fijo de estilizar_tabla() del Avance 6, con los anchos que ya tiene."""
    anchos = [int(tc.find(qn("w:tcPr") + "/" + qn("w:tcW")).get(qn("w:w"))) for tc in tbl.tr_lst[0].tc_lst]
    tblPr = tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout", "w:tblBorders", "w:tblCellMar"):
        for viejo in tblPr.findall(qn(tag)):
            tblPr.remove(viejo)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(sum(anchos)))
    tblW.set(qn("w:type"), "dxa")
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    bordes = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{lado}")
        for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "D6D3D1")):
            b.set(qn(f"w:{k}"), v)
        bordes.append(b)
    mar = OxmlElement("w:tblCellMar")
    for lado, val in (("top", "55"), ("bottom", "55"), ("left", "95"), ("right", "95")):
        m = OxmlElement(f"w:{lado}")
        m.set(qn("w:w"), val)
        m.set(qn("w:type"), "dxa")
        mar.append(m)
    for el in (tblW, layout, bordes, mar):
        tblPr.append(el)
    # Word exige el orden del esquema dentro de tblPr: tblW antes de jc, tblLook al final
    hijos = sorted(tblPr, key=lambda e: ORDEN_TBLPR.index(e.tag.split("}")[1]) if e.tag.split("}")[1] in ORDEN_TBLPR else 99)
    for e in hijos:
        tblPr.append(e)
    for viejo in list(tbl.tblGrid):
        tbl.tblGrid.remove(viejo)
    for w in anchos:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(w))
        tbl.tblGrid.append(col)


def _tablas(doc):
    for t in doc.tables:
        filas = t._tbl.tr_lst
        primera = filas[0].tc_lst
        if len(filas) == 1 and len(primera) == 1 and _relleno(primera[0]) == RECUADRO:
            _marco(t._tbl)
            continue
        if not all(_relleno(tc) == MARCA for tc in primera) or filas[0].find(".//" + qn("w:gridSpan")) is not None:
            continue  # galerías de figuras y fichas con encabezado combinado: las arma cada script
        _marco(t._tbl)
        for i, tr in enumerate(filas):
            trPr = tr.get_or_add_trPr()
            if trPr.find(qn("w:cantSplit")) is None:
                trPr.append(OxmlElement("w:cantSplit"))
            for tc in tr.tc_lst:
                for p in tc.iter(qn("w:p")):
                    pf = Paragraph(p, t).paragraph_format
                    pf.space_before = Pt(0)
                    pf.space_after = Pt(1)
                if i and i % 2 == 0 and _relleno(tc) is None:
                    _sombrear(tc, "F8FAFA")
        # El título o la frase que presenta la tabla no se queda sola al pie de una página
        previo = t._tbl.getprevious()
        if previo is not None and previo.tag == qn("w:p"):
            Paragraph(previo, t._parent).paragraph_format.keep_with_next = True


def pulir(doc):
    _fuente_arial(doc)
    _tablas(doc)
    # Los comentarios de la plantilla son del docente sobre el Avance 1: no van en otro Word
    for rid, rel in list(doc.part.rels.items()):
        if rel.reltype.endswith(COMENTARIOS):
            doc.part.drop_rel(rid)
