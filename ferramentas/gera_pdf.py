"""Gera PDFs dos resumos completos (formato 'blocos') da plataforma Rumo à Residência."""
import json, sys, re, unicodedata
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether, ListFlowable, ListItem)

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVI", F + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

DEEP = colors.HexColor("#12306b")
INK = colors.HexColor("#121a2e")
MUT = colors.HexColor("#5a6378")
LINE = colors.HexColor("#dfe3ee")
AREA = {"Clínica Médica": "#2f6fe4", "Cirurgia": "#c8102e", "Ginecologia e Obstetrícia": "#b0368f",
        "Pediatria": "#e08a00", "Preventiva e MFC": "#11804a"}
BOX = {"chave": ("Ponto-chave", "#2f6fe4"), "atencao": ("Pegadinha", "#c8102e"),
       "dica": ("Dica de prova", "#11804a"), "mnemonico": ("Mnemônico", "#b0368f")}

S = {
    "titulo": ParagraphStyle("t", fontName="DVB", fontSize=22, leading=26, textColor=INK, spaceAfter=4),
    "meta": ParagraphStyle("m", fontName="DV", fontSize=9.5, leading=13, textColor=MUT),
    "h": ParagraphStyle("h", fontName="DVB", fontSize=13.5, leading=17, textColor=DEEP, spaceBefore=14, spaceAfter=5),
    "p": ParagraphStyle("p", fontName="DV", fontSize=10.2, leading=15, textColor=INK, spaceAfter=5, alignment=TA_LEFT),
    "li": ParagraphStyle("li", fontName="DV", fontSize=10.2, leading=14.5, textColor=INK),
    "th": ParagraphStyle("th", fontName="DVB", fontSize=9, leading=12, textColor=colors.white),
    "td": ParagraphStyle("td", fontName="DV", fontSize=9, leading=12, textColor=INK),
    "box": ParagraphStyle("bx", fontName="DV", fontSize=9.8, leading=14, textColor=INK),
    "toc": ParagraphStyle("toc", fontName="DV", fontSize=9.5, leading=14, textColor=INK),
    "ref": ParagraphStyle("ref", fontName="DV", fontSize=9, leading=13, textColor=MUT),
}

def slug(t):
    t = unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def arr(v):
    return v if isinstance(v, list) else ([v] if v else [])

def build(doc_data, out):
    cor = colors.HexColor(AREA.get(doc_data["area"], "#12306b"))
    tema = doc_data["tema"]

    def page(c, d):
        w, h = A4
        c.saveState()
        c.setFillColor(DEEP); c.rect(0, h - 14 * mm, w, 14 * mm, stroke=0, fill=1)
        c.setFillColor(cor); c.rect(0, h - 15.5 * mm, w, 1.5 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("DVB", 10)
        c.drawString(18 * mm, h - 9 * mm, "Rumo à Residência")
        c.setFont("DV", 9); c.drawRightString(w - 18 * mm, h - 9 * mm, doc_data["area"])
        c.setFillColor(MUT); c.setFont("DV", 8)
        c.drawString(18 * mm, 10 * mm, tema[:90])
        c.drawRightString(w - 18 * mm, 10 * mm, f"p. {d.page}")
        c.restoreState()

    doc = BaseDocTemplate(str(out), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                          topMargin=24 * mm, bottomMargin=18 * mm, title=tema,
                          author="Rumo à Residência", subject=f"Resumo completo — {doc_data['area']}")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=page)])
    W = doc.width
    st = []
    st.append(Paragraph(escape(tema), S["titulo"]))
    st.append(Paragraph(f"Resumo completo de revisão · {escape(doc_data['area'])} · revisado em {escape(doc_data.get('atualizado',''))}", S["meta"]))
    st.append(Spacer(1, 8))
    toc = " &nbsp;·&nbsp; ".join(f"{i+1}. {escape(b['t'])}" for i, b in enumerate(doc_data["blocos"]))
    t = Table([[Paragraph("<b>Neste resumo:</b> " + toc, S["toc"])]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f1f4fa")),
                           ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 9),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 7),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    st.append(t)

    for i, b in enumerate(doc_data["blocos"]):
        head = [Paragraph(f"{i+1}. {escape(b['t'])}", S["h"])]
        body = []
        for p in arr(b.get("texto")):
            body.append(Paragraph(escape(p), S["p"]))
        its = arr(b.get("itens"))
        if its:
            body.append(ListFlowable([ListItem(Paragraph(escape(x), S["li"]), leftIndent=12, value="•")
                                      for x in its], bulletType="bullet", start="•", leftIndent=12,
                                     bulletFontName="DV", bulletColor=cor, spaceBefore=2, spaceAfter=6))
        tb = b.get("tabela")
        if tb:
            cab = arr(tb.get("cab")); lin = arr(tb.get("linhas")); n = max(len(cab), 1)
            if n == 2: cw = [W * .34, W * .66]
            elif n == 3: cw = [W * .24, W * .33, W * .43]
            else: cw = [W / n] * n
            if n == 5: cw = [W * .24] + [W * .19] * 4
            data = [[Paragraph(escape(c), S["th"]) for c in cab]] + \
                   [[Paragraph(escape(str(c)), S["td"]) for c in r] for r in lin]
            tt = Table(data, colWidths=cw, repeatRows=1)
            sty = [("BACKGROUND", (0, 0), (-1, 0), DEEP), ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                   ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 5),
                   ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 4),
                   ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
            for r in range(1, len(data)):
                if r % 2 == 0: sty.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#f6f7fb")))
            tt.setStyle(TableStyle(sty))
            body += [Spacer(1, 3), tt, Spacer(1, 6)]
        for cx in arr(b.get("caixas")):
            rot, hexc = BOX.get(cx.get("tipo"), ("Destaque", "#12306b"))
            cc = colors.HexColor(hexc)
            bx = Table([[Paragraph(f'<font name="DVB" color="{hexc}">{rot}</font><br/>{escape(cx.get("texto",""))}', S["box"])]],
                       colWidths=[W])
            bx.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.Color(cc.red, cc.green, cc.blue, alpha=0.08)),
                                    ("LINEBEFORE", (0, 0), (0, -1), 3.5, cc),
                                    ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                                    ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
            body += [Spacer(1, 4), KeepTogether(bx), Spacer(1, 4)]
        # keep heading with first element
        if body:
            st.append(KeepTogether(head + body[:1])); st += body[1:]
        else:
            st += head
    refs = arr(doc_data.get("refs"))
    if refs:
        st.append(Paragraph("Para aprofundar", S["h"]))
        for r in refs:
            st.append(Paragraph("• " + escape(r), S["ref"]))
    st.append(Spacer(1, 10))
    st.append(Paragraph("Material de estudo da plataforma Rumo à Residência. Confira sempre doses e condutas na diretriz vigente.", S["ref"]))
    doc.build(st)

if __name__ == "__main__":
    src = Path(sys.argv[1]); outdir = Path(sys.argv[2]); outdir.mkdir(exist_ok=True, parents=True)
    for d in json.loads(src.read_text()):
        out = outdir / f"{slug(d['tema'])}.pdf"
        build(d, out)
        print(out, out.stat().st_size)
