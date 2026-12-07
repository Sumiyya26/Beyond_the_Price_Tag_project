"""Builds the Q&A preparation guide (DOCX). Convert to PDF with Word afterwards.
Run from the project root:  python presentation/_build/make_qa.py
"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "QA_Preparation_Guide.docx")

NAVY = RGBColor(0x14, 0x21, 0x3D)
AMBER = RGBColor(0xC7, 0x86, 0x1A)
TEAL = RGBColor(0x1F, 0x8A, 0x84)
GREY = RGBColor(0x5B, 0x63, 0x70)
RED = RGBColor(0xC8, 0x45, 0x3B)

from qa_content import SECTIONS, NUMBERS, RULES  # noqa: E402


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def main():
    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.0)
        s.top_margin = s.bottom_margin = Cm(1.7)
    st = doc.styles["Normal"]
    st.font.name = "Segoe UI"
    st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Segoe UI")
    for lvl, size in ((1, 15), (2, 12.5)):
        hs = doc.styles[f"Heading {lvl}"]
        hs.font.name = "Segoe UI Semibold"
        hs.font.size = Pt(size)
        hs.font.color.rgb = NAVY

    t = doc.add_paragraph()
    r = t.add_run("Beyond the Price Tag")
    r.font.size = Pt(26); r.bold = True; r.font.color.rgb = NAVY
    t2 = doc.add_paragraph()
    r = t2.add_run("Q&A Preparation Guide: ML, AI and CS questions the class or Dr. Hayyat could ask, with simple answers")
    r.font.size = Pt(13); r.font.color.rgb = AMBER
    p = doc.add_paragraph()
    p.add_run("Muhammad Haris · Abdullah Salfi · Summiya   |   MS Statistics & Data Science, NUST").font.color.rgb = GREY
    total = sum(len(q) for _, _, q in SECTIONS)
    doc.add_paragraph(f"{total} questions in {len(SECTIONS)} sections. Each answer is written to be said out loud in "
                      "20–30 seconds. \"If pushed\" lines give one extra technical step when someone asks a follow-up.")

    doc.add_heading("How to handle Q&A", level=1)
    for rule in RULES:
        doc.add_paragraph(rule, style="List Number")

    doc.add_heading("Cheat sheet: numbers to remember", level=1)
    tb = doc.add_table(rows=0, cols=2)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(NUMBERS):
        row = tb.add_row().cells
        row[0].text = k
        row[1].text = v
        row[0].paragraphs[0].runs[0].bold = True
        row[0].width = Cm(3.2)
        row[1].width = Cm(13.8)
        if i % 2 == 0:
            shade(row[0], "F3EEE4"); shade(row[1], "F3EEE4")

    doc.add_heading("Who answers what", level=1)
    for sec, who, _ in SECTIONS:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(sec.split(". ", 1)[1] + ": ").bold = True
        p.add_run(who)

    n = 0
    for sec, who, qs in SECTIONS:
        doc.add_page_break()
        doc.add_heading(sec, level=1)
        w = doc.add_paragraph()
        rr = w.add_run("Who answers: " + who)
        rr.italic = True; rr.font.color.rgb = TEAL
        letter = sec[0]
        for j, (q, a, deep) in enumerate(qs, 1):
            n += 1
            qp = doc.add_paragraph()
            qp.paragraph_format.space_before = Pt(8)
            qp.paragraph_format.space_after = Pt(1)
            qp.paragraph_format.keep_with_next = True
            r1 = qp.add_run(f"{letter}{j}.  ")
            r1.bold = True; r1.font.color.rgb = AMBER
            r2 = qp.add_run(q)
            r2.bold = True; r2.font.color.rgb = NAVY
            ap = doc.add_paragraph()
            ap.paragraph_format.left_indent = Cm(0.6)
            ap.paragraph_format.space_after = Pt(2)
            ap.add_run(a)
            if deep:
                dp = doc.add_paragraph()
                dp.paragraph_format.left_indent = Cm(0.6)
                dp.paragraph_format.space_after = Pt(2)
                d1 = dp.add_run("If pushed: ")
                d1.bold = True; d1.font.size = Pt(9.5); d1.font.color.rgb = TEAL
                d2 = dp.add_run(deep)
                d2.italic = True; d2.font.size = Pt(9.5); d2.font.color.rgb = GREY

    # footer page numbers
    for s in doc.sections:
        fp = s.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = fp.add_run()
        for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
            if tag:
                fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag); run._r.append(fc)
            else:
                it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = text; run._r.append(it)

    doc.save(OUT)
    print("saved", OUT, "questions:", n)


if __name__ == "__main__":
    main()
