"""Funções auxiliares para preencher os templates .docx do Trabalho N3 sem perder a formatação original.

Marcação aceita no texto das células:
  **negrito**            -> run em negrito
  [rótulo](https://...)  -> hiperlink clicável
Uma lista de strings vira um parágrafo por item.
"""
import copy
import re

import docx
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm

TOKEN = re.compile(r"(\*\*.+?\*\*|\[[^\]]+\]\(https?://[^)]+\))")
COR_TEXTO = "1A1A1A"


def _base_rpr(paragraph):
    """rPr do primeiro run do placeholder, sem itálico e com cor de texto normal."""
    for r in paragraph.runs:
        rpr = r._r.find(qn("w:rPr"))
        if rpr is not None:
            rpr = copy.deepcopy(rpr)
            for tag in ("w:i", "w:iCs"):
                el = rpr.find(qn(tag))
                if el is not None:
                    rpr.remove(el)
            cor = rpr.find(qn("w:color"))
            if cor is None:
                cor = OxmlElement("w:color")
                rpr.append(cor)
            cor.set(qn("w:val"), COR_TEXTO)
            return rpr
    rpr = OxmlElement("w:rPr")
    cor = OxmlElement("w:color")
    cor.set(qn("w:val"), COR_TEXTO)
    rpr.append(cor)
    return rpr


def _run(rpr, text, bold=False, link=False):
    r = OxmlElement("w:r")
    rp = copy.deepcopy(rpr)
    if bold and rp.find(qn("w:b")) is None:
        rp.insert(0, OxmlElement("w:b"))
    if link:
        cor = rp.find(qn("w:color"))
        cor.set(qn("w:val"), "0B5CAD")
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rp.append(u)
    r.append(rp)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    r.append(t)
    return r


def write_rich(paragraph, text, rpr):
    p = paragraph._p
    part = paragraph.part
    for tok in TOKEN.split(text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            p.append(_run(rpr, tok[2:-2], bold=True))
        elif tok.startswith("[") and "](" in tok:
            label, url = tok[1:-1].split("](", 1)
            rid = part.relate_to(url, RT.HYPERLINK, is_external=True)
            h = OxmlElement("w:hyperlink")
            h.set(qn("r:id"), rid)
            h.append(_run(rpr, label, link=True))
            p.append(h)
        else:
            p.append(_run(rpr, tok))


def set_paragraph(paragraph, text):
    rpr = _base_rpr(paragraph)
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)
    write_rich(paragraph, text, rpr)


def set_cell(cell, content, fill=None):
    if isinstance(content, str):
        content = [content]
    first = cell.paragraphs[0]
    rpr = _base_rpr(first)
    ppr = first._p.find(qn("w:pPr"))
    for p in cell.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    for child in list(first._p):
        if child.tag != qn("w:pPr"):
            first._p.remove(child)
    write_rich(first, content[0], rpr)
    for line in content[1:]:
        new_p = OxmlElement("w:p")
        if ppr is not None:
            np = copy.deepcopy(ppr)
            sp = np.find(qn("w:spacing"))
            if sp is not None:
                sp.set(qn("w:before"), "40")
            new_p.append(np)
        cell._tc.append(new_p)
        write_rich(docx.text.paragraph.Paragraph(new_p, cell), line, rpr)
    if fill:
        tcpr = cell._tc.get_or_add_tcPr()
        shd = tcpr.find(qn("w:shd"))
        if shd is None:
            shd = OxmlElement("w:shd")
            tcpr.append(shd)
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)


def ensure_rows(table, n):
    """Garante n linhas (inclui cabeçalho), copiando a última linha de dados ou removendo excedentes."""
    while len(table.rows) < n:
        table._tbl.append(copy.deepcopy(table.rows[-1]._tr))
    while len(table.rows) > n:
        table._tbl.remove(table.rows[-1]._tr)


def fill_table(table, rows, start=1, fills=None):
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            if val is None:
                continue
            fill = fills[i][j] if fills else None
            set_cell(table.rows[start + i].cells[j], val, fill)


def remove(el):
    el = getattr(el, "_element", el)
    el.getparent().remove(el)


def add_picture_after(doc, anchor, image, width_cm, caption=None):
    """Insere um parágrafo com imagem (e legenda opcional) logo após o elemento anchor."""
    anchor_el = getattr(anchor, "_element", anchor)
    pic_p = doc.add_paragraph()
    pic_p.alignment = 1
    pic_p.add_run().add_picture(str(image), width=Cm(width_cm))
    anchor_el.addnext(pic_p._p)
    last = pic_p._p
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = 1
        r = cap.add_run(caption)
        r.italic = True
        r.font.size = docx.shared.Pt(9)
        last.addnext(cap._p)
        last = cap._p
    return last
