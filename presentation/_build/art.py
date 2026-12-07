"""Generates the original artwork and custom charts used in the deck.
Run from the project root:  python presentation/_build/art.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, PathPatch, Circle
from matplotlib.path import Path
from matplotlib.colors import LinearSegmentedColormap

OUT = os.path.join(os.path.dirname(__file__), "art")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

NAVY = "#0E1726"
WHEAT = "#E9B44C"
TEAL = "#1F8A84"
RED = "#C8453B"
INK = "#14213D"
MUTED = "#6B7280"


# ---------------------------------------------------------------- wheat field
def wheat_field(path, sun_x=0.74, seed=7, w=1920, h=1080):
    r = np.random.default_rng(seed)
    fig = plt.figure(figsize=(w / 120, h / 120), dpi=120)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 16 / 9)
    ax.set_ylim(0, 1)
    ax.axis("off")
    W = 16 / 9

    # sky gradient
    sky = LinearSegmentedColormap.from_list(
        "sky", ["#F4C46A", "#D9893A", "#7A3F3A", "#2A2340", "#0E1726"])
    grad = np.linspace(0, 1, 512).reshape(-1, 1)
    ax.imshow(grad, extent=[0, W, 0.26, 1], origin="lower", cmap=sky,
              aspect="auto", zorder=0)
    # sun glow
    for rad, a in [(0.42, 0.05), (0.30, 0.07), (0.20, 0.10), (0.12, 0.18), (0.07, 0.45)]:
        ax.add_patch(Circle((sun_x * W, 0.34), rad, color="#FFE3A3", alpha=a, lw=0, zorder=1))
    ax.add_patch(Circle((sun_x * W, 0.34), 0.045, color="#FFF1CC", alpha=0.95, lw=0, zorder=1))

    # distant hills (two layers)
    xs = np.linspace(0, W, 400)
    for base, amp, col, z in [(0.33, 0.035, "#4A2E3E", 2), (0.29, 0.03, "#2B2236", 3)]:
        y = base + amp * (np.sin(xs * 3.1 + r.uniform(0, 6)) * 0.6 + np.sin(xs * 7.3 + r.uniform(0, 6)) * 0.4)
        ax.fill_between(xs, 0, y, color=col, zorder=z, lw=0)
    # field body
    field = LinearSegmentedColormap.from_list("field", ["#0B111D", "#1B1A28", "#3A2A2C"])
    g2 = np.linspace(0, 1, 256).reshape(-1, 1)
    ax.imshow(g2, extent=[0, W, 0, 0.29], origin="lower", cmap=field, aspect="auto", zorder=3.5)

    def stalk(x0, height, lean, col, alpha, lw, z, ear=True):
        y0 = -0.02
        x1, y1 = x0 + lean, y0 + height
        cx, cy = x0 + lean * 0.2, y0 + height * 0.55
        t = np.linspace(0, 1, 30)
        bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t ** 2 * x1
        by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * y1
        ax.plot(bx, by, color=col, alpha=alpha, lw=lw, solid_capstyle="round", zorder=z)
        if not ear:
            return
        # ear: grains along the top 22% of the stalk
        dx, dy = bx[-1] - bx[-2], by[-1] - by[-2]
        ang = np.degrees(np.arctan2(dy, dx))
        ear_len = height * 0.2
        n = 7
        for i in range(n):
            f = i / (n - 1)
            px = x1 + np.cos(np.radians(ang)) * ear_len * f
            py = y1 + np.sin(np.radians(ang)) * ear_len * f
            size = (1 - 0.45 * f)
            for side in (-1, 1):
                gx = px + side * 0.006 * size * np.cos(np.radians(ang + 90))
                gy = py + side * 0.006 * size * np.sin(np.radians(ang + 90))
                ax.add_patch(Ellipse((gx, gy), 0.020 * size, 0.0085 * size,
                                     angle=ang + side * 28, color=col, alpha=alpha, lw=0, zorder=z))
            # awns
            if i > 1:
                ax.plot([px, px + 0.03 * np.cos(np.radians(ang + 12))],
                        [py, py + 0.03 * np.sin(np.radians(ang + 12))],
                        color=col, alpha=alpha * 0.7, lw=lw * 0.35, zorder=z)

    # back layer (lighter, smaller), mid, front (dark, tall)
    layers = [
        (420, (0.12, 0.22), "#3E2E36", 0.9, 0.9, 4),
        (260, (0.20, 0.34), "#20192A", 1.0, 1.3, 5),
        (120, (0.30, 0.52), "#0B0F1A", 1.0, 1.9, 6),
    ]
    for n, (hmin, hmax), col, a, lw, z in layers:
        for _ in range(n):
            x0 = r.uniform(-0.05, W + 0.05)
            stalk(x0, r.uniform(hmin, hmax), r.uniform(-0.05, 0.07), col, a, lw, z)

    fig.savefig(path, dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------- atta sack
def sack(path, face=WHEAT, edge="#9A6A1C", alpha=1.0, ghost=False):
    fig = plt.figure(figsize=(2.4, 3.0), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 2.4)
    ax.set_ylim(0, 3.0)
    ax.axis("off")
    # body: soft rounded sack
    verts = [
        (0.55, 2.20), (0.15, 1.90), (0.10, 0.55),  # left side curve
        (0.25, 0.10), (1.20, 0.08), (2.15, 0.10),  # bottom
        (2.30, 0.55), (2.25, 1.90), (1.85, 2.20),  # right side
        (1.20, 2.30), (0.55, 2.20),                 # top edge
    ]
    codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3,
             Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3]
    body = Path(verts, codes)
    if ghost:
        ax.add_patch(PathPatch(body, facecolor="none", edgecolor=face, lw=5, alpha=alpha, ls=(0, (4, 3))))
    else:
        ax.add_patch(PathPatch(body, facecolor=face, edgecolor=edge, lw=4, alpha=alpha))
    # neck + tie
    neck = Path([(0.75, 2.22), (0.95, 2.45), (0.80, 2.80), (1.20, 2.62), (1.60, 2.80),
                 (1.45, 2.45), (1.65, 2.22), (0.75, 2.22)],
                [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CURVE3,
                 Path.CURVE3, Path.LINETO, Path.CLOSEPOLY])
    if ghost:
        ax.add_patch(PathPatch(neck, facecolor="none", edgecolor=face, lw=5, alpha=alpha, ls=(0, (4, 3))))
    else:
        ax.add_patch(PathPatch(neck, facecolor=face, edgecolor=edge, lw=4, alpha=alpha))
        ax.plot([0.85, 1.55], [2.30, 2.30], color=edge, lw=7, solid_capstyle="round")
        # stamp band
        ax.add_patch(PathPatch(Path([(0.45, 1.05), (1.95, 1.05), (1.95, 1.55), (0.45, 1.55), (0.45, 1.05)]),
                               facecolor="#F7E3B5", edgecolor="none", alpha=0.9))
        ax.text(1.2, 1.30, "ATTA", ha="center", va="center", fontsize=17, fontweight="bold",
                color="#7A5214", family="Segoe UI")
    fig.savefig(path, dpi=200, transparent=True)
    plt.close(fig)


# ---------------------------------------------------------------- mean vs median histogram
def sticky_hist(path):
    x = np.load(os.path.join(os.path.dirname(__file__), "sticky_changes.npy"))
    zero = np.abs(x) < 1e-9
    nz = x[~zero]
    fig = plt.figure(figsize=(6.4, 4.0), dpi=200)
    ax = fig.add_axes([0.10, 0.17, 0.86, 0.70])
    bins = np.arange(-10.5, 15.5, 1.0)
    cnt, edges = np.histogram(np.clip(nz, -10.4, 15.4), bins=bins)
    share = cnt / len(x) * 100
    centers = (edges[:-1] + edges[1:]) / 2
    ax.bar(centers, share, width=0.85, color="#C9CFD8", lw=0)
    zshare = zero.mean() * 100
    ax.bar([0], [zshare], width=0.85, color=WHEAT, lw=0, zorder=3)
    ax.text(0.9, zshare - 1.5, f"{zshare:.0f}% of months:\nprice did not change", fontsize=10.5,
            color=INK, va="top", ha="left", family="Segoe UI", fontweight="semibold")
    med, mean = np.median(x), x.mean()
    ax.axvline(med, color=TEAL, lw=2.4, zorder=4)
    ax.axvline(mean, color=RED, lw=2.4, ls=(0, (3, 2)), zorder=4)
    ax.text(med - 0.75, zshare * 1.02 + 6, "MEDIAN = 0\nbest guess for\nabsolute error", color=TEAL,
            fontsize=10, ha="right", va="top", family="Segoe UI", fontweight="bold")
    ax.text(mean + 0.6, zshare * 0.52, f"MEAN = +{mean:.1f}%\nwhat squared-error\nmodels predict", color=RED,
            fontsize=10, ha="left", va="center", family="Segoe UI", fontweight="bold")
    ax.set_ylim(0, zshare * 1.02 + 6.5)
    ax.set_xlim(-10.5, 15.5)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#9CA3AF")
    ax.set_yticks([])
    ax.set_xticks([-10, -5, 0, 5, 10, 15])
    ax.set_xticklabels(["-10%", "-5%", "0", "+5%", "+10%", "+15%"], family="Segoe UI", fontsize=10, color=MUTED)
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel("Monthly price change: oil, ghee, milk, rice (5 cities, 2014-2026, 3,586 months)",
                  family="Segoe UI", fontsize=9.5, color=MUTED)
    fig.savefig(path, dpi=200, transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    import sys
    if "--charts-only" not in sys.argv:
        wheat_field(os.path.join(OUT, "wheat_field.png"))
        wheat_field(os.path.join(OUT, "wheat_field_2.png"), sun_x=0.22, seed=11)
    sack(os.path.join(OUT, "sack.png"))
    sack(os.path.join(OUT, "sack_red.png"), face="#E07A5F", edge="#9C3B2A")
    sack(os.path.join(OUT, "sack_ghost.png"), face="#E9B44C", alpha=0.35, ghost=True)
    sticky_hist(os.path.join(OUT, "sticky_hist.png"))
    print("art done")
