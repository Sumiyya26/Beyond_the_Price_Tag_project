"""Builds Presentation_Script_final.docx from content.py (same text as the slide notes).
Every part of the script appears in English (EN) and professional Roman Urdu (UR).
"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Cm

from content import SLIDES_TEXT, GLOSSARY

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "Presentation_Script_final.docx")

TITLES = ["Hook: how much atta does a day's wage buy?", "Title", "The problem", "Our approach (7 steps)",
          "The data", "Exploring the data", "Grouping the foods (PCA + K-means)",
          "How we forecast", "Plot twist", "The fix", "Inside the model (SHAP)",
          "Can we trust it?", "The real future: September 2026", "Meme + thank you"]
COL = {"Abdullah Salfi": RGBColor(0xC7, 0x86, 0x1A), "Summiya": RGBColor(0x1F, 0x8A, 0x84),
       "Muhammad Haris": RGBColor(0x14, 0x21, 0x3D)}
NAVY = RGBColor(0x14, 0x21, 0x3D)
TEAL = RGBColor(0x1F, 0x8A, 0x84)
GREY = RGBColor(0x7A, 0x81, 0x90)
RED = RGBColor(0xC8, 0x45, 0x3B)

doc = Document()
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.0)
    s.top_margin = s.bottom_margin = Cm(1.8)
st = doc.styles["Normal"]
st.font.name = "Segoe UI"
st.font.size = Pt(11)


def labelled(label, text, colour, italic=False, size=11, indent=0.0):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(indent)
    p.paragraph_format.space_after = Pt(2)
    a = p.add_run(label)
    a.bold = True
    a.font.size = Pt(9)
    a.font.color.rgb = colour
    b = p.add_run(text)
    b.italic = italic
    b.font.size = Pt(size)
    if italic:
        b.font.color.rgb = colour
    return p


def bilingual_block(text, size=11, indent=0.0):
    """Text may be 'English\\nUR: Urdu'."""
    parts = text.split("\nUR: ")
    labelled("ENGLISH   ", parts[0].strip(), NAVY, size=size, indent=indent)
    if len(parts) > 1:
        labelled("URDU   ", parts[1].strip(), TEAL, italic=True, size=size, indent=indent)


doc.add_heading("Beyond the Price Tag: Presentation Script", level=0)
p = doc.add_paragraph()
p.add_run("How to use: ").bold = True
p.add_run("every part of the script is written twice: first in English, then in Urdu (Roman script). "
          "Use whichever version you are comfortable with; you can switch between them freely. "
          "▶ CLICK means press the clicker or the right-arrow key once. "
          "The same script is in each slide's speaker notes (Presenter View shows it while you present). "
          "Target: about 10–11 minutes; the limit is 15.")
p = doc.add_paragraph()
p.add_run("Istemal ka tareeqa: ").bold = True
r = p.add_run("script ka har hissa do martaba likha gaya hai: pehle English mein, phir Urdu mein. "
              "Jo version aap ke liye aasaan ho, woh istemal karein. ▶ CLICK ka matlab hai clicker ya right-arrow key ek dafa dabana. "
              "Yehi script har slide ke speaker notes mein bhi maujood hai. Waqt: taqreeban 10–11 minute; had 15 minute hai.")
r.italic = True
r.font.color.rgb = TEAL


def secs(t):
    m, s_ = t.split(":")
    return int(m) * 60 + int(s_)


doc.add_heading("Who presents what", level=1)
tbl = doc.add_table(rows=1, cols=4)
tbl.style = "Light Grid Accent 1"
for c, t in zip(tbl.rows[0].cells, ["#", "Slide", "Presenter", "Time"]):
    c.text = t
total = {}
for i, t in enumerate(SLIDES_TEXT):
    r = tbl.add_row().cells
    r[0].text = str(i + 1)
    r[1].text = TITLES[i]
    r[2].text = t["speaker"]
    r[3].text = t["time"]
    total[t["speaker"]] = total.get(t["speaker"], 0) + secs(t["time"])
allsec = sum(total.values())
p = doc.add_paragraph()
p.add_run("Totals: ").bold = True
p.add_run("   ".join(f"{k}: {v // 60}:{v % 60:02d}" for k, v in total.items()) +
          f"   |   Whole talk: {allsec // 60}:{allsec % 60:02d}")

doc.add_heading("Hand-overs", level=1)
for en, ur in [("Haris → Abdullah (end of slide 2): \"Abdullah will start with the problem.\"",
                "\"Abdullah masle ka taaruf karwayenge.\""),
               ("Abdullah → Summiya (end of slide 6): \"Summiya will continue from here.\"",
                "\"Ab Summiya guftagu aage barhayengi.\""),
               ("Summiya → Haris (end of slide 9): \"Haris will show how we fixed it.\"",
                "\"Is ka hal Haris pesh karenge.\""),
               ("Haris finishes slides 10–14, including the meme and the questions.",
                "Haris slides 10 se 14, meme aur sawal-o-jawab tak mukammal karenge.")]:
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(en)
    u = p.add_run("   /   " + ur)
    u.italic = True
    u.font.color.rgb = TEAL

for i, t in enumerate(SLIDES_TEXT):
    doc.add_page_break()
    doc.add_heading(f"Slide {i + 1} · {TITLES[i]}", level=1)
    p = doc.add_paragraph()
    r = p.add_run(f"{t['speaker']}   ·   {t['time']}")
    r.bold = True
    r.font.color.rgb = COL[t["speaker"]]
    for line in t["script"].strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("("):
            p = doc.add_paragraph()
            rr = p.add_run(line)
            rr.italic = True
            rr.font.color.rgb = GREY
        elif line == "[CLICK]":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            rr = p.add_run("▶ CLICK")
            rr.bold = True
            rr.font.color.rgb = RED
        elif line.startswith("EN: "):
            labelled("ENGLISH   ", line[4:], NAVY, indent=0.4)
        elif line.startswith("UR: "):
            labelled("URDU   ", line[4:], TEAL, italic=True, indent=0.4)
        else:
            doc.add_paragraph(line)
    if t.get("engage"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        rr = p.add_run("Audience interaction / Audience se raabta")
        rr.bold = True
        rr.font.color.rgb = TEAL
        bilingual_block(t["engage"], size=10, indent=0.4)
    if t.get("points"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        rr = p.add_run("If asked / Agar poocha jaye")
        rr.bold = True
        rr.font.size = Pt(10)
        for pt in t["points"]:
            bilingual_block(pt, size=9.5, indent=0.4)

doc.add_page_break()
doc.add_heading("Glossary / Istilahat", level=1)
doc.add_paragraph("For likely questions and answers, see QA_Preparation_Guide.pdf.")
gt = doc.add_table(rows=1, cols=3)
gt.style = "Light Grid Accent 1"
for c, h in zip(gt.rows[0].cells, ["Term", "Meaning (English)", "Matlab (Urdu)"]):
    c.text = h
for term, en, ur in GLOSSARY:
    r = gt.add_row().cells
    r[0].text = term
    r[1].text = en
    r[2].text = ur
doc.save(OUT)
print("saved", OUT, "| totals:", {k: f"{v // 60}:{v % 60:02d}" for k, v in total.items()}, "| all:", f"{allsec // 60}:{allsec % 60:02d}")
