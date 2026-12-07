"""Builds 'Beyond the Price Tag' presentation (.pptx) with animations and speaker notes.
Run from the project root:  python presentation/_build/build.py
Optional real photos: drop title.jpg / hook.jpg / closing.jpg into presentation/photos/
and re-run; they replace the generated artwork automatically.
"""
import copy
import os
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml.ns import qn

from content import SLIDES_TEXT  # speaker notes + scripts

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ART = os.path.join(HERE, "art")
CHARTS = os.path.join(HERE, "charts")
PHOTOS = os.path.join(ROOT, "photos")
OUT = os.path.join(ROOT, "Beyond_the_Price_Tag_FINAL.pptx")

# ------------------------------------------------------------------ palette
def rgb(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

NAVY = "#0E1726"      # dark background
NAVY2 = "#17233A"     # dark card
PAPER = "#F8F5EF"     # light background
CARD = "#FFFFFF"
LINE = "#E6E0D4"
INK = "#14213D"       # headlines on light
BODY = "#3B4252"
MUTED = "#7A8190"
WHEAT = "#E9B44C"     # accent on dark
AMBER = "#C7861A"     # accent text on light
TEAL = "#1F8A84"      # model / positive
RED = "#C8453B"       # crisis / negative
CREAM = "#F2E8D5"
T_RED, T_AMBER, T_GREEN = "#D64545", "#E8A33D", "#3BA55C"

F = "Segoe UI"
FS = "Segoe UI Semibold"
FB = "Segoe UI Black"
FL = "Segoe UI Light"
EMOJI = "Segoe UI Emoji"

SECTIONS = ["Problem", "Data", "Patterns", "Forecast", "Trust", "Impact"]

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5


# ------------------------------------------------------------------ helpers
def photo(name, fallback):
    for ext in (".jpg", ".jpeg", ".png"):
        p = os.path.join(PHOTOS, name + ext)
        if os.path.exists(p):
            return p, True
    return fallback, False


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(color)


def no_shadow(shape):
    try:
        shape.shadow.inherit = False
    except Exception:
        pass


def soft_shadow(shape, alpha=14, blur=18, dist=3):
    spPr = shape._element.spPr
    for e in spPr.findall(qn("a:effectLst")):
        spPr.remove(e)
    eff = etree.SubElement(spPr, qn("a:effectLst"))
    sh = etree.SubElement(eff, qn("a:outerShdw"), blurRad=str(Pt(blur)), dist=str(Pt(dist)),
                          dir="5400000", algn="t", rotWithShape="0")
    c = etree.SubElement(sh, qn("a:srgbClr"), val="000000")
    etree.SubElement(c, qn("a:alpha"), val=str(alpha * 1000))


def box(slide, x, y, w, h, fill=None, line=None, radius=None, line_w=1.0, shape=None, parent=None):
    shapes = parent.shapes if parent is not None else slide.shapes
    kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
    s = shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(line_w)
    else:
        s.line.fill.background()
    no_shadow(s)
    s.text_frame.text = ""
    return s


def set_alpha_fill(shape, alpha):
    """alpha 0-100 (opacity) on a solid fill."""
    sf = shape._element.spPr.find(qn("a:solidFill"))
    clr = sf[0]
    etree.SubElement(clr, qn("a:alpha"), val=str(int(alpha * 1000)))


def grad_rect(slide, x, y, w, h, color, a0, a1, angle=0, stops=None):
    s = box(slide, x, y, w, h, fill=color)
    spPr = s._element.spPr
    sf = spPr.find(qn("a:solidFill"))
    idx = list(spPr).index(sf)
    spPr.remove(sf)
    g = etree.Element(qn("a:gradFill"), rotWithShape="1")
    gs = etree.SubElement(g, qn("a:gsLst"))
    for pos, a in (stops or ((0, a0), (100000, a1))):
        st = etree.SubElement(gs, qn("a:gs"), pos=str(pos))
        c = etree.SubElement(st, qn("a:srgbClr"), val=color.lstrip("#"))
        etree.SubElement(c, qn("a:alpha"), val=str(int(a * 1000)))
    etree.SubElement(g, qn("a:lin"), ang=str(angle * 60000), scaled="0")
    spPr.insert(idx, g)
    return s


def text(slide, x, y, w, h, paras, size=16, color=BODY, font=F, bold=False, align="l",
         anchor="t", spacing=None, line_spacing=None, parent=None, margin=0.0, wrap=True):
    """paras: str | list of paragraphs; paragraph: str | list of runs; run: str | (str, dict)."""
    shapes = parent.shapes if parent is not None else slide.shapes
    tb = shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Inches(margin))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    fill_tf(tf, paras, size, color, font, bold, align, spacing, line_spacing)
    return tb


def fill_tf(tf, paras, size, color, font, bold, align, spacing=None, line_spacing=None):
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        if line_spacing:
            p.line_spacing = line_spacing
        pst = {}
        if isinstance(para, tuple) and len(para) == 2 and isinstance(para[1], dict) and "para" in para[1]:
            para, pst = para[0], para[1]
        if pst.get("space_before"):
            p.space_before = Pt(pst["space_before"])
        if pst.get("space_after") is not None:
            p.space_after = Pt(pst["space_after"])
        runs = [para] if isinstance(para, (str, tuple)) else para
        for r in runs:
            t, st = (r, {}) if isinstance(r, str) else r
            run = p.add_run()
            run.text = t
            fnt = run.font
            fnt.name = st.get("font", font)
            fnt.size = Pt(st.get("size", size))
            fnt.bold = st.get("bold", bold)
            fnt.italic = st.get("italic", False)
            fnt.color.rgb = rgb(st.get("color", color))
            sp = st.get("spacing", spacing)
            if sp is not None:
                run._r.get_or_add_rPr().set("spc", str(int(sp * 100)))
            if st.get("font") == EMOJI or fnt.name == EMOJI:
                rPr = run._r.get_or_add_rPr()
                for tag in ("a:latin", "a:ea", "a:cs", "a:sym"):
                    pass


def shape_text(s, paras, size=14, color=BODY, font=F, bold=False, align="l", anchor="m",
               margin=(0.15, 0.08), spacing=None, line_spacing=None):
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin[0])
    tf.margin_top = tf.margin_bottom = Inches(margin[1])
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    fill_tf(tf, paras, size, color, font, bold, align, spacing, line_spacing)
    return s


def picture(slide, path, x, y, w=None, h=None, parent=None, alpha=None, crop_right=None):
    shapes = parent.shapes if parent is not None else slide.shapes
    pic = shapes.add_picture(path, Inches(x), Inches(y),
                             Inches(w) if w else None, Inches(h) if h else None)
    if crop_right:
        pic.crop_right = crop_right
    if alpha is not None:
        blip = pic._element.find(".//" + qn("a:blip"))
        etree.SubElement(blip, qn("a:alphaModFix"), amt=str(int(alpha * 1000)))
    return pic


def img_size(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size


def chart_card(slide, path, x, y, w=None, h=None, caption=None, pad=0.14):
    """White card with a soft shadow holding a notebook chart. Returns the group."""
    iw, ih = img_size(path)
    if w and not h:
        h = (w - 2 * pad) * ih / iw + 2 * pad
    elif h and not w:
        w = (h - 2 * pad) * iw / ih + 2 * pad
    grp = slide.shapes.add_group_shape()
    c = box(slide, x, y, w, h, fill=CARD, line=LINE, radius=0.03, parent=grp)
    soft_shadow(c)
    picture(slide, path, x + pad, y + pad, w - 2 * pad, h - 2 * pad, parent=grp)
    if caption:
        text(slide, x, y + h + 0.06, w, 0.3, caption, size=10.5, color=MUTED, parent=grp)
    return grp, w, h


def header(slide, idx, kicker, headline, section, presenter, head_size=30):
    bg(slide, PAPER)
    # left accent bar
    box(slide, 0, 0, 0.12, SH, fill=WHEAT)
    k = text(slide, 0.6, 0.38, 7.0, 0.3, kicker.upper(), size=11.5, color=AMBER, font=FS,
             bold=False, spacing=2.2)
    hl = text(slide, 0.6, 0.66, 12.1, 1.1, headline, size=head_size, color=INK, font=FS,
              line_spacing=0.95)
    # progress tracker
    runs = []
    for i, s in enumerate(SECTIONS):
        on = s == section
        runs.append((s, {"color": AMBER if on else "#A7ADB8", "font": FS if on else F, "size": 10.5}))
        if i < len(SECTIONS) - 1:
            runs.append(("   ·   ", {"color": "#C9CDD4", "size": 10.5}))
    text(slide, 6.9, 0.36, 5.85, 0.3, [runs], size=10.5, align="r")
    # footer
    text(slide, 0.6, 7.06, 8, 0.25, [[("Beyond the Price Tag", {"font": FS, "color": MUTED}),
                                      ("   |   " + presenter, {"color": "#A7ADB8"})]], size=9.5)
    text(slide, 11.75, 7.06, 1.0, 0.25, f"{idx:02d}", size=9.5, color=MUTED, align="r", font=FS)
    return k, hl


def dark_footer(slide, idx):
    text(slide, 11.75, 7.06, 1.0, 0.25, f"{idx:02d}", size=9.5, color="#6C7A93", align="r", font=FS)


def pill(slide, x, y, w, h, label, fill, color="#FFFFFF", size=12, font=FS, parent=None, radius=0.5):
    s = box(slide, x, y, w, h, fill=fill, radius=radius, parent=parent)
    shape_text(s, label, size=size, color=color, font=font, align="c", margin=(0.05, 0.02))
    return s


def number_badge(slide, x, y, d, n, fill=TEAL, parent=None):
    s = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL, parent=parent)
    shape_text(s, str(n), size=13, color="#FFFFFF", font=FS, align="c", margin=(0, 0))
    return s


def style_chart(chart, size=12, color=BODY):
    chart.has_legend = False
    chart.font.size = Pt(size)
    chart.font.name = F
    chart.font.color.rgb = rgb(color)


def bar_chart(slide, x, y, w, h, cats, vals, colors, horizontal=True, fmt='0', labels=None,
              gap=45, label_size=12, cat_size=12, vmin=None, vmax=None):
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series("s", vals)
    kind = XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED
    gf = slide.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.has_title = False
    style_chart(ch, cat_size)
    plot = ch.plots[0]
    plot.gap_width = gap
    plot.vary_by_categories = False
    ser = plot.series[0]
    ser.invert_if_negative = False
    for i, c in enumerate(colors):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = rgb(c)
        pt.format.line.fill.background()
        for dPt in ser._element.findall(qn("c:dPt")):
            if dPt.find(qn("c:idx")).get("val") == str(i) and dPt.find(qn("c:invertIfNegative")) is None:
                dPt.find(qn("c:idx")).addnext(etree.Element(qn("c:invertIfNegative"), val="0"))
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = fmt
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(label_size)
    dl.font.name = FS
    dl.font.color.rgb = rgb(INK)
    if labels:
        for i, lab in enumerate(labels):
            if lab is None:
                continue
            tf = ser.points[i].data_label.text_frame
            tf.text = lab
            r = tf.paragraphs[0].runs[0]
            r.font.size = Pt(label_size)
            r.font.name = FS
            r.font.color.rgb = rgb(INK)
            ser.points[i].data_label.position = XL_LABEL_POSITION.OUTSIDE_END
    va = ch.value_axis
    va.visible = False
    va.has_major_gridlines = False
    va.has_minor_gridlines = False
    if vmin is not None:
        va.minimum_scale = vmin
    if vmax is not None:
        va.maximum_scale = vmax
    ca = ch.category_axis
    ca.format.line.color.rgb = rgb("#C9CDD4")
    ca.tick_labels.font.size = Pt(cat_size)
    ca.tick_labels.font.name = F
    ca.tick_labels.font.color.rgb = rgb(BODY)
    ca.has_major_gridlines = False
    from pptx.enum.chart import XL_TICK_MARK, XL_TICK_LABEL_POSITION
    ca.major_tick_mark = XL_TICK_MARK.NONE
    ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    if horizontal:
        ca.reverse_order = True
    return gf


# ------------------------------------------------------------------ animation engine
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


class Anim:
    """Collects entrance animations for a slide.
    groups: first group may be 'auto' (starts with the slide); others are 'click'."""

    def __init__(self, slide):
        self.slide = slide
        self.groups = []

    def auto(self, *items, step=180, start=0, effect="rise", dur=550):
        self._add("auto", items, step, start, effect, dur)
        return self

    def click(self, *items, step=180, start=0, effect="rise", dur=550):
        self._add("click", items, step, start, effect, dur)
        return self

    def _add(self, trig, items, step, start, effect, dur):
        lst = []
        for i, it in enumerate(items):
            if isinstance(it, tuple):
                shp, eff = it
            else:
                shp, eff = it, effect
            lst.append((shp, eff, start + i * step, dur))
        if trig == "auto" and self.groups and self.groups[-1]["trig"] == "auto":
            self.groups[-1]["items"].extend(lst)
        else:
            self.groups.append({"trig": trig, "items": lst})

    # --- xml
    def build(self):
        if not self.groups:
            return
        self.id = 2
        root = etree.Element(qn("p:timing"))
        tnLst = etree.SubElement(root, qn("p:tnLst"))
        par = etree.SubElement(tnLst, qn("p:par"))
        rootctn = etree.SubElement(par, qn("p:cTn"), id="1", dur="indefinite", restart="never", nodeType="tmRoot")
        rc = etree.SubElement(rootctn, qn("p:childTnLst"))
        seq = etree.SubElement(rc, qn("p:seq"), concurrent="1", nextAc="seek")
        self.id = 2
        main = etree.SubElement(seq, qn("p:cTn"), id=str(self.id), dur="indefinite", nodeType="mainSeq")
        mc = etree.SubElement(main, qn("p:childTnLst"))
        builds = []
        for gi, g in enumerate(self.groups):
            self.id += 1
            outer = etree.SubElement(mc, qn("p:par"))
            octn = etree.SubElement(outer, qn("p:cTn"), id=str(self.id), fill="hold")
            st = etree.SubElement(octn, qn("p:stCondLst"))
            etree.SubElement(st, qn("p:cond"), delay="indefinite")
            if g["trig"] == "auto" and gi == 0:
                c = etree.SubElement(st, qn("p:cond"), evt="onBegin", delay="0")
                etree.SubElement(c, qn("p:tn"), val="2")
            och = etree.SubElement(octn, qn("p:childTnLst"))
            self.id += 1
            inner = etree.SubElement(och, qn("p:par"))
            ictn = etree.SubElement(inner, qn("p:cTn"), id=str(self.id), fill="hold")
            ist = etree.SubElement(ictn, qn("p:stCondLst"))
            etree.SubElement(ist, qn("p:cond"), delay="0")
            ich = etree.SubElement(ictn, qn("p:childTnLst"))
            for j, (shp, eff, delay, dur) in enumerate(g["items"]):
                node = ("afterEffect" if g["trig"] == "auto" else "clickEffect") if j == 0 else "withEffect"
                self._effect(ich, shp, eff, delay, dur, node)
                builds.append(shp)
        prev = etree.SubElement(seq, qn("p:prevCondLst"))
        c = etree.SubElement(prev, qn("p:cond"), evt="onPrev", delay="0")
        etree.SubElement(etree.SubElement(c, qn("p:tgtEl")), qn("p:sldTgt"))
        nxt = etree.SubElement(seq, qn("p:nextCondLst"))
        c = etree.SubElement(nxt, qn("p:cond"), evt="onNext", delay="0")
        etree.SubElement(etree.SubElement(c, qn("p:tgtEl")), qn("p:sldTgt"))
        bld = etree.SubElement(root, qn("p:bldLst"))
        seen = set()
        for shp in builds:
            sid = shp.shape_id
            if sid in seen:
                continue
            seen.add(sid)
            tag = etree.QName(shp._element).localname
            if tag == "sp":
                etree.SubElement(bld, qn("p:bldP"), spid=str(sid), grpId="0", animBg="1")
            elif tag == "graphicFrame":
                b = etree.SubElement(bld, qn("p:bldGraphic"), spid=str(sid), grpId="0")
                etree.SubElement(b, qn("p:bldAsOne"))
        if len(bld) == 0:
            root.remove(bld)
        self.slide._element.append(root)

    def _ctn(self, parent, **kw):
        self.id += 1
        return etree.SubElement(parent, qn("p:cTn"), id=str(self.id), **kw)

    def _tgt(self, parent, shp):
        t = etree.SubElement(parent, qn("p:tgtEl"))
        etree.SubElement(t, qn("p:spTgt"), spid=str(shp.shape_id))

    def _set_visible(self, ch, shp):
        s = etree.SubElement(ch, qn("p:set"))
        cb = etree.SubElement(s, qn("p:cBhvr"))
        ct = self._ctn(cb, dur="1", fill="hold")
        etree.SubElement(etree.SubElement(ct, qn("p:stCondLst")), qn("p:cond"), delay="0")
        self._tgt(cb, shp)
        al = etree.SubElement(cb, qn("p:attrNameLst"))
        etree.SubElement(al, qn("p:attrName")).text = "style.visibility"
        to = etree.SubElement(s, qn("p:to"))
        etree.SubElement(to, qn("p:strVal"), val="visible")

    def _anim_effect(self, ch, shp, filt, dur):
        ae = etree.SubElement(ch, qn("p:animEffect"), transition="in", filter=filt)
        cb = etree.SubElement(ae, qn("p:cBhvr"))
        self._ctn(cb, dur=str(dur))
        self._tgt(cb, shp)

    def _anim_prop(self, ch, shp, attr, v0, v1, dur):
        a = etree.SubElement(ch, qn("p:anim"), calcmode="lin", valueType="num")
        cb = etree.SubElement(a, qn("p:cBhvr"), additive="base")
        self._ctn(cb, dur=str(dur), fill="hold")
        self._tgt(cb, shp)
        al = etree.SubElement(cb, qn("p:attrNameLst"))
        etree.SubElement(al, qn("p:attrName")).text = attr
        tl = etree.SubElement(a, qn("p:tavLst"))
        for tm, v in (("0", v0), ("100000", v1)):
            tav = etree.SubElement(tl, qn("p:tav"), tm=tm)
            etree.SubElement(etree.SubElement(tav, qn("p:val")), qn("p:strVal"), val=v)

    def _effect(self, parent, shp, eff, delay, dur, node):
        preset = {"fade": ("10", "0"), "wipe": ("22", "8"), "rise": ("42", "0"),
                  "zoom": ("53", "16"), "wipeup": ("22", "4")}[eff]
        p = etree.SubElement(parent, qn("p:par"))
        ct = self._ctn(p, presetID=preset[0], presetClass="entr", presetSubtype=preset[1],
                       fill="hold", nodeType=node)
        if etree.QName(shp._element).localname in ("sp", "graphicFrame"):
            ct.set("grpId", "0")
        st = etree.SubElement(ct, qn("p:stCondLst"))
        etree.SubElement(st, qn("p:cond"), delay=str(delay))
        ch = etree.SubElement(ct, qn("p:childTnLst"))
        self._set_visible(ch, shp)
        if eff == "fade":
            self._anim_effect(ch, shp, "fade", dur)
        elif eff == "wipe":
            self._anim_effect(ch, shp, "wipe(left)", dur)
        elif eff == "wipeup":
            self._anim_effect(ch, shp, "wipe(down)", dur)
        elif eff == "rise":
            self._anim_effect(ch, shp, "fade", dur)
            self._anim_prop(ch, shp, "ppt_x", "#ppt_x", "#ppt_x", dur)
            self._anim_prop(ch, shp, "ppt_y", "#ppt_y+0.035", "#ppt_y", dur)
        elif eff == "zoom":
            self._anim_effect(ch, shp, "fade", dur)
            self._anim_prop(ch, shp, "ppt_w", "#ppt_w*0.70", "#ppt_w", dur)
            self._anim_prop(ch, shp, "ppt_h", "#ppt_h*0.70", "#ppt_h", dur)


def transition(slide, kind="fade", speed="med"):
    tr = etree.Element(qn("p:transition"), spd=speed)
    etree.SubElement(tr, qn("p:" + kind))
    # transition must come before timing
    timing = slide._element.find(qn("p:timing"))
    if timing is not None:
        timing.addprevious(tr)
    else:
        slide._element.append(tr)


def notes(slide, i):
    t = SLIDES_TEXT[i]
    lines = [f"SPEAKER: {t['speaker']}    |    TIME: {t['time']}", ""]
    lines.append("SCRIPT   (EN = English, UR = Urdu: use whichever you prefer)")
    lines += [t["script"].strip(), ""]
    if t.get("engage"):
        lines += ["AUDIENCE INTERACTION", t["engage"].strip(), ""]
    if t.get("points"):
        lines += ["KEY POINTS / IF ASKED"] + ["- " + p for p in t["points"]]
    slide.notes_slide.notes_text_frame.text = "\n".join(lines)


def new_slide():
    return prs.slides.add_slide(BLANK)


# ================================================================== SLIDE 1 - HOOK
def s_hook():
    s = new_slide()
    bg(s, NAVY)
    hook_img, real = photo("hook", None)
    if hook_img:
        picture(s, hook_img, 0, 0, SW, SH, alpha=22)
    grad_rect(s, 0, 0, SW, SH, NAVY, 0, 0)
    k = text(s, 0.8, 0.55, 8, 0.35, "BEFORE WE INTRODUCE OURSELVES, A QUICK QUESTION", size=12,
             color=WHEAT, font=FS, spacing=2.2)
    q = text(s, 0.8, 0.95, 11.8, 1.6,
             [[("One day of hard labour in Multan.", {"color": "#FFFFFF"})],
              [("How many kilograms of ", {"color": "#FFFFFF"}), ("atta", {"color": WHEAT}),
               (" can it buy?", {"color": "#FFFFFF"})]],
             size=36, font=FS, line_spacing=1.0)
    sack = os.path.join(ART, "sack.png")
    sack_red = os.path.join(ART, "sack_red.png")
    ghost = os.path.join(ART, "sack_ghost.png")
    sw_, sh_, gap = 0.44, 0.55, 0.035
    x0 = 3.25

    def row(y, label, sub, kg, img, val_color, ghost_to=None, extra=None):
        grp = s.shapes.add_group_shape()
        text(s, 0.8, y + 0.02, 2.35, 0.45, label, size=24, color="#FFFFFF", font=FS, parent=grp)
        text(s, 0.8, y + 0.47, 2.4, 0.3, sub, size=11, color="#9AA6BC", parent=grp)
        if ghost_to:
            for i in range(int(kg), int(ghost_to) + 1):
                frac = min(1.0, ghost_to - i)
                if frac <= 0:
                    break
                picture(s, ghost, x0 + i * (sw_ + gap), y + 0.12, sw_ * frac, sh_, parent=grp,
                        crop_right=1 - frac if frac < 1 else None)
        full = int(kg)
        for i in range(full):
            picture(s, img, x0 + i * (sw_ + gap), y + 0.12, sw_, sh_, parent=grp)
        frac = kg - full
        if frac > 0.05:
            picture(s, img, x0 + full * (sw_ + gap), y + 0.12, sw_ * frac, sh_, parent=grp,
                    crop_right=1 - frac)
        text(s, 11.75, y + 0.05, 1.4, 0.6, [[(f"{kg}", {"size": 30}), (" kg", {"size": 16})]],
             color=val_color, font=FB, parent=grp, align="l")
        if extra:
            text(s, 11.75, y + 0.6, 1.5, 0.3, extra, size=11, color=val_color, font=FS, parent=grp)
        return grp

    r1 = row(2.75, "2020", "Wage Rs 700  ·  atta Rs 40/kg", 17.4, sack, WHEAT)
    r2 = row(3.95, "April 2023", "Wage Rs 816  ·  atta Rs 130/kg", 6.3, sack_red, "#F08A73", ghost_to=17.4,
             extra="the crisis")
    r3 = row(5.15, "Aug 2026", "latest data", 8.7, sack, WHEAT, ghost_to=17.4, extra="falling again ↘")
    punch = text(s, 0.8, 6.45, 11.8, 0.6,
                 [[("Same work. Same hours. ", {"color": "#FFFFFF"}),
                   ("One-third of the food.", {"color": WHEAT})]], size=26, font=FS)
    text(s, 0.8, 7.08, 9, 0.25, "Source: WFP / Pakistan Bureau of Statistics retail prices; kg of wheat flour bought by one day's unskilled wage, Multan.",
         size=9, color="#6C7A93")
    dark_footer(s, 1)
    a = Anim(s)
    a.auto(k, q, step=250)
    a.click(r1, effect="wipe", dur=900)
    a.click(r2, effect="wipe", dur=900)
    a.click(r3, effect="wipe", dur=900)
    a.click(punch, effect="zoom", dur=600)
    a.build()
    transition(s, "fade")
    notes(s, 0)


# ================================================================== SLIDE 2 - TITLE
def s_title():
    s = new_slide()
    bg(s, NAVY)
    img, real = photo("title", os.path.join(ART, "wheat_field.png"))
    picture(s, img, 0, 0, SW, SH)
    grad_rect(s, 0, 0, 11.5, SH, NAVY, 0, 0, angle=0, stops=((0, 97), (50000, 88), (100000, 0)))
    grad_rect(s, 0, 5.2, SW, 2.3, NAVY, 0, 85, angle=90)
    k = text(s, 0.8, 1.35, 8, 0.35, "MS STATISTICS & DATA SCIENCE  ·  NUST", size=13, color=WHEAT, font=FS, spacing=3)
    t = text(s, 0.75, 1.75, 8.5, 2.4, [["Beyond the"], ["Price Tag"]], size=66, color="#FFFFFF", font=FB,
             line_spacing=0.88)
    rule = box(s, 0.82, 4.25, 1.3, 0.07, fill=WHEAT)
    sub = text(s, 0.8, 4.5, 8.0, 1.0,
               [["Forecasting food price shocks in Pakistan,"], ["one month before they happen"]],
               size=22, color=CREAM, font=FL, line_spacing=1.05)
    names = text(s, 0.8, 5.95, 9, 0.4,
                 [[("Muhammad Haris", {"color": "#FFFFFF"}), ("     ·     ", {"color": WHEAT}),
                   ("Abdullah Salfi", {"color": "#FFFFFF"}), ("     ·     ", {"color": WHEAT}),
                   ("Summiya", {"color": "#FFFFFF"})]], size=17, font=FS)
    instr = text(s, 0.8, 6.42, 9, 0.4,
                 [[("Course instructor:  ", {"color": "#9AA6BC"}), ("Dr. Hayyat", {"color": WHEAT, "font": FS}),
                   ("     ·     Statistical Learning & AI  ·  Semester Project", {"color": "#9AA6BC"})]], size=13)
    a = Anim(s)
    a.auto(k, t, (rule, "wipe"), sub, names, instr, step=220)
    a.build()
    transition(s, "fade", "slow")
    notes(s, 1)


# ================================================================== SLIDE 3 - PROBLEM
def s_problem():
    s = new_slide()
    k, hl = header(s, 3, "01 · The problem", "Since 2015, wages rose 151%. Most food rose faster.",
                   "Problem", "Abdullah Salfi")
    cap = text(s, 0.6, 1.62, 7.2, 0.3, "Price increase, 2015 average → last 12 months (5-city average, nominal PKR)",
               size=11, color=MUTED)
    cats = ["Rice (coarse)", "Ghee", "Wheat", "Cooking oil", "Eggs", "Atta (wheat flour)", "Sugar",
            "Milk", "Daily wage (unskilled)", "Chicken", "Lentils (moong)"]
    vals = [244, 230, 220, 216, 204, 177, 175, 168, 151, 149, 141]
    cols = [WHEAT] * 8 + [TEAL] + ["#D8CDB8"] * 2
    ch = bar_chart(s, 0.45, 1.9, 7.4, 5.05, cats, vals, cols, fmt='"+"0"%"', gap=38, cat_size=12.5,
                   label_size=12, vmax=290)
    # timeline card
    tl = s.shapes.add_group_shape()
    c = box(s, 8.25, 1.75, 4.5, 3.95, fill=CARD, line=LINE, radius=0.04, parent=tl)
    soft_shadow(c)
    text(s, 8.55, 1.92, 4, 0.3, "IT CAME IN SHOCKS", size=11, color=AMBER, font=FS, spacing=2, parent=tl)
    box(s, 8.74, 2.45, 0.04, 3.0, fill="#E2D9C8", parent=tl)
    events = [("2020", "COVID-19", "2× the usual number of >10% monthly price jumps", WHEAT),
              ("2022", "Floods + fuel shock", "Diesel +60% in a single month (June)", "#E07A5F"),
              ("2023", "Atta crisis", "Atta Rs 40 → Rs 130/kg in Multan (vs 2020); inflation ≈ 38%", RED),
              ("2026", "Rising again", "Atta affordability back near crisis levels", WHEAT)]
    ev_shapes = []
    for i, (yr, ttl, sub, col) in enumerate(events):
        y = 2.38 + i * 0.8
        g = s.shapes.add_group_shape()
        box(s, 8.65, y + 0.06, 0.22, 0.22, fill=col, shape=MSO_SHAPE.OVAL, parent=g)
        text(s, 9.05, y - 0.02, 3.6, 0.3, [[(yr + "  ", {"font": FB, "color": col}), (ttl, {"font": FS, "color": INK})]],
             size=14, parent=g)
        text(s, 9.05, y + 0.29, 3.55, 0.45, sub, size=11, color=BODY, parent=g)
        ev_shapes.append(g)
    callout = box(s, 8.25, 5.88, 4.5, 1.05, fill=NAVY, radius=0.06)
    shape_text(callout, [[("Price reports tell us what ", {"color": "#FFFFFF"}), ("already happened.", {"color": "#FFFFFF", "font": FS})],
                         [("Nobody tells us what happens ", {"color": "#FFFFFF"}), ("next month.", {"color": WHEAT, "font": FS})]],
               size=14, margin=(0.25, 0.1), line_spacing=1.1)
    a = Anim(s)
    a.auto(cap, (ch, "wipe"), step=150, dur=800)
    a.click(c, *ev_shapes, step=250)
    a.click(callout, effect="zoom")
    a.build()
    transition(s)
    notes(s, 2)


# ================================================================== SLIDE 4 - DATA
def s_data():
    s = new_slide()
    header(s, 4, "02 · The data", "Official prices, 22 years, and an audit before any modelling.",
           "Data", "Abdullah Salfi")
    # source chain
    chain = [("Pakistan Bureau\nof Statistics", "collects prices"),
             ("UN World Food\nProgramme", "publishes them openly (HDX)"),
             ("Our project", "audits, models, forecasts")]
    chain_shapes = []
    for i, (t1, t2) in enumerate(chain):
        x = 0.6 + i * 2.62
        g = s.shapes.add_group_shape()
        c = box(s, x, 1.8, 2.3, 1.15, fill=NAVY if i == 2 else CARD, line=None if i == 2 else LINE,
                radius=0.08, parent=g)
        if i != 2:
            soft_shadow(c)
        shape_text(c, [[(t1, {"font": FS, "size": 13.5, "color": WHEAT if i == 2 else INK})],
                       [(t2, {"size": 10.5, "color": "#C9D1DE" if i == 2 else MUTED})]],
                   align="c", margin=(0.1, 0.05), line_spacing=1.0)
        chain_shapes.append(g)
        if i < 2:
            ar = text(s, x + 2.3, 2.12, 0.32, 0.5, "›", size=30, color=AMBER, font=FS, align="c", parent=g)
    # stat tiles
    tiles = [("22", "years of monthly prices", "Jan 2004 – Aug 2026"),
             ("62", "price series", "13 foods × 5 cities"),
             ("96.9%", "of months observed", "after quality rules"),
             ("0", "prices invented", "gaps never filled")]
    tile_shapes = []
    for i, (big, l1, l2) in enumerate(tiles):
        x = 0.6 + (i % 2) * 3.93
        y = 3.25 + (i // 2) * 1.32
        g = s.shapes.add_group_shape()
        c = box(s, x, y, 3.75, 1.18, fill=CARD, line=LINE, radius=0.06, parent=g)
        soft_shadow(c)
        text(s, x + 0.2, y + 0.1, 1.75, 0.95, big, size=34, color=TEAL if i < 3 else RED, font=FB, anchor="m", parent=g)
        text(s, x + 1.85 if len(big) > 3 else x + 1.35, y + 0.22, 2.3, 0.8,
             [[(l1, {"font": FS, "color": INK, "size": 13.5})], [(l2, {"size": 11, "color": MUTED})]],
             parent=g, line_spacing=1.0)
        tile_shapes.append(g)
    # cities + bonus
    cities = text(s, 0.6, 5.98, 7.7, 0.35,
                  [[("Cities:  ", {"font": FS, "color": INK}),
                    ("Karachi  ·  Lahore  ·  Multan  ·  Peshawar  ·  Quetta", {"color": BODY})]], size=13)
    bonus = text(s, 0.6, 6.33, 7.7, 0.6,
                 [[("Bonus series:  ", {"font": FS, "color": INK}),
                   ("diesel, petrol and the daily wage. Rule fixed before modelling: keep a series only with ≥ 8 years of data and ≤ 20% missing.",
                    {"color": BODY})]], size=12)
    chart, w, h = chart_card(s, os.path.join(CHARTS, "fig01_coverage_heatmap.png"), 8.4, 1.62, h=4.95,
                             caption=None)
    leg = text(s, 8.4, 6.65, 4.3, 0.3,
               [[("■ ", {"color": TEAL}), ("real observed price   ", {}), ("■ ", {"color": "#E8853A"}),
                 ("rejected: too many gaps", {})]], size=10.5, color=MUTED)
    a = Anim(s)
    a.auto(*chain_shapes, step=220)
    a.auto(*tile_shapes, step=150, start=700)
    a.auto(cities, bonus, step=150, start=1300)
    a.click(chart, leg, effect="fade", dur=700)
    a.build()
    transition(s)
    notes(s, 3)


# ================================================================== SLIDE 5 - EDA
def s_eda():
    s = new_slide()
    header(s, 5, "03 · What the data says", "What you buy matters 7× more than where you live.",
           "Patterns", "Abdullah Salfi")
    poll = box(s, 7.05, 1.75, 5.7, 1.1, fill=NAVY, radius=0.08)
    shape_text(poll, [[("QUICK POLL  ", {"font": FS, "color": WHEAT, "size": 11, "spacing": 2})],
                      [("Which price is the most unstable: ", {"color": "#FFFFFF"}),
                       ("atta, milk or chicken?", {"color": WHEAT, "font": FS})]],
               size=16, margin=(0.3, 0.08), line_spacing=1.05)
    chart, w, h = chart_card(s, os.path.join(CHARTS, "fig06_volatility_heatmap.png"), 0.6, 1.62, h=5.25)
    # comparison block
    cmp = s.shapes.add_group_shape()
    c = box(s, 7.05, 3.05, 5.7, 2.05, fill=CARD, line=LINE, radius=0.05, parent=cmp)
    soft_shadow(c)
    text(s, 7.3, 3.17, 5.3, 0.3, [[("Volatility", {"font": FS, "color": INK}),
                                   (" = standard deviation of the monthly % change", {"color": MUTED})]],
         size=11.5, parent=cmp)
    # foods bar
    text(s, 7.3, 3.6, 1.5, 0.3, "Across foods", size=12.5, color=INK, font=FS, parent=cmp)
    box(s, 8.85, 3.66, 2.9 * 2.1 / 14.9, 0.22, fill="#D8CDB8", parent=cmp)
    box(s, 8.85, 3.94, 2.9, 0.22, fill=WHEAT, parent=cmp)
    text(s, 8.85 + 2.9 * 2.1 / 14.9 + 0.08, 3.6, 1.2, 0.3, "milk 2.1", size=10.5, color=MUTED, parent=cmp)
    text(s, 8.85, 4.15, 1.6, 0.3, "chicken 14.9", size=10.5, color=MUTED, parent=cmp)
    text(s, 11.85, 3.62, 0.85, 0.6, "7×", size=30, color=AMBER, font=FB, parent=cmp, align="r")
    # cities bar
    text(s, 7.3, 4.5, 1.5, 0.3, "Across cities", size=12.5, color=INK, font=FS, parent=cmp)
    box(s, 8.85, 4.56, 2.9 * 5.5 / 14.9, 0.22, fill="#9FC9C5", parent=cmp)
    box(s, 8.85, 4.82, 2.9 * 6.0 / 14.9, 0.22, fill=TEAL, parent=cmp)
    text(s, 8.85 + 2.9 * 6.0 / 14.9 + 0.08, 4.68, 1.8, 0.3, "5.5 – 6.0", size=10.5, color=MUTED, parent=cmp)
    text(s, 11.85, 4.5, 0.85, 0.6, "1.1×", size=24, color=TEAL, font=FB, parent=cmp, align="r")
    f1 = box(s, 7.05, 5.28, 2.78, 1.6, fill=CARD, line=LINE, radius=0.06)
    soft_shadow(f1)
    shape_text(f1, [[("2–3×", {"font": FB, "size": 24, "color": RED})],
                    [("more >10% monthly jumps in crisis years (14.7% of months in 2022)", {"size": 11.5})]],
               anchor="t", margin=(0.18, 0.12), line_spacing=1.0)
    f2 = box(s, 9.97, 5.28, 2.78, 1.6, fill=CARD, line=LINE, radius=0.06)
    soft_shadow(f2)
    shape_text(f2, [[("Real seasons", {"font": FB, "size": 19, "color": TEAL})],
                    [("Wheat gets cheaper at the Apr–May harvest; sugar when cane-crushing starts", {"size": 11.5})]],
               anchor="t", margin=(0.18, 0.12), line_spacing=1.0)
    a = Anim(s)
    a.auto(poll, effect="zoom")
    a.click(chart, effect="fade", dur=700)
    a.click(cmp)
    a.click(f1, f2, step=250)
    a.build()
    transition(s)
    notes(s, 4)


# ================================================================== SLIDE 6 - PCA + K-MEANS
def s_clusters():
    s = new_slide()
    header(s, 6, "04 · Price personalities  (PCA + K-means)",
           "Foods have 3 price personalities; staples were hit hardest.",
           "Patterns", "Summiya", head_size=30)
    steps = ["9 traits per series", "Standardise", "PCA: 3 components\nkeep 89% of info",
             "K-means: 3 groups", "Silhouette 0.64\nBootstrap ARI 1.00"]
    step_shapes = []
    x = 0.6
    widths = [2.35, 2.05, 2.75, 2.6, 2.25]
    for i, (st, w) in enumerate(zip(steps, widths)):
        sh = box(s, x, 1.62, w, 0.78, fill=NAVY if i == 4 else "#EFE7D8", shape=MSO_SHAPE.CHEVRON if 0 < i < 4 else
                 (MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.ROUNDED_RECTANGLE))
        if i == 4:
            sh.adjustments[0] = 0.12
        shape_text(sh, st, size=12, color="#FFFFFF" if i == 4 else INK, font=FS, align="c",
                   margin=(0.05, 0.02), line_spacing=0.95)
        step_shapes.append(sh)
        x += w + (0.02 if i < 3 else 0.12)
    chart, w, h = chart_card(s, os.path.join(CHARTS, "fig11_pca_biplot_clusters.png"), 0.6, 2.62, w=5.6)
    capt = text(s, 0.6, 2.62 + h + 0.05, 5.75, 0.3, "Each dot = one food in one city, placed by PCA. Eggs & chicken sit far apart.",
                size=10.5, color=MUTED)
    personas = [
        ("🍗", "Volatile perishables", "Eggs, chicken", "Boom and bust: a >10% jump in 1 of every 4 months", "24%", "months with a >10% jump", "#2D7DD2"),
        ("🌾", "Crisis-sensitive staples", "Atta, wheat, sugar, daal",
         "Rose fastest in the 2022–23 crisis, faster than eggs & chicken (3.0%)", "3.5%", "rise per month in the crisis", "#E8853A"),
        ("🛢️", "Sticky staples", "Cooking oil, ghee, milk, rice", "Price stays frozen, then jumps up", "46%",
         "of months: no change at all", TEAL),
    ]
    cards = []
    for i, (emo, name, members, desc, stat, statlab, col) in enumerate(personas):
        y = 2.62 + i * 1.42
        g = s.shapes.add_group_shape()
        c = box(s, 6.6, y, 6.15, 1.25, fill=CARD, line=LINE, radius=0.06, parent=g)
        soft_shadow(c)
        box(s, 6.6, y, 0.1, 1.25, fill=col, parent=g)
        text(s, 6.82, y + 0.22, 0.7, 0.7, emo, size=28, font=EMOJI, parent=g, align="c")
        text(s, 7.55, y + 0.1, 3.3, 1.1,
             [[(name, {"font": FS, "size": 15, "color": INK})],
              [(members, {"size": 11.5, "color": col, "font": FS})],
              [(desc, {"size": 10.5, "color": BODY})]], parent=g, line_spacing=1.0)
        text(s, 10.85, y + 0.1, 1.8, 0.6, stat, size=28, color=col, font=FB, align="r", parent=g)
        text(s, 10.65, y + 0.72, 2.0, 0.45, statlab, size=10, color=MUTED, align="r", parent=g)
        cards.append(g)
    hi = box(s, 6.55, 2.62 + 1.42 - 0.05, 6.25, 1.35, line=RED, radius=0.07, line_w=2.5)
    tag = pill(s, 11.0, 2.62 + 1.42 - 0.2, 1.7, 0.3, "HIT HARDEST", RED, size=10)
    a = Anim(s)
    a.auto(*step_shapes, step=200, effect="wipe")
    a.click(chart, capt, effect="fade", step=100)
    a.click(*cards, step=250)
    a.click(hi, tag, effect="zoom", step=120)
    a.build()
    transition(s)
    notes(s, 5)


# ================================================================== SLIDE 7 - FORECAST DESIGN
def s_design():
    s = new_slide()
    header(s, 7, "05 · How we forecast",
           "We forecast next month's % change, and tested it like real life.",
           "Forecast", "Summiya", head_size=30)
    cols = [
        ("Predict the change, not the price",
         [("Tree models can't predict above anything they've seen, and atta doubled in a year. % changes stay in a stable range.", {})],
         "y = 100 · ln( price next month ÷ price now )"),
        ("36 features, all known at month-end",
         [("Recent changes · trends · volatility · gap from 12-month average · seasonal history · same food nationwide · diesel & petrol · food & city", {})],
         "one global model learns from all 62 series"),
        ("Simple → complex models",
         [("Naive:  “next month = this month”", {"font": FS}), ("\nElastic Net  →  Random Forest  →  XGBoost", {})],
         "every model must beat the naive guess"),
    ]
    col_shapes = []
    for i, (t1, body, foot) in enumerate(cols):
        x = 0.6 + i * 4.1
        g = s.shapes.add_group_shape()
        c = box(s, x, 1.72, 3.9, 2.55, fill=CARD, line=LINE, radius=0.05, parent=g)
        soft_shadow(c)
        number_badge(s, x + 0.22, 1.92, 0.42, i + 1, parent=g)
        text(s, x + 0.8, 1.9, 2.95, 0.5, t1, size=14.5, color=INK, font=FS, parent=g, line_spacing=0.95)
        text(s, x + 0.25, 2.55, 3.45, 1.2, [body], size=11.5, color=BODY, parent=g, line_spacing=1.05)
        fb = box(s, x + 0.2, 3.65, 3.5, 0.45, fill="#F3EEE4", radius=0.2, parent=g)
        shape_text(fb, foot, size=10.5, color=AMBER, font=FS, align="c", margin=(0.05, 0.0))
        col_shapes.append(g)
    # timeline
    text_lbl = text(s, 0.6, 4.5, 6, 0.3, "NO PEEKING AT THE FUTURE", size=11, color=AMBER, font=FS, spacing=2)
    x0, x1 = 0.6, 12.75
    years = list(range(2014, 2027))
    unit = (x1 - x0) / (2026.67 - 2014)
    def X(yr): return x0 + (yr - 2014) * unit
    segs = [(2014, 2020, NAVY, "TRAIN  2014–2019"), (2020, 2022, AMBER, "TUNE  2020–21"),
            (2022, 2026.67, TEAL, "TEST  Jan 2022 – Aug 2026  ·  untouched, includes the crisis")]
    seg_shapes = []
    for a_, b_, col, lab in segs:
        sh = box(s, X(a_), 4.85, X(b_) - X(a_) - 0.03, 0.5, fill=col)
        shape_text(sh, lab, size=11.5, color="#FFFFFF", font=FS, align="c", margin=(0.05, 0))
        seg_shapes.append(sh)
    ticks = s.shapes.add_group_shape()
    for y in years:
        text(s, X(y) - 0.3, 5.38, 0.6, 0.22, str(y), size=9, color=MUTED, align="c", parent=ticks)
    # walk-forward staircase
    wf = s.shapes.add_group_shape()
    for k_ in range(4):
        yy = 5.72 + k_ * 0.2
        end = X(2022 + k_ / 12 * 3.5)
        box(s, x0, yy, end - x0, 0.1, fill="#D5DAE2", parent=wf)
        box(s, end + 0.04, yy - 0.03, 0.16, 0.16, fill=TEAL, shape=MSO_SHAPE.OVAL, parent=wf)
    text(s, 9.55, 5.62, 3.25, 1.2,
         [[("Walk-forward: ", {"font": FS, "color": INK}),
           ("retrain on everything before a month, forecast that month, step forward.", {})],
          [("56 retrainings  ·  3,469 real out-of-sample forecasts", {"font": FS, "color": TEAL})]],
         size=11.5, color=BODY, parent=wf, line_spacing=1.05)
    a = Anim(s)
    a.auto(*col_shapes, step=250)
    a.click(text_lbl, *seg_shapes, ticks, effect="wipe", step=300, dur=600)
    a.click(wf, effect="wipe", dur=900)
    a.build()
    transition(s)
    notes(s, 6)


# ================================================================== SLIDE 8 - PLOT TWIST
def s_twist():
    s = new_slide()
    header(s, 8, "06 · Plot twist", "Round 1: plain ML could not beat “next month = this month”.",
           "Forecast", "Summiya")
    poll = box(s, 0.6, 1.72, 5.8, 1.05, fill=NAVY, radius=0.08)
    shape_text(poll, [[("HANDS UP  ", {"font": FS, "color": WHEAT, "size": 11, "spacing": 2})],
                      [("Who thinks XGBoost easily beats ", {"color": "#FFFFFF"}),
                       ("“no change”?", {"color": WHEAT, "font": FS})]],
               size=16, margin=(0.3, 0.08), line_spacing=1.05)
    cap = text(s, 0.6, 2.95, 5.8, 0.3, "Error reduction vs the naive forecast (test 2022–26, higher = better)",
               size=11, color=MUTED)
    ch = bar_chart(s, 0.5, 3.2, 5.9, 2.6, ["Elastic Net", "XGBoost", "Random Forest"], [-1.6, -1.3, 2.8],
                   [RED, RED, TEAL], fmt='+0.0"%";-0.0"%"', gap=55, cat_size=13, label_size=14, vmin=-4, vmax=5)
    verdict = box(s, 0.6, 5.95, 5.8, 0.95, fill="#FBE9E7", radius=0.08)
    shape_text(verdict, [[("Best model only +2.8%, and ", {}), ("not significant", {"font": FS, "color": RED}),
                          (" (Diebold–Mariano p = 0.18). Seasonal naive was 46% worse.", {})]],
               size=12.5, color=INK, margin=(0.25, 0.08))
    # why
    why_t = text(s, 6.85, 1.72, 5.9, 0.4, [[("So we asked: ", {"color": INK}), ("why?", {"color": AMBER})]],
                 size=20, font=FS)
    hist = picture(s, os.path.join(ART, "sticky_hist.png"), 6.75, 2.12, 6.1)
    expl = box(s, 6.85, 5.95, 5.9, 0.95, fill=NAVY, radius=0.08)
    shape_text(expl, [[("Trained on squared error → learns the ", {"color": "#FFFFFF"}), ("mean", {"color": "#F08A73", "font": FS}),
                       (".  Scored on absolute error → best guess is the ", {"color": "#FFFFFF"}),
                       ("median", {"color": "#7FD1C9", "font": FS}), (".", {"color": "#FFFFFF"})],
                      [("The model wasn't weak: its goal didn't match the exam.", {"color": WHEAT, "font": FS})]],
               size=12.5, margin=(0.25, 0.06), line_spacing=1.05)
    a = Anim(s)
    a.auto(poll, effect="zoom")
    a.click(cap, (ch, "wipe"), verdict, step=300, dur=700)
    a.click(why_t, hist, step=250, effect="fade")
    a.click(expl, effect="rise")
    a.build()
    transition(s)
    notes(s, 7)


# ================================================================== SLIDE 9 - FIX + RESULT
def s_fix():
    s = new_slide()
    header(s, 9, "07 · The fix", "Matching the training goal to the score turned a loss into a significant win.",
           "Forecast", "Muhammad Haris", head_size=27)
    fixes = [("Fix 1", "Train on absolute error", "XGBoost with L1 loss learns the median, not the mean."),
             ("Fix 2", "Shrink toward “no change”", "final forecast = 0.7 × model forecast\n0.7 chosen on 2020–21 validation only")]
    fx = []
    for i, (tag, t1, t2) in enumerate(fixes):
        y = 1.78 + i * 1.68
        g = s.shapes.add_group_shape()
        c = box(s, 0.6, y, 4.75, 1.5, fill=CARD, line=LINE, radius=0.06, parent=g)
        soft_shadow(c)
        pill(s, 0.85, y + 0.2, 0.85, 0.32, tag.upper(), TEAL, size=10, parent=g)
        text(s, 0.85, y + 0.58, 4.3, 0.4, t1, size=16, color=INK, font=FS, parent=g)
        text(s, 0.85, y + 0.95, 4.3, 0.55, t2, size=11.5, color=BODY, parent=g, line_spacing=1.0)
        fx.append(g)
    honest = box(s, 0.6, 5.2, 4.75, 1.63, fill="#F3EEE4", radius=0.06)
    shape_text(honest, [[("PLAYING FAIR", {"font": FS, "color": AMBER, "size": 10.5, "spacing": 2})],
                        [("Final model picked by its validation score, not its test score. "
                          "Round-1 results are reported too.", {"size": 12})]],
               color=INK, anchor="m", margin=(0.25, 0.15), line_spacing=1.05)
    kpis = [("4.2%", "lower error than naive", "MAE 4.02 vs 4.20 % pts  ·  ≈ Rs 11 per forecast", TEAL),
            ("p = 0.006", "Diebold–Mariano test", "the improvement is real, not luck", INK),
            ("66.6%", "direction correct", "vs 57.9% for “always predict a rise”", TEAL),
            ("3 / 3", "food groups beat naive", "perishables −7.7%  ·  grains −1.8%  ·  sticky −2.8% error", INK)]
    kp = []
    for i, (big, l1, l2, col) in enumerate(kpis):
        x = 5.7 + (i % 2) * 3.55
        y = 1.78 + (i // 2) * 2.6
        g = s.shapes.add_group_shape()
        c = box(s, x, y, 3.4, 2.45, fill=CARD, line=LINE, radius=0.05, parent=g)
        soft_shadow(c)
        box(s, x, y, 3.4, 0.09, fill=col, parent=g)
        text(s, x + 0.25, y + 0.3, 3.0, 0.9, big, size=40 if len(big) < 6 else 32, color=col, font=FB, parent=g)
        text(s, x + 0.25, y + 1.25, 3.0, 1.1, [[(l1, {"font": FS, "size": 15, "color": INK})],
                                                [(l2, {"size": 11, "color": MUTED})]], parent=g, line_spacing=1.05)
        kp.append(g)
    a = Anim(s)
    a.auto(*fx, step=300)
    a.click(*kp, step=220, effect="zoom")
    a.click(honest, effect="fade")
    a.build()
    transition(s)
    notes(s, 8)


# ================================================================== SLIDE 10 - SHAP
def s_shap():
    s = new_slide()
    header(s, 10, "08 · Inside the model  (SHAP)",
           "What the model learned: cities follow the national trend, about one month later.",
           "Forecast", "Muhammad Haris", head_size=27)
    cats = ["Same food: nationwide change", "Usual change in this calendar month", "Food type",
            "All foods: nationwide change", "Same food: 3-month national trend", "Change this month",
            "Change last month", "Gap from 12-month average", "Petrol change", "Diesel change", "City"]
    vals = [1.189, 0.518, 0.321, 0.318, 0.247, 0.232, 0.219, 0.208, 0.166, 0.151, 0.004]
    cols = [TEAL] + ["#9FC9C5"] * 9 + [RED]
    labels = [None] * 10 + ["≈ 0"]
    cap = text(s, 0.6, 1.66, 7.5, 0.3, "Average impact on a forecast, mean |SHAP| (% points), 1,000 test forecasts",
               size=11, color=MUTED)
    ch = bar_chart(s, 0.45, 1.92, 7.6, 5.0, cats, vals, cols, fmt="0.00", labels=labels, gap=35,
                   cat_size=11.5, label_size=11, vmax=1.45)
    ins = [("National moves spread to cities", "When a food rises nationwide, each city tends to follow next month."),
           ("Seasons are learned", "Harvest months pull forecasts down; lean months push them up."),
           ("Prices snap back", "Far above the 12-month average → the forecast leans down (mean reversion)."),
           ("City ≈ 0", "Third confirmation: what you buy matters, not where.")]
    shapes = []
    for i, (t1, t2) in enumerate(ins):
        y = 1.75 + i * 1.18
        g = s.shapes.add_group_shape()
        c = box(s, 8.35, y, 4.4, 1.05, fill=CARD, line=LINE, radius=0.07, parent=g)
        soft_shadow(c)
        number_badge(s, 8.52, y + 0.3, 0.42, i + 1, fill=RED if i == 3 else TEAL, parent=g)
        text(s, 9.1, y + 0.1, 3.55, 0.9, [[(t1, {"font": FS, "size": 13.5, "color": INK})],
                                          [(t2, {"size": 11, "color": BODY})]], parent=g, line_spacing=1.0)
        shapes.append(g)
    note = text(s, 8.35, 6.55, 4.4, 0.35, "SHAP explains the model, not the economy (no causal claims).",
                size=10.5, color=MUTED)
    a = Anim(s)
    a.auto(cap, (ch, "wipe"), step=150, dur=900)
    a.click(*shapes, note, step=230)
    a.build()
    transition(s)
    notes(s, 9)


# ================================================================== SLIDE 11 - TRUST
def s_trust():
    s = new_slide()
    header(s, 11, "09 · Can we trust it?",
           "Honest uncertainty ranges, and a warning system that catches 2× more price jumps.",
           "Trust", "Muhammad Haris", head_size=27)
    # left card: conformal
    L = s.shapes.add_group_shape()
    c = box(s, 0.6, 1.72, 5.95, 5.18, fill=CARD, line=LINE, radius=0.04, parent=L)
    soft_shadow(c)
    text(s, 0.9, 1.9, 5.4, 0.3, "1 · RANGES  (conformal prediction)", size=11, color=AMBER, font=FS, spacing=1.5, parent=L)
    text(s, 0.9, 2.25, 5.4, 0.9,
         "Range = forecast ± the size of the model's own recent errors (last 24 months, per food group). No bell-curve assumption.",
         size=12, color=BODY, parent=L, line_spacing=1.05)
    for i, (prom, got) in enumerate([(80, 82.6), (90, 91.0)]):
        y = 3.3 + i * 0.95
        text(s, 0.9, y, 2.6, 0.3, [[("Promised ", {"color": MUTED}), (f"{prom}%", {"font": FS, "color": INK})]],
             size=13, parent=L)
        text(s, 3.9, y - 0.08, 2.4, 0.45, [[("got ", {"color": MUTED, "size": 13}),
                                            (f"{got}%", {"font": FB, "color": TEAL, "size": 22})]],
             parent=L, align="r")
        box(s, 0.9, y + 0.42, 5.35, 0.2, fill="#ECE7DD", radius=0.5, parent=L)
        box(s, 0.9, y + 0.42, 5.35 * got / 100, 0.2, fill=TEAL, radius=0.5, parent=L)
        box(s, 0.9 + 5.35 * prom / 100 - 0.015, y + 0.34, 0.035, 0.36, fill=INK, parent=L)
    text(s, 0.9, 5.3, 5.4, 0.3, "Typical width of an 80% range", size=11.5, color=INK, font=FS, parent=L)
    for i, (lab, w_, col) in enumerate([("Eggs & chicken  ±15%", 15, "#2D7DD2"), ("Grains & pulses  ±7%", 7, "#E8853A"),
                                        ("Sticky staples  ±3.7%", 3.7, TEAL)]):
        y = 5.65 + i * 0.38
        box(s, 0.9, y + 0.05, 2.6 * w_ / 15, 0.2, fill=col, radius=0.5, parent=L)
        text(s, 3.65, y, 2.7, 0.3, lab, size=11, color=BODY, parent=L)
    # right card: warning
    R = s.shapes.add_group_shape()
    c2 = box(s, 6.8, 1.72, 5.95, 5.18, fill=CARD, line=LINE, radius=0.04, parent=R)
    soft_shadow(c2)
    text(s, 7.1, 1.9, 5.4, 0.3, "2 · EARLY WARNING  (>10% jump next month?)", size=11, color=AMBER, font=FS, spacing=1.5, parent=R)
    text(s, 7.1, 2.25, 5.4, 0.9,
         [[("Jumps happen in only 9% of months, so “never warn” is 91% accurate and useless. "
            "We judge by ", {}), ("ROC-AUC, precision and recall", {"font": FS, "color": INK}), (".", {})]],
         size=12, color=BODY, parent=R, line_spacing=1.05)
    text(s, 7.1, 3.15, 5.4, 0.3, "Jumps caught one month ahead (recall)", size=11.5, color=INK, font=FS, parent=R)
    ch = bar_chart(s, 6.95, 3.35, 5.65, 2.25, ["“It just jumped” rule", "Past jump rate", "Random Forest"],
                   [20.9, 34.5, 40.8], ["#D8CDB8", "#D8CDB8", TEAL], fmt='0"%"', gap=40, cat_size=11.5,
                   label_size=13, vmax=50, horizontal=False)
    k1 = box(s, 7.1, 5.75, 2.55, 0.95, fill=NAVY, radius=0.1)
    shape_text(k1, [[("ROC-AUC 0.78", {"font": FB, "size": 17, "color": WHEAT})],
                    [("0.5 = coin toss", {"size": 10.5, "color": "#C9D1DE"})]], align="c", margin=(0.05, 0.03))
    k2 = box(s, 9.8, 5.75, 2.75, 0.95, fill="#FBE9E7", radius=0.1)
    shape_text(k2, [[("Calm 0.84  ·  Crisis 0.65", {"font": FS, "size": 13, "color": RED})],
                    [("floods & policy aren't in past prices", {"size": 10.5, "color": BODY})]], align="c", margin=(0.05, 0.03))
    a = Anim(s)
    a.auto(L, effect="rise")
    a.click(c2, R, (ch, "wipeup"), step=250)
    a.click(k1, k2, step=250, effect="zoom")
    a.build()
    transition(s)
    notes(s, 10)


# ================================================================== SLIDE 12 - SEPT 2026
def s_future():
    s = new_slide()
    header(s, 12, "10 · The real future", "Our forecast for September 2026: pressure on atta, nationwide.",
           "Impact", "Muhammad Haris")
    foods = ["Eggs", "Chicken", "Wheat", "Atta (flour)", "Sugar", "Lentils (masur)", "Lentils (moong)", "Beans (mash)",
             "Rice (coarse)", "Rice (basmati)", "Cooking oil", "Ghee", "Milk"]
    cities = ["Karachi", "Lahore", "Multan", "Peshawar", "Quetta"]
    red = {("Eggs", c) for c in cities} | {("Chicken", "Karachi"), ("Chicken", "Quetta")}
    amber = {("Chicken", "Multan"), ("Chicken", "Lahore"), ("Chicken", "Peshawar")} | \
            {("Wheat", c) for c in cities} | {("Atta (flour)", c) for c in ["Karachi", "Lahore", "Multan"]}
    missing = {("Atta (flour)", "Peshawar"), ("Atta (flour)", "Quetta"), ("Rice (coarse)", "Lahore")}
    gx, gy, cw, rh = 2.35, 2.05, 0.98, 0.355
    card = box(s, 0.6, 1.62, 7.05, 5.3, fill=CARD, line=LINE, radius=0.03)
    soft_shadow(card)
    labels = s.shapes.add_group_shape()
    for j, c in enumerate(cities):
        text(s, gx + j * cw - 0.15, 1.72, cw + 0.3, 0.3, c, size=11, color=INK, font=FS, align="c", parent=labels)
    for i, f in enumerate(foods):
        text(s, 0.8, gy + i * rh + 0.02, 1.6, 0.3, f, size=11, color=BODY, parent=labels)
    rows = []
    for i, f in enumerate(foods):
        g = s.shapes.add_group_shape()
        for j, c in enumerate(cities):
            cx = gx + j * cw + cw / 2 - 0.12
            cy = gy + i * rh + 0.05
            if (f, c) in missing:
                box(s, cx, cy, 0.24, 0.24, line="#C9CDD4", shape=MSO_SHAPE.OVAL, parent=g, line_w=1.2)
            else:
                col = T_RED if (f, c) in red else T_AMBER if (f, c) in amber else T_GREEN
                box(s, cx, cy, 0.24, 0.24, fill=col, shape=MSO_SHAPE.OVAL, parent=g)
        rows.append(g)
    hi = box(s, 0.7, gy + 2 * rh - 0.04, 6.85, 2 * rh + 0.06, line=AMBER, radius=0.2, line_w=2.75)
    poll = box(s, 8.0, 1.62, 4.75, 1.05, fill=NAVY, radius=0.08)
    shape_text(poll, [[("GUESS  ", {"font": FS, "color": WHEAT, "size": 11, "spacing": 2})],
                      [("Which food is amber in ", {"color": "#FFFFFF"}), ("every single city?", {"color": WHEAT, "font": FS})]],
               size=15, margin=(0.3, 0.08), line_spacing=1.05)
    leg = s.shapes.add_group_shape()
    for i, (col, n, lab, sub) in enumerate([(T_RED, "7", "high jump risk", "eggs everywhere, chicken in Karachi & Quetta"),
                                            (T_AMBER, "11", "elevated", "all 8 wheat & atta series + 3 chicken"),
                                            (T_GREEN, "44", "low risk", "pulses, rice, sugar, oil, ghee, milk")]):
        y = 2.9 + i * 0.72
        box(s, 8.05, y + 0.08, 0.32, 0.32, fill=col, shape=MSO_SHAPE.OVAL, parent=leg)
        text(s, 8.5, y - 0.02, 4.3, 0.7, [[(n + "  ", {"font": FB, "size": 18, "color": INK}),
                                           (lab, {"font": FS, "size": 13, "color": INK})],
                                          [(sub, {"size": 10.5, "color": MUTED})]], parent=leg, line_spacing=0.95)
    ex = box(s, 8.0, 5.12, 4.75, 1.78, fill=CARD, line=AMBER, radius=0.06, line_w=1.5)
    soft_shadow(ex)
    shape_text(ex, [[("LAHORE ATTA, SEPTEMBER 2026", {"font": FS, "size": 10.5, "color": AMBER, "spacing": 1.5})],
                    [("Rs 113 ", {"font": FS, "size": 22, "color": MUTED}), ("→ Rs 116", {"font": FB, "size": 26, "color": INK})],
                    [("80% range Rs 110 – 122  ·  made before the real prices were published", {"size": 11, "color": BODY})]],
               anchor="m", margin=(0.25, 0.1), line_spacing=1.05)
    a = Anim(s)
    a.auto(poll, labels, step=200)
    a.click(*rows, step=70, effect="zoom", dur=350)
    a.click(hi, leg, step=300, effect="fade")
    a.click(ex, effect="rise")
    a.build()
    transition(s)
    notes(s, 11)


# ================================================================== SLIDE 13 - IMPACT
def s_impact():
    s = new_slide()
    header(s, 13, "11 · Impact", "From hindsight to early warning.",
           "Impact", "Muhammad Haris", head_size=30)
    users = [("🏛️", "Price-control committees", "A monthly list of foods & cities at risk: act before the jump, not after."),
             ("🤝", "WFP, NGOs & cash-transfer programmes", "Budget with ranges: plan for Rs 122, not just Rs 116."),
             ("📰", "Journalists & researchers", "Evidence that everyday staples, not chicken, were hit hardest in the crisis.")]
    us = []
    for i, (emo, t1, t2) in enumerate(users):
        x = 0.6 + i * 4.1
        g = s.shapes.add_group_shape()
        c = box(s, x, 1.78, 3.9, 2.55, fill=CARD, line=LINE, radius=0.05, parent=g)
        soft_shadow(c)
        text(s, x + 0.25, 1.95, 0.9, 0.7, emo, size=30, font=EMOJI, parent=g)
        text(s, x + 0.25, 2.7, 3.45, 0.5, t1, size=15, color=INK, font=FS, parent=g, line_spacing=0.95)
        text(s, x + 0.25, 3.3, 3.45, 0.95, t2, size=12, color=BODY, parent=g, line_spacing=1.05)
        us.append(g)
    lim = box(s, 0.6, 4.6, 6.0, 2.3, fill="#FBE9E7", radius=0.05)
    shape_text(lim, [[("HONEST LIMITS", {"font": FS, "size": 11, "color": RED, "spacing": 2})],
                     ("•  Only 5 big cities, not rural Pakistan", {"para": 1, "space_before": 6}),
                     ("•  Past prices can't see floods or policy decisions coming", {"para": 1, "space_before": 3}),
                     ("•  It predicts; it doesn't prove why prices rise", {"para": 1, "space_before": 3})],
               size=15, color=INK, anchor="m", margin=(0.3, 0.2))
    nxt = box(s, 6.75, 4.6, 6.0, 2.3, fill=NAVY, radius=0.05)
    shape_text(nxt, [[("NEXT STEPS", {"font": FS, "size": 11, "color": WHEAT, "spacing": 2})],
                     ("•  Add the exchange rate & world food prices", {"para": 1, "space_before": 6}),
                     ("•  Weather and policy events as inputs", {"para": 1, "space_before": 3}),
                     ("•  Run it live every month as a public dashboard", {"para": 1, "space_before": 3})],
               size=15, color="#FFFFFF", anchor="m", margin=(0.3, 0.2))
    a = Anim(s)
    a.auto(*us, step=250)
    a.click(lim, nxt, step=300)
    a.build()
    transition(s)
    notes(s, 12)


# ================================================================== SLIDE 14 - MEME + THANKS
def s_meme():
    s = new_slide()
    bg(s, NAVY)
    img, real = photo("closing", os.path.join(ART, "wheat_field_2.png"))
    picture(s, img, 0, 0, SW, SH, alpha=30)
    grad_rect(s, 0, 0, SW, SH, NAVY, 55, 92, angle=90)
    k = text(s, 0.8, 0.45, 11.7, 0.35, "ONE LAST CONFESSION", size=12, color=WHEAT, font=FS, spacing=2.5)
    t = text(s, 0.8, 0.78, 11.7, 0.6, "After one full semester of machine learning…", size=28, color="#FFFFFF", font=FS)
    # left panel
    Lg = s.shapes.add_group_shape()
    c = box(s, 0.8, 1.6, 5.75, 2.65, fill=NAVY2, line="#2C3B57", radius=0.05, parent=Lg)
    text(s, 1.05, 1.75, 1.0, 0.8, "🤓", size=36, font=EMOJI, parent=Lg)
    text(s, 2.0, 1.88, 4.4, 0.5, "Us", size=22, color="#FFFFFF", font=FS, parent=Lg)
    text(s, 1.05, 2.6, 5.3, 1.35,
         "62 price series · 36 features · Random Forest & XGBoost · 56 monthly retrainings · conformal prediction · SHAP",
         size=15, color="#C9D1DE", parent=Lg, line_spacing=1.15)
    text(s, 1.05, 3.5, 5.3, 0.6, [[("Conclusion: ", {"color": "#9AA6BC"}),
                                    ("“atta prices will probably rise.”", {"color": WHEAT, "font": FS})]],
         size=14, parent=Lg)
    Rg = s.shapes.add_group_shape()
    c2 = box(s, 6.8, 1.6, 5.75, 2.65, fill=NAVY2, line="#2C3B57", radius=0.05, parent=Rg)
    text(s, 7.05, 1.75, 1.0, 0.8, "🧕", size=36, font=EMOJI, parent=Rg)
    text(s, 8.0, 1.88, 4.4, 0.5, "Every Pakistani ammi", size=22, color="#FFFFFF", font=FS, parent=Rg)
    text(s, 7.05, 2.6, 5.3, 1.0, [[("“Atta mehnga hoga.”", {"size": 26, "font": FS, "color": "#FFFFFF"})],
                                  [("(Atta will get expensive.)", {"size": 12, "color": "#9AA6BC"})]], parent=Rg)
    text(s, 7.05, 3.5, 5.3, 0.6, [[("Lines of code: ", {"color": "#9AA6BC"}), ("0", {"color": WHEAT, "font": FS})]],
         size=14, parent=Rg)
    fact = box(s, 0.8, 4.5, 11.75, 0.9, fill=WHEAT, radius=0.12)
    shape_text(fact, [[("Fun fact: “always predict a rise” really was one of our baselines.", {})],
                      [("Ammi: ", {}), ("57.9%", {"font": FB}), ("   ·   Our model: ", {}), ("66.6%", {"font": FB}),
                       ("   →   we beat Ammi by 8.7 points. Please don't tell her.", {"font": FS})]],
               size=14, color=NAVY, align="c", margin=(0.2, 0.05), line_spacing=1.05)
    thanks = text(s, 0.8, 5.72, 11.75, 0.8, [[("Thank you!  ", {"color": "#FFFFFF"}), ("Questions?", {"color": WHEAT})]],
                  size=40, font=FB, align="c")
    names = text(s, 0.8, 6.55, 11.75, 0.35, "Muhammad Haris   ·   Abdullah Salfi   ·   Summiya", size=13,
                 color="#9AA6BC", align="c")
    a = Anim(s)
    a.auto(k, t, step=250)
    a.click(Lg, effect="rise")
    a.click(Rg, effect="zoom")
    a.click(fact, effect="rise")
    a.click(thanks, names, step=250, effect="zoom")
    a.build()
    transition(s, "fade", "slow")
    notes(s, 13)


if __name__ == "__main__":
    for fn in [s_hook, s_title, s_problem, s_data, s_eda, s_clusters, s_design, s_twist, s_fix, s_shap,
               s_trust, s_future, s_impact, s_meme]:
        fn()
    prs.save(OUT)
    print("saved", OUT)
