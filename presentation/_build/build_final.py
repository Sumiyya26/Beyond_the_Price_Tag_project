"""Final deck: simple, informal, bilingual (English + Roman Urdu).
Reuses helpers + hook/title/problem/meme slides from build.py.
Run from the project root:  python presentation/_build/build_final.py
"""
import os
import build
from build import *  # noqa: F401,F403
from pptx.util import Inches, Pt

OUTF = os.path.join(ROOT, "Beyond_the_Price_Tag_simple.pptx")
build.SECTIONS = ["Problem", "Data", "Patterns", "Forecast", "Trust", "Future"]
BLUE, PLUM = "#2D7DD2", "#7B5EA7"


def urdu(slide, x, y, w, h, line, size=12):
    """Small 'In simple words' strip."""
    b = box(slide, x, y, w, h, fill="#EFE9DD", radius=0.12)
    shape_text(b, [[("IN SIMPLE WORDS   ", {"font": FS, "color": AMBER, "size": 9.5, "spacing": 1.5}),
                    (line, {"italic": True})]], size=size, color=INK, anchor="m", margin=(0.18, 0.04), line_spacing=1.0)
    return b


def card(slide, x, y, w, h, title, body, col=TEAL, tsize=15, bsize=12.5, parent=None):
    g = parent or slide.shapes.add_group_shape()
    c = box(slide, x, y, w, h, fill=CARD, line=LINE, radius=0.06, parent=g)
    soft_shadow(c)
    box(slide, x, y, w, 0.08, fill=col, parent=g)
    text(slide, x + 0.22, y + 0.2, w - 0.4, 0.5, title, size=tsize, color=INK, font=FS, parent=g, line_spacing=0.95)
    text(slide, x + 0.22, y + 0.75, w - 0.4, h - 0.85, body, size=bsize, color=BODY, parent=g, line_spacing=1.05)
    return g


# ================================================================== 4 · PIPELINE
def s_pipeline():
    s = new_slide()
    header(s, 4, "02 · Our approach", "7 simple steps: from raw data to an early warning.", "Problem", "Abdullah Salfi")
    stages = [
        ("Clean the data", "official prices, checked & filtered", "#6B7280"),
        ("Explore", "find patterns, turn them into clues", AMBER),
        ("Group the foods", "PCA + K-means", BLUE),
        ("Forecast", "Random Forest & XGBoost predict next month", TEAL),
        ("Give a range", "e.g. Rs 110 – 122, not just one number", PLUM),
        ("Warn early", "will the price jump > 10%?", INK),
        ("Explain", "SHAP: why did the model say that?", RED),
    ]
    line = box(s, 0.95, 2.03, 11.45, 0.05, fill="#D9CFBC")
    groups = []
    for i, (name, plain, col) in enumerate(stages):
        x = 0.6 + i * 1.75
        g = s.shapes.add_group_shape()
        number_badge(s, x + 0.56, 1.8, 0.5, i + 1, fill=col, parent=g)
        c = box(s, x, 2.5, 1.62, 2.15, fill=CARD, line=LINE, radius=0.06, parent=g)
        soft_shadow(c)
        box(s, x, 2.5, 1.62, 0.07, fill=col, parent=g)
        text(s, x + 0.12, 2.68, 1.42, 0.75, name, size=15, color=INK, font=FS, parent=g, line_spacing=0.95)
        text(s, x + 0.12, 3.45, 1.42, 1.15, plain, size=12, color=BODY, parent=g, line_spacing=1.02)
        groups.append(g)
    qs = box(s, 0.6, 4.95, 12.15, 0.95, fill=NAVY, radius=0.1)
    shape_text(qs, [[("OUR 4 QUESTIONS   ", {"font": FS, "color": WHEAT, "size": 10.5, "spacing": 2}),
                     ("Which foods are most unstable?   ·   Do foods form groups?   ·   Can ML beat a simple guess?   ·   Can we trust it?",
                      {"color": "#FFFFFF", "font": FS})]], size=13.5, align="c", margin=(0.2, 0.05))
    ur = urdu(s, 0.6, 6.05, 12.15, 0.8,
              "We cleaned the data, found patterns, and trained models to predict next month's price, with a range and a warning.")
    a = Anim(s)
    a.auto((line, "wipe"), *groups, step=200)
    a.click(qs, ur, step=250)
    a.build()
    transition(s)
    notes(s, 3)


# ================================================================== 5 · DATA
def s_data():
    s = new_slide()
    header(s, 5, "03 · The data", "Official data, cleaned carefully before training.", "Data", "Abdullah Salfi")
    chain = [("Pakistan Bureau\nof Statistics", "collects the prices"),
             ("UN World Food\nProgramme", "publishes them openly"),
             ("Our project", "clean → train → forecast")]
    chain_shapes = []
    for i, (t1, t2) in enumerate(chain):
        x = 0.6 + i * 2.48
        g = s.shapes.add_group_shape()
        c = box(s, x, 1.62, 2.2, 0.95, fill=NAVY if i == 2 else CARD, line=None if i == 2 else LINE, radius=0.08, parent=g)
        if i != 2:
            soft_shadow(c)
        shape_text(c, [[(t1, {"font": FS, "size": 12.5, "color": WHEAT if i == 2 else INK})],
                       [(t2, {"size": 10.5, "color": "#C9D1DE" if i == 2 else MUTED})]],
                   align="c", margin=(0.08, 0.03), line_spacing=0.95)
        if i < 2:
            text(s, x + 2.2, 1.8, 0.28, 0.5, "›", size=28, color=AMBER, font=FS, align="c", parent=g)
        chain_shapes.append(g)
    tiles = [("22 yrs", "of monthly prices"), ("62", "price series (13 foods × 5 cities)"),
             ("96.9%", "data present"), ("0", "fake values added")]
    tile_shapes = []
    for i, (big, lab) in enumerate(tiles):
        x = 0.6 + i * 1.81
        g = s.shapes.add_group_shape()
        c = box(s, x, 2.75, 1.73, 0.98, fill=CARD, line=LINE, radius=0.08, parent=g)
        soft_shadow(c)
        text(s, x + 0.14, 2.78, 1.5, 0.5, big, size=21, color=RED if big == "0" else TEAL, font=FB, parent=g)
        text(s, x + 0.14, 3.27, 1.5, 0.45, lab, size=10, color=MUTED, parent=g, line_spacing=0.95)
        tile_shapes.append(g)
    rules = box(s, 0.6, 3.92, 7.16, 2.05, fill=CARD, line=LINE, radius=0.05)
    soft_shadow(rules)
    shape_text(rules, [
        [("OUR 3 RULES", {"font": FS, "color": AMBER, "size": 10.5, "spacing": 2})],
        ([("✔  ", {"color": TEAL, "font": FB}), ("Only official data: ", {"font": FS, "color": INK}), ("no random internet datasets", {})], {"para": 1, "space_before": 6}),
        ([("✔  ", {"color": TEAL, "font": FB}), ("Rules fixed before modelling: ", {"font": FS, "color": INK}), ("no cherry-picking", {})], {"para": 1, "space_before": 4}),
        ([("✔  ", {"color": TEAL, "font": FB}), ("No fake values: ", {"font": FS, "color": INK}), ("missing prices were never filled in", {})], {"para": 1, "space_before": 4}),
    ], size=14, color=BODY, anchor="t", margin=(0.25, 0.15), line_spacing=1.05)
    ur = urdu(s, 0.6, 6.1, 7.16, 0.8, "The data is official, and we never made up a single price.")
    chart, w, h = chart_card(s, os.path.join(CHARTS, "fig01_coverage_heatmap.png"), 0, 1.62, h=4.6)
    chart.left = Inches(12.75 - w)
    note = text(s, 12.75 - w, 6.3, w, 0.6,
                [[("■ ", {"color": TEAL}), ("green = real price, kept", {})],
                 [("■ ", {"color": "#E8853A"}), ("orange = too many gaps, removed", {})]], size=11, color=BODY)
    a = Anim(s)
    a.auto(*chain_shapes, step=200)
    a.auto(*tile_shapes, step=130, start=650)
    a.auto(rules, ur, start=1200, step=200)
    a.click(chart, note, effect="fade", step=250, dur=700)
    a.build()
    transition(s)
    notes(s, 4)


# ================================================================== 6 · EDA
def s_eda():
    s = new_slide()
    header(s, 6, "04 · Exploring the data", "What you buy matters 7× more than where you live.", "Patterns", "Abdullah Salfi")
    chart, w, h = chart_card(s, os.path.join(CHARTS, "fig06_volatility_heatmap.png"), 0.6, 1.62, h=4.55)
    ur = urdu(s, 0.6, 6.27, w, 0.68, "Darker = the price swings more. Chicken swings a lot; milk hardly moves.", size=11.5)
    X = 6.45
    poll = box(s, X, 1.62, 6.3, 0.85, fill=NAVY, radius=0.1)
    shape_text(poll, [[("QUICK POLL   ", {"font": FS, "color": WHEAT, "size": 10.5, "spacing": 2}),
                       ("Most unstable price: ", {"color": "#FFFFFF"}), ("atta, milk or chicken?", {"color": WHEAT, "font": FS})]],
               size=15, margin=(0.25, 0.05))
    cmp = s.shapes.add_group_shape()
    c = box(s, X, 2.6, 6.3, 1.9, fill=CARD, line=LINE, radius=0.05, parent=cmp)
    soft_shadow(c)
    text(s, X + 0.22, 2.68, 6.0, 0.32, [[("How much prices swing", {"font": FS, "color": INK}),
                                          ("  (volatility)", {"color": MUTED})]], size=12, parent=cmp)
    bx, bw = X + 1.6, 3.0
    text(s, X + 0.22, 3.12, 1.4, 0.3, "Across foods", size=12.5, color=INK, font=FS, parent=cmp)
    box(s, bx, 3.16, bw * 2.1 / 14.9, 0.2, fill="#D8CDB8", parent=cmp)
    box(s, bx, 3.42, bw, 0.2, fill=WHEAT, parent=cmp)
    text(s, bx + bw * 2.1 / 14.9 + 0.08, 3.1, 1.6, 0.3, "milk 2.1", size=10.5, color=MUTED, parent=cmp)
    text(s, bx, 3.62, 1.6, 0.3, "chicken 14.9", size=10.5, color=MUTED, parent=cmp)
    text(s, X + 5.05, 3.1, 1.1, 0.6, "7×", size=28, color=AMBER, font=FB, parent=cmp, align="r")
    text(s, X + 0.22, 3.95, 1.4, 0.3, "Across cities", size=12.5, color=INK, font=FS, parent=cmp)
    box(s, bx, 3.98, bw * 5.5 / 14.9, 0.2, fill="#9FC9C5", parent=cmp)
    box(s, bx, 4.22, bw * 6.0 / 14.9, 0.2, fill=TEAL, parent=cmp)
    text(s, bx + bw * 6.0 / 14.9 + 0.08, 4.08, 1.8, 0.3, "5.5 – 6.0", size=10.5, color=MUTED, parent=cmp)
    text(s, X + 5.05, 3.92, 1.1, 0.6, "1.1×", size=22, color=TEAL, font=FB, parent=cmp, align="r")
    cards = []
    minis = [("Big jumps", "Jumps over 10% → the label for our warning model", RED),
             ("Seasons", "Wheat gets cheaper at harvest → month became a clue", TEAL),
             ("Fuel", "Diesel moves with food → added as a clue", BLUE)]
    for i, (t1, t2, col) in enumerate(minis):
        x = X + i * 2.15
        c = box(s, x, 4.65, 2.0, 2.3, fill=CARD, line=LINE, radius=0.06)
        soft_shadow(c)
        shape_text(c, [[(t1, {"font": FS, "size": 15, "color": col})], [(t2, {"size": 13})]],
                   color=BODY, anchor="t", margin=(0.17, 0.15), line_spacing=1.05)
        cards.append(c)
    a = Anim(s)
    a.auto(poll, effect="zoom")
    a.click(chart, ur, effect="fade", step=200, dur=700)
    a.click(cmp)
    a.click(*cards, step=220)
    a.build()
    transition(s)
    notes(s, 5)


# ================================================================== 7 · GROUPS
def s_groups():
    s = new_slide()
    header(s, 7, "05 · Grouping the foods  (PCA + K-means)",
           "Foods have 3 price personalities; staples were hit hardest.", "Patterns", "Summiya")
    chart, w, h = chart_card(s, os.path.join(CHARTS, "fig11_pca_biplot_clusters.png"), 0.6, 1.62, w=5.75)
    ur = urdu(s, 0.6, 1.62 + h + 0.12, 5.75, 6.95 - (1.62 + h + 0.12),
              "Each dot = one food in one city. Further right = less stable (eggs, chicken).", size=11.5)
    steps = [("9 traits", "per food"), ("PCA", "9 → 3"), ("K-means", "3 groups"), ("Checked 200×", "same groups ✔")]
    flow = []
    widths = [1.45, 1.35, 1.75, 1.55]
    xs = [6.6, 6.6 + 1.48, 6.6 + 1.48 + 1.38, 6.6 + 1.48 + 1.38 + 1.78]
    for i, (t1, t2) in enumerate(steps):
        x = xs[i]
        sh = box(s, x, 1.62, widths[i], 1.0, fill=NAVY if i == 3 else "#EFE7D8",
                 shape=MSO_SHAPE.CHEVRON if 0 < i < 3 else (MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.ROUNDED_RECTANGLE))
        if i == 3:
            sh.adjustments[0] = 0.12
        shape_text(sh, [[(t1, {"font": FS, "size": 12, "color": WHEAT if i == 3 else INK})],
                        [(t2, {"size": 10.5, "color": "#C9D1DE" if i == 3 else BODY})]],
                   align="c", margin=(0.0, 0.02), line_spacing=0.95)
        flow.append(sh)
    personas = [
        ("🍗", "Fast-changing foods", "Eggs, chicken", "24%", "months with a big jump", BLUE),
        ("🌾", "Crisis-hit staples", "Atta, wheat, sugar, daal", "3.5%", "rise every month in crisis", "#E8853A"),
        ("🛢️", "Sticky foods", "Cooking oil, ghee, milk, rice", "46%", "of months: no change at all", TEAL),
    ]
    cards = []
    for i, (emo, name, members, stat, statlab, col) in enumerate(personas):
        y = 2.85 + i * 1.38
        g = s.shapes.add_group_shape()
        c = box(s, 6.6, y, 6.15, 1.25, fill=CARD, line=LINE, radius=0.08, parent=g)
        soft_shadow(c)
        box(s, 6.6, y, 0.09, 1.25, fill=col, parent=g)
        text(s, 6.78, y + 0.27, 0.6, 0.6, emo, size=24, font=EMOJI, parent=g, align="c")
        text(s, 7.45, y + 0.18, 3.3, 0.9, [[(name, {"font": FS, "size": 15, "color": INK})],
                                           [(members, {"size": 12, "color": col, "font": FS})]], parent=g, line_spacing=1.02)
        text(s, 10.6, y + 0.08, 2.0, 0.6, stat, size=26, color=col, font=FB, align="r", parent=g)
        text(s, 10.0, y + 0.72, 2.6, 0.4, statlab, size=10.5, color=MUTED, align="r", parent=g)
        cards.append(g)
    hi = box(s, 6.56, 2.85 + 1.38 - 0.04, 6.23, 1.33, line=RED, radius=0.1, line_w=2.5)
    tag = pill(s, 9.0, 2.85 + 1.38 - 0.17, 1.5, 0.27, "HIT HARDEST", RED, size=9)
    a = Anim(s)
    a.auto(*flow, step=200, effect="wipe")
    a.click(chart, ur, effect="fade", step=200, dur=700)
    a.click(*cards, step=230)
    a.click(hi, tag, effect="zoom", step=120)
    a.build()
    transition(s)
    notes(s, 6)


# ================================================================== 8 · HOW WE FORECAST
def s_design():
    s = new_slide()
    header(s, 8, "06 · How we forecast", "How we taught the model to forecast.", "Forecast", "Summiya")
    cols = [("1", "Predict the change, not the price",
             "Tree models can't guess numbers bigger than they've seen, and atta doubled! So we predict the % change, then turn it back into rupees."),
            ("2", "36 clues (features)",
             "Last 3 months' change · trend · season · what this food did across Pakistan · diesel & petrol · which food & city"),
            ("3", "4 models: simple → smart",
             "Simple guess (next month = this month)\n→ Elastic Net\n→ Random Forest\n→ XGBoost")]
    col_shapes = []
    for i, (n, t1, body) in enumerate(cols):
        x = 0.6 + i * 4.1
        g = s.shapes.add_group_shape()
        c = box(s, x, 1.62, 3.95, 2.8, fill=CARD, line=LINE, radius=0.05, parent=g)
        soft_shadow(c)
        number_badge(s, x + 0.2, 1.8, 0.45, n, parent=g)
        text(s, x + 0.78, 1.78, 3.05, 0.6, t1, size=15, color=INK, font=FS, parent=g, line_spacing=0.95)
        text(s, x + 0.25, 2.55, 3.5, 1.8, body, size=13.5, color=BODY, parent=g, line_spacing=1.1)
        col_shapes.append(g)
    lbl = text(s, 0.6, 4.62, 12, 0.3, [[("NO CHEATING", {}),
                                        ("    the model never gets to see the future", {"color": MUTED, "spacing": 0, "font": F, "size": 11})]],
               size=11, color=AMBER, font=FS, spacing=2)
    x0, x1 = 0.6, 12.75
    unit = (x1 - x0) / (2026.67 - 2014)
    def X(yr): return x0 + (yr - 2014) * unit
    segs = [(2014, 2020, NAVY, "LEARN  2014–2019"), (2020, 2022, AMBER, "CHECK  2020–21"),
            (2022, 2026.67, TEAL, "FINAL TEST  2022 – Aug 2026  (includes the crisis)")]
    seg_shapes = []
    for a_, b_, col, lab in segs:
        sh = box(s, X(a_), 4.98, X(b_) - X(a_) - 0.03, 0.5, fill=col)
        shape_text(sh, lab, size=12, color="#FFFFFF", font=FS, align="c", margin=(0.03, 0))
        seg_shapes.append(sh)
    ticks = s.shapes.add_group_shape()
    for y in range(2014, 2027):
        text(s, X(y) - 0.3, 5.5, 0.6, 0.22, str(y), size=9, color=MUTED, align="c", parent=ticks)
    wf = s.shapes.add_group_shape()
    for k_ in range(4):
        yy = 5.88 + k_ * 0.2
        end = X(2022 + k_ / 12 * 3.5)
        box(s, x0, yy, end - x0, 0.1, fill="#D5DAE2", parent=wf)
        box(s, end + 0.04, yy - 0.03, 0.16, 0.16, fill=TEAL, shape=MSO_SHAPE.OVAL, parent=wf)
    text(s, 9.5, 5.8, 3.3, 1.15,
         [[("Retrain every month, ", {"font": FS, "color": INK}), ("just like real life.", {})],
          [("3,469 real forecasts", {"font": FS, "color": TEAL, "size": 14})]],
         size=12.5, color=BODY, parent=wf, line_spacing=1.05)
    a = Anim(s)
    a.auto(*col_shapes, step=250)
    a.click(lbl, *seg_shapes, ticks, effect="wipe", step=250, dur=600)
    a.click(wf, effect="wipe", dur=900)
    a.build()
    transition(s)
    notes(s, 7)


# ================================================================== 9 · PLOT TWIST
def s_twist():
    s = new_slide()
    header(s, 9, "07 · Plot twist", "Round 1: ML could not beat a simple guess.", "Forecast", "Summiya")
    poll = box(s, 0.6, 1.62, 5.8, 0.95, fill=NAVY, radius=0.1)
    shape_text(poll, [[("HANDS UP  ", {"font": FS, "color": WHEAT, "size": 10.5, "spacing": 2})],
                      [("Who thinks XGBoost easily beats ", {"color": "#FFFFFF"}),
                       ("“no change”?", {"color": WHEAT, "font": FS})]],
               size=15, margin=(0.28, 0.06), line_spacing=1.02)
    cap = text(s, 0.6, 2.72, 5.8, 0.3, "How much better than the simple guess? (2022–26 test)", size=11, color=MUTED)
    ch = bar_chart(s, 0.5, 2.98, 5.9, 2.55, ["Elastic Net", "XGBoost", "Random Forest"], [-1.6, -1.3, 2.8],
                   [RED, RED, TEAL], fmt='+0.0"%";-0.0"%"', gap=55, cat_size=13, label_size=14, vmin=-4, vmax=5)
    verdict = box(s, 0.6, 5.65, 5.8, 1.27, fill="#FBE9E7", radius=0.06)
    shape_text(verdict, [[("Best model only +2.8%, ", {"font": FS, "color": INK}),
                          ("and a test said: this could just be luck.", {"color": RED, "font": FS})]],
               size=13.5, color=BODY, margin=(0.25, 0.08), line_spacing=1.05)
    why_t = text(s, 6.85, 1.62, 5.9, 0.4, [[("So we asked: ", {"color": INK}), ("why?", {"color": AMBER})]],
                 size=20, font=FS)
    hist = picture(s, os.path.join(ART, "sticky_hist.png"), 6.75, 1.98, 6.1)
    expl = box(s, 6.85, 5.65, 5.9, 1.27, fill=NAVY, radius=0.06)
    shape_text(expl, [[("Trained to hit the ", {"color": "#FFFFFF"}), ("average (+0.7%)", {"color": "#F08A73", "font": FS}),
                       (", judged on the ", {"color": "#FFFFFF"}), ("middle value (0)", {"color": "#7FD1C9", "font": FS}), (".", {"color": "#FFFFFF"})],
                      [("The training goal and the exam did not match.", {"color": WHEAT, "font": FS})]],
               size=13.5, margin=(0.25, 0.06), line_spacing=1.1)
    a = Anim(s)
    a.auto(poll, effect="zoom")
    a.click(cap, (ch, "wipe"), verdict, step=300, dur=700)
    a.click(why_t, hist, step=250, effect="fade")
    a.click(expl, effect="rise")
    a.build()
    transition(s)
    notes(s, 8)


# ================================================================== 10 · FIX
def s_fix():
    s = new_slide()
    header(s, 10, "08 · The fix", "The fix: give the model the right goal.", "Forecast", "Muhammad Haris")
    fx = [card(s, 0.6, 1.62, 4.6, 1.55, "Fix 1 · Train on the right goal",
               "Use absolute-error (L1) loss: the same thing we score it on."),
          card(s, 0.6, 3.32, 4.6, 1.55, "Fix 2 · Play it safe",
               "Final = 0.7 × model. Pulls wild guesses toward “no change”.")]
    fair = box(s, 0.6, 5.05, 4.6, 1.87, fill="#F3EEE4", radius=0.06)
    shape_text(fair, [[("NO CHEATING", {"font": FS, "color": AMBER, "size": 10.5, "spacing": 2})],
                      ([("The final model was picked on validation data, never by looking at the test.", {})],
                       {"para": 1, "space_before": 4})],
               size=13, color=INK, anchor="m", margin=(0.25, 0.12), line_spacing=1.05)
    cap = text(s, 5.5, 1.6, 7.2, 0.3, "How much better than the simple guess?", size=12, color=INK, font=FS)
    ch = bar_chart(s, 5.4, 1.85, 7.35, 2.45, ["Round 1 (best plain model)", "Final (with the fix)"], [2.8, 4.2],
                   ["#C9CFD8", TEAL], fmt='+0.0"%"', labels=["+2.8%  luck?", "+4.2%  real ✔"],
                   gap=45, cat_size=12.5, label_size=13, vmax=6.2)
    kpis = [("66.6%", "up or down: right", "2 out of 3 times", TEAL),
            ("Rs 11", "typical error", "about 4% of the price", INK),
            ("4.4%", "still wins", "after removing suspicious data", TEAL)]
    kp = []
    for i, (big, l1, l2, col) in enumerate(kpis):
        x = 5.5 + i * 2.43
        g = s.shapes.add_group_shape()
        c = box(s, x, 4.5, 2.3, 2.42, fill=CARD, line=LINE, radius=0.06, parent=g)
        soft_shadow(c)
        box(s, x, 4.5, 2.3, 0.08, fill=col, parent=g)
        text(s, x + 0.2, 4.72, 2.0, 0.7, big, size=30, color=col, font=FB, parent=g)
        text(s, x + 0.2, 5.5, 1.95, 1.3, [[(l1, {"font": FS, "size": 14, "color": INK})],
                                         [(l2, {"size": 11.5, "color": MUTED})]], parent=g, line_spacing=1.05)
        kp.append(g)
    a = Anim(s)
    a.auto(*fx, fair, step=300)
    a.click(cap, (ch, "wipe"), step=200, dur=800)
    a.click(*kp, step=200, effect="zoom")
    a.build()
    transition(s)
    notes(s, 9)


# ================================================================== 11 · SHAP
def s_shap():
    s = new_slide()
    header(s, 11, "09 · Inside the model  (SHAP)", "What did the model learn?", "Forecast", "Muhammad Haris")
    cats = ["Same food: nationwide change", "Usual change in this month", "Food type",
            "All foods: nationwide change", "Same food: 3-month trend", "Change this month",
            "Change last month", "Gap from 12-month average", "Petrol change", "Diesel change", "City"]
    vals = [1.189, 0.518, 0.321, 0.318, 0.247, 0.232, 0.219, 0.208, 0.166, 0.151, 0.004]
    cols = [TEAL] + ["#9FC9C5"] * 9 + [RED]
    cap = text(s, 0.6, 1.58, 7.5, 0.3, "Longer bar = the model relies on this clue more", size=12, color=INK, font=FS)
    ch = bar_chart(s, 0.45, 1.85, 7.55, 4.4, cats, vals, cols, fmt="0.00", labels=[None] * 10 + ["≈ 0"], gap=35,
                   cat_size=11.5, label_size=10.5, vmax=1.45)
    ur = urdu(s, 0.6, 6.32, 7.4, 0.62, "If atta gets costlier across Pakistan, your city usually follows next month.", size=11.5)
    meth = box(s, 8.3, 1.62, 4.45, 1.75, fill=NAVY, radius=0.06)
    shape_text(meth, [[("SHAP = FAIR CREDIT FOR EACH CLUE", {"font": FS, "color": WHEAT, "size": 10, "spacing": 1.2})],
                      [("Like splitting a cricket team's 300 runs fairly among the players: who contributed how much?",
                        {"size": 13, "color": "#FFFFFF"})]],
               anchor="m", margin=(0.22, 0.1), line_spacing=1.08)
    ins = [("National trend first", "The city follows the country, a month later."),
           ("Seasons", "Harvest months → prices fall."),
           ("Snap back", "Too high vs last year → comes down."),
           ("City ≈ 0", "Where you live hardly matters.")]
    rows = []
    for i, (t1, t2) in enumerate(ins):
        y = 3.5 + i * 0.85
        g = s.shapes.add_group_shape()
        c = box(s, 8.3, y, 4.45, 0.77, fill=CARD, line=LINE, radius=0.1, parent=g)
        soft_shadow(c)
        number_badge(s, 8.45, y + 0.19, 0.38, i + 1, fill=RED if i == 3 else TEAL, parent=g)
        text(s, 8.98, y + 0.06, 3.7, 0.68, [[(t1, {"font": FS, "size": 13, "color": INK})],
                                            [(t2, {"size": 11.5, "color": BODY})]], parent=g, line_spacing=0.98)
        rows.append(g)
    a = Anim(s)
    a.auto(cap, (ch, "wipe"), ur, step=200, dur=900)
    a.click(meth, *rows, step=200)
    a.build()
    transition(s)
    notes(s, 10)


# ================================================================== 12 · TRUST
def s_trust():
    s = new_slide()
    header(s, 12, "10 · Can we trust it?", "Can we trust it? A range, plus an early warning.", "Trust", "Muhammad Haris")
    L = s.shapes.add_group_shape()
    c = box(s, 0.6, 1.62, 5.95, 5.3, fill=CARD, line=LINE, radius=0.03, parent=L)
    soft_shadow(c)
    text(s, 0.85, 1.75, 5.5, 0.3, "1 · A RANGE, NOT JUST ONE NUMBER", size=10.5, color=AMBER, font=FS, spacing=1.5, parent=L)
    ex = box(s, 0.85, 2.12, 5.45, 0.85, fill="#EFE9DD", radius=0.15, parent=L)
    shape_text(ex, [[("Lahore atta: ", {"color": BODY}), ("Rs 116", {"font": FB, "color": INK, "size": 18}),
                     (",  most likely ", {"color": BODY}), ("Rs 110 – 122", {"font": FS, "color": TEAL, "size": 16})]],
               size=14, align="c", margin=(0.05, 0))
    text(s, 0.85, 3.05, 5.5, 0.6, "Range = forecast ± how wrong the model was recently (conformal prediction).",
         size=12, color=BODY, parent=L, line_spacing=1.05)
    for i, (prom, got) in enumerate([(80, 82.6), (90, 91.0)]):
        y = 3.75 + i * 0.8
        text(s, 0.85, y, 2.8, 0.3, [[("Promised ", {"color": MUTED}), (f"{prom}%", {"font": FS, "color": INK})]], size=12.5, parent=L)
        text(s, 3.6, y - 0.08, 2.7, 0.45, [[("actual ", {"color": MUTED, "size": 12}),
                                           (f"{got}%", {"font": FB, "color": TEAL, "size": 20})]], parent=L, align="r")
        box(s, 0.85, y + 0.38, 5.45, 0.18, fill="#ECE7DD", radius=0.5, parent=L)
        box(s, 0.85, y + 0.38, 5.45 * got / 100, 0.18, fill=TEAL, radius=0.5, parent=L)
        box(s, 0.85 + 5.45 * prom / 100 - 0.015, y + 0.31, 0.035, 0.32, fill=INK, parent=L)
    text(s, 0.85, 5.4, 5.5, 0.3, "Riskier foods get wider ranges", size=12, color=INK, font=FS, parent=L)
    for i, (lab, w_, col) in enumerate([("Eggs & chicken  ±15%", 15, BLUE), ("Grains & pulses  ±7%", 7, "#E8853A"),
                                        ("Sticky foods  ±3.7%", 3.7, TEAL)]):
        y = 5.75 + i * 0.37
        box(s, 0.85, y + 0.05, 2.6 * w_ / 15, 0.18, fill=col, radius=0.5, parent=L)
        text(s, 3.65, y, 2.8, 0.3, lab, size=11, color=BODY, parent=L)
    R = s.shapes.add_group_shape()
    c2 = box(s, 6.8, 1.62, 5.95, 5.3, fill=CARD, line=LINE, radius=0.03, parent=R)
    soft_shadow(c2)
    text(s, 7.05, 1.75, 5.5, 0.3, "2 · EARLY WARNING", size=10.5, color=AMBER, font=FS, spacing=1.5, parent=R)
    text(s, 7.05, 2.1, 5.5, 1.1,
         [[("Will the price jump more than 10% next month?", {"font": FS, "color": INK})],
          [("Only 9 in 100 months jump, so “never warn” looks 91% right but is useless.", {})]],
         size=12.5, color=BODY, parent=R, line_spacing=1.05)
    ccap = text(s, 7.05, 3.2, 5.5, 0.3, "Jumps caught one month early", size=12, color=INK, font=FS)
    ch = bar_chart(s, 6.95, 3.42, 5.65, 2.0, ["Simple rule", "Past jump rate", "Our model"],
                   [20.9, 34.5, 40.8], ["#D8CDB8", "#D8CDB8", TEAL], fmt='0"%"', gap=40, cat_size=12,
                   label_size=13, vmax=50, horizontal=False)
    ks = []
    for i, (t1, t2, fill, c1) in enumerate([("AUC 0.78", "0.5 = coin toss", NAVY, WHEAT),
                                             ("2× jumps", "caught vs the simple rule", NAVY, WHEAT),
                                             ("Weaker in crises", "floods & policy aren't in the data", "#FBE9E7", RED)]):
        k = box(s, 7.0 + i * 1.88, 5.55, 1.8, 1.25, fill=fill, radius=0.08)
        shape_text(k, [[(t1, {"font": FB if i < 2 else FS, "size": 16 if i < 2 else 12.5, "color": c1})],
                       [(t2, {"size": 10, "color": "#C9D1DE" if i < 2 else BODY})]], align="c", margin=(0.06, 0.04),
                   line_spacing=1.0)
        ks.append(k)
    a = Anim(s)
    a.auto(L, effect="rise")
    a.click(R, ccap, (ch, "wipeup"), step=250)
    a.click(*ks, step=200, effect="zoom")
    a.build()
    transition(s)
    notes(s, 11)


# ================================================================== 13 · FUTURE
def s_future():
    s = new_slide()
    header(s, 13, "11 · The real future", "Our forecast for September 2026: pressure on atta, nationwide.",
           "Future", "Muhammad Haris")
    foods = ["Eggs", "Chicken", "Wheat", "Atta (flour)", "Sugar", "Lentils (masur)", "Lentils (moong)", "Beans (mash)",
             "Rice (coarse)", "Rice (basmati)", "Cooking oil", "Ghee", "Milk"]
    cities = ["Karachi", "Lahore", "Multan", "Peshawar", "Quetta"]
    red = {("Eggs", c) for c in cities} | {("Chicken", "Karachi"), ("Chicken", "Quetta")}
    amber = {("Chicken", "Multan"), ("Chicken", "Lahore"), ("Chicken", "Peshawar")} | \
            {("Wheat", c) for c in cities} | {("Atta (flour)", c) for c in ["Karachi", "Lahore", "Multan"]}
    missing = {("Atta (flour)", "Peshawar"), ("Atta (flour)", "Quetta"), ("Rice (coarse)", "Lahore")}
    gx, gy, cw, rh = 2.35, 2.05, 0.98, 0.355
    cardb = box(s, 0.6, 1.62, 7.05, 5.3, fill=CARD, line=LINE, radius=0.03)
    soft_shadow(cardb)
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
    poll = box(s, 8.0, 1.62, 4.75, 0.9, fill=NAVY, radius=0.1)
    shape_text(poll, [[("GUESS  ", {"font": FS, "color": WHEAT, "size": 10.5, "spacing": 2})],
                      [("Which food is amber in ", {"color": "#FFFFFF"}), ("every city?", {"color": WHEAT, "font": FS})]],
               size=15, margin=(0.25, 0.05), line_spacing=1.02)
    leg = s.shapes.add_group_shape()
    for i, (col, n, lab, sub) in enumerate([(T_RED, "7", "high risk of a jump", "eggs everywhere + chicken in 2 cities"),
                                            (T_AMBER, "11", "watch out", "all wheat & atta + chicken in 3 cities"),
                                            (T_GREEN, "44", "calm", "everything else")]):
        y = 2.65 + i * 0.58
        box(s, 8.05, y + 0.1, 0.28, 0.28, fill=col, shape=MSO_SHAPE.OVAL, parent=leg)
        text(s, 8.45, y, 4.3, 0.58, [[(n + "  ", {"font": FB, "size": 15, "color": INK}),
                                      (lab, {"font": FS, "size": 12.5, "color": INK})],
                                     [(sub, {"size": 10.5, "color": MUTED})]], parent=leg, line_spacing=0.92)
    ex = box(s, 8.0, 4.48, 4.75, 1.22, fill=CARD, line=AMBER, radius=0.06, line_w=1.5)
    soft_shadow(ex)
    shape_text(ex, [[("LAHORE ATTA, SEPTEMBER 2026", {"font": FS, "size": 9.5, "color": AMBER, "spacing": 1.5})],
                    [("Rs 113 ", {"font": FS, "size": 19, "color": MUTED}), ("→ Rs 116", {"font": FB, "size": 22, "color": INK}),
                     ("   (110 – 122)", {"font": FS, "size": 14, "color": TEAL})]],
               anchor="m", margin=(0.2, 0.06), line_spacing=1.0)
    imp = box(s, 8.0, 5.82, 4.75, 1.1, fill="#F3EEE4", radius=0.06)
    shape_text(imp, [[("WHO CAN USE IT: ", {"font": FS, "color": TEAL}), ("price committees & aid groups, before the jump.  ", {}),
                      ("LIMITS: ", {"font": FS, "color": RED}), ("only 5 cities; can't see floods or policy.", {})]],
               size=11, color=BODY, anchor="m", margin=(0.2, 0.06), line_spacing=1.05)
    a = Anim(s)
    a.auto(poll, labels, step=200)
    a.click(*rows, step=70, effect="zoom", dur=350)
    a.click(hi, leg, step=300, effect="fade")
    a.click(ex, imp, effect="rise", step=250)
    a.build()
    transition(s)
    notes(s, 12)


if __name__ == "__main__":
    for fn in [s_hook, s_title, s_problem, s_pipeline, s_data, s_eda, s_groups, s_design, s_twist,
               s_fix, s_shap, s_trust, s_future, s_meme]:
        fn()
    prs.save(OUTF)
    print("saved", OUTF)
