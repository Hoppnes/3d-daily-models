"""
G05 - Tolerance Test Card : technical drawing (A3 landscape, ISO-E, 2 sheets)
Geometry is read from generate_model.py so the drawing always matches the model.
Run:  python make_drawing.py  -> ../drawings/G05_Tolerance_Test_Card_Drawing_EN.pdf + PNG per sheet
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Arc, Rectangle, PathPatch
from matplotlib.path import Path
from matplotlib.backends.backend_pdf import PdfPages

import generate_model as g

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")
A3 = (420.0, 297.0)
PT = 72 / 25.4                       # points per mm
THICK, THIN = 0.50 * PT, 0.25 * PT
FONT = "DejaVu Sans"
DIM_FS, NOTE_FS, VIEW_FS = 7.5, 7.5, 9.5
DATE = "2026-12-20"
DWG_NO = "G05-TOL-01"


# ================================================================ sheet frame
def new_sheet():
    fig = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A3[0]); ax.set_ylim(0, A3[1]); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((20, 10), 390, 277, fill=False, lw=0.7 * PT))
    for i in range(8):                               # zone marks
        x = 20 + (i + 0.5) * 390 / 8
        ax.text(x, 288.5, str(i + 1), ha="center", va="bottom", fontsize=6, family=FONT)
        ax.text(x, 8.5, str(i + 1), ha="center", va="top", fontsize=6, family=FONT)
    for i, z in enumerate("DCBA"):
        y = 10 + (i + 0.5) * 277 / 4
        ax.text(17.5, y, z, ha="center", va="center", fontsize=6, family=FONT)
        ax.text(412.5, y, z, ha="center", va="center", fontsize=6, family=FONT)
    return fig, ax


def title_block(ax, sheet, n_sheets, title, scale, mass):
    x0, y0, w, h = 230, 10, 180, 44
    ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=THICK))
    rows = [y0 + 11, y0 + 22, y0 + 33]
    for y in rows:
        ax.plot([x0, x0 + w], [y, y], color="k", lw=THIN)
    for x in (x0 + 60, x0 + 120):
        ax.plot([x, x], [y0, y0 + 22], color="k", lw=THIN)
    ax.plot([x0 + 120, x0 + 120], [y0 + 22, y0 + 44], color="k", lw=THIN)

    def cell(x, y, label, value, fs=8.5, bold=False):
        ax.text(x + 1.5, y + 8.6, label, fontsize=5.2, family=FONT, color="0.35", va="center")
        ax.text(x + 1.5, y + 3.6, value, fontsize=fs, family=FONT, va="center",
                weight="bold" if bold else "normal")

    cell(x0, y0 + 33, "TITLE", title, 10, True)
    cell(x0 + 120, y0 + 33, "DRAWING NO.", DWG_NO, 10, True)
    cell(x0, y0 + 22, "PROJECT", "3D Daily Models, Day 05")
    cell(x0 + 120, y0 + 22, "SHEET", f"{sheet} / {n_sheets}")
    cell(x0, y0 + 11, "MATERIAL", "Hyper PLA (rigid)")
    cell(x0 + 60, y0 + 11, "SCALE", scale)
    cell(x0 + 120, y0 + 11, "UNITS / FORMAT", "mm  /  A3")
    cell(x0, y0, "DRAWN", f"Hoppnes   {DATE}")
    cell(x0 + 60, y0, "MASS (solid)", mass)
    # projection symbol ISO-E (first angle)
    px, py = x0 + 150, y0 + 5.5
    ax.add_patch(Polygon([(px - 9, py - 3), (px - 2, py - 1.8), (px - 2, py + 1.8), (px - 9, py + 3)],
                         closed=True, fill=False, lw=THIN))
    ax.add_patch(Circle((px + 5, py), 3, fill=False, lw=THIN))
    ax.add_patch(Circle((px + 5, py), 1.6, fill=False, lw=THIN))
    ax.plot([px - 11, px - 0.5], [py, py], color="k", lw=0.15 * PT, dashes=(6, 1.5, 1, 1.5))
    ax.text(px + 10, py, "ISO-E", fontsize=6.5, family=FONT, va="center")


# ================================================================ primitives
class View:
    """Maps model (u, v) mm to paper mm with a scale and origin."""
    def __init__(self, ax, ox, oy, s):
        self.ax, self.ox, self.oy, self.s = ax, ox, oy, s

    def p(self, u, v):
        return self.ox + u * self.s, self.oy + v * self.s

    def P(self, pts):
        pts = np.asarray(pts, float)
        return np.c_[self.ox + pts[:, 0] * self.s, self.oy + pts[:, 1] * self.s]

    def line(self, pts, lw=THICK, style="-", color="k"):
        q = self.P(pts)
        kw = {}
        if style == "hidden":                      # dash lengths scale with line width
            kw["dashes"] = (12, 4)
        elif style == "center":
            kw["dashes"] = (24, 4, 2, 4)
        self.ax.plot(q[:, 0], q[:, 1], color=color, lw=lw, solid_capstyle="round", **kw)

    def poly(self, pts, lw=THICK, hatch=None, fc="none"):
        q = self.P(pts)
        self.ax.add_patch(Polygon(q, closed=True, fill=fc != "none", fc=fc, ec="k", lw=lw,
                                  hatch=hatch))

    def circle(self, u, v, r, lw=THICK, style="-"):
        cx, cy = self.p(u, v)
        ls = (0, (12, 4)) if style == "hidden" else "-"
        self.ax.add_patch(Circle((cx, cy), r * self.s, fill=False, lw=lw, linestyle=ls))

    def cross(self, u, v, r):
        e = r + 1.5 / self.s
        self.line([(u - e, v), (u + e, v)], THIN, "center")
        self.line([(u, v - e), (u, v + e)], THIN, "center")

    def text_outline(self, s, h, u, v, lw=0.12 * PT):
        cs = g.text_cs(s, h)
        for poly in cs.to_polygons():
            q = np.vstack([poly, poly[:1]])
            self.line(q + [u, v], lw)


def arrow(ax, tip, direction, size=2.6):
    d = np.asarray(direction, float); d /= np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    t = np.asarray(tip, float)
    ax.add_patch(Polygon([t, t - d * size + n * size * 0.17, t - d * size - n * size * 0.17],
                         closed=True, fc="k", ec="k", lw=0.1))


def dim(ax, a, b, offset, text, side=1, text_pos=0.5, ext_from=None, fs=DIM_FS, rot=None):
    """Aligned linear dimension between paper points a and b, offset (mm) along the normal."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a; L = np.linalg.norm(d); d /= L
    n = np.array([-d[1], d[0]]) * side
    a2, b2 = a + n * offset, b + n * offset
    fa = a if ext_from is None else np.asarray(ext_from[0], float)
    fb = b if ext_from is None else np.asarray(ext_from[1], float)
    for f, e in ((fa, a2), (fb, b2)):
        v = e - f
        if np.linalg.norm(v) > 0.3:
            vv = v / np.linalg.norm(v)
            ax.plot([f[0] + vv[0] * 0.8, e[0] + vv[0] * 1.5], [f[1] + vv[1] * 0.8, e[1] + vv[1] * 1.5],
                    color="k", lw=THIN)
    if L >= 9:
        ax.plot([a2[0], b2[0]], [a2[1], b2[1]], color="k", lw=THIN)
        arrow(ax, a2, -d); arrow(ax, b2, d)
    else:                                       # arrows outside for short dims
        ax.plot([a2[0] - d[0] * 5, b2[0] + d[0] * 5], [a2[1] - d[1] * 5, b2[1] + d[1] * 5], color="k", lw=THIN)
        arrow(ax, a2, d); arrow(ax, b2, -d)
    m = a2 + (b2 - a2) * text_pos + n * 1.4
    ang = np.degrees(np.arctan2(d[1], d[0])) if rot is None else rot
    if ang > 90 or ang <= -90:
        ang -= 180
    ax.text(m[0], m[1], text, fontsize=fs, family=FONT, ha="center", va="bottom" if side > 0 else "top",
            rotation=ang, rotation_mode="anchor")


def leader(ax, tip, knee, text, fs=DIM_FS, ha="left"):
    tip, knee = np.asarray(tip, float), np.asarray(knee, float)
    ax.plot([tip[0], knee[0]], [tip[1], knee[1]], color="k", lw=THIN)
    arrow(ax, tip, tip - knee)
    end = knee + ([12, 0] if ha == "left" else [-12, 0])
    ax.plot([knee[0], end[0]], [knee[1], end[1]], color="k", lw=THIN)
    ax.text(knee[0] + (1 if ha == "left" else -1), knee[1] + 0.8, text, fontsize=fs, family=FONT,
            ha=ha, va="bottom")


def view_title(ax, x, y, text, scale):
    ax.text(x, y, text, fontsize=VIEW_FS, family=FONT, weight="bold", ha="center", va="bottom")
    ax.text(x, y - 1.2, f"SCALE {scale}", fontsize=6.5, family=FONT, ha="center", va="top")


def table(ax, x, y, col_w, rows, row_h=5.2, header_fs=6.8, fs=7.2, title=None):
    if title:
        ax.text(x, y + 2, title, fontsize=8.5, family=FONT, weight="bold", va="bottom")
    W = sum(col_w)
    for r, row in enumerate(rows):
        yy = y - r * row_h
        cx = x
        for c, (cell, w) in enumerate(zip(row, col_w)):
            ax.text(cx + w / 2, yy - row_h / 2, cell, fontsize=header_fs if r == 0 else fs, family=FONT,
                    ha="center", va="center", weight="bold" if r == 0 else "normal")
            cx += w
        ax.plot([x, x + W], [yy - row_h, yy - row_h], color="k", lw=THIN if r else THICK * 0.6)
    H = row_h * len(rows)
    ax.add_patch(Rectangle((x, y - H), W, H, fill=False, lw=THICK * 0.8))
    cx = x
    for w in col_w[:-1]:
        cx += w
        ax.plot([cx, cx], [y, y - H], color="k", lw=THIN)


def notes(ax, x, y, lines, title="NOTES"):
    ax.text(x, y, title, fontsize=8.5, family=FONT, weight="bold", va="top")
    for i, t in enumerate(lines):
        ax.text(x, y - 5.5 - i * 4.4, t, fontsize=NOTE_FS, family=FONT, va="top")


# ================================================================ geometry
def rounded_rect_pts(w, h, r, n=12):
    pts = []
    for cx, cy, a0 in ((w - r, r, -90), (w - r, h - r, 0), (r, h - r, 90), (r, r, 180)):
        for t in np.radians(np.linspace(a0, a0 + 90, n)):
            pts.append((cx + r * np.cos(t), cy + r * np.sin(t)))
    return pts


def disc_geom(c):
    gap = c * np.sqrt(2)
    h2 = g.CARD_T / 2
    rtip = g.DISC_RMID - h2
    return gap, rtip, h2


def section_b_pieces():
    """Section B-B (plane y = Y_B): plate pieces between the diamond holes, and the discs."""
    T = g.CARD_T
    xs = [g.X0 + i * g.PITCH_X for i in range(len(g.CLEARANCES))]
    ch = g.EDGE_CHAMFER
    plates, discs = [], []
    left = [(ch, 0), (0, ch), (0, T)]                  # outer left edge
    for i, (x, c) in enumerate(zip(xs, g.CLEARANCES)):
        gap, rtip, h2 = disc_geom(c)
        hole_left = [(x - rtip - gap, T), (x - g.DISC_RMID - gap, h2), (x - rtip - gap, 0)]
        plates.append(left + hole_left)
        left = [(x + rtip + gap, 0), (x + g.DISC_RMID + gap, h2), (x + rtip + gap, T)]
        zt = T - g.DISC_SLOT_D
        discs.append([(x - rtip, 0), (x + rtip, 0), (x + g.DISC_RMID, h2), (x + g.DISC_RMID - (zt - h2), zt),
                      (x - g.DISC_RMID + (zt - h2), zt), (x - g.DISC_RMID, h2)])
    plates.append(left + [(g.CARD_W, T), (g.CARD_W, ch), (g.CARD_W - ch, 0)])
    return plates, discs


# ================================================================ sheet 1 : card
def sheet1(pdf):
    fig, ax = new_sheet()
    S = 2.0
    v = View(ax, 62, 138, S)
    W, H, T = g.CARD_W, g.CARD_H, g.CARD_T
    xs = [g.X0 + i * g.PITCH_X for i in range(len(g.CLEARANCES))]

    # --- top view
    v.line(rounded_rect_pts(W, H, g.CARD_R) + [rounded_rect_pts(W, H, g.CARD_R)[0]])
    ch = g.EDGE_CHAMFER
    inner = rounded_rect_pts(W - 2 * ch, H - 2 * ch, g.CARD_R - ch)
    v.line(np.array(inner + inner[:1]) + ch, THIN, "hidden")
    for x, c in zip(xs, g.CLEARANCES):
        # row A hole
        v.circle(x, g.Y_A, (g.HOLE_D + c) / 2); v.cross(x, g.Y_A, (g.HOLE_D + c) / 2)
        # row B: visible hole opening + disc top; hidden widest diameters
        gap, rtip, h2 = disc_geom(c)
        v.circle(x, g.Y_B, rtip + gap); v.circle(x, g.Y_B, rtip)
        v.circle(x, g.Y_B, g.DISC_RMID + gap, THIN, "hidden"); v.circle(x, g.Y_B, g.DISC_RMID, THIN, "hidden")
        hw = g.DISC_SLOT_W / 2
        xr = np.sqrt(rtip ** 2 - hw ** 2)
        v.line([(x - xr, g.Y_B - hw), (x + xr, g.Y_B - hw)], THIN)
        v.line([(x - xr, g.Y_B + hw), (x + xr, g.Y_B + hw)], THIN)
        v.cross(x, g.Y_B, g.DISC_RMID + gap)
        # row C slot
        w2, l2 = (g.SLOT_W + c) / 2, g.SLOT_L / 2
        v.line([(x - w2, g.Y_C - l2), (x + w2, g.Y_C - l2), (x + w2, g.Y_C + l2), (x - w2, g.Y_C + l2),
                (x - w2, g.Y_C - l2)])
        v.line([(x, g.Y_C - l2 - 1), (x, g.Y_C + l2 + 1)], THIN, "center")
        v.text_outline(f".{int(round(c * 100)):02d}", 3.2, x, g.Y_LABEL)
    for letter, y in (("A", g.Y_A), ("B", g.Y_B), ("C", g.Y_C)):
        v.text_outline(letter, 3.2, 3.3, y)
    v.text_outline("G05 TOLERANCE CARD  mm", 2.8, W / 2, g.Y_TITLE)

    # dimensions - top view
    dim(ax, v.p(0, H), v.p(W, H), 18, f"{W:.2f}")
    dim(ax, v.p(W, 0), v.p(W, H), 42, f"{H:.2f}", side=-1, ext_from=(v.p(W - g.CARD_R, 0), v.p(W - g.CARD_R, H)))
    dim(ax, v.p(0, 0), v.p(xs[0], 0), 9, f"{g.X0:.2f}", side=-1, ext_from=(v.p(0, g.CARD_R), v.p(xs[0], g.Y_C - 5)))
    dim(ax, v.p(xs[0], 0), v.p(xs[-1], 0), 9, f"6 × {g.PITCH_X:.2f} (= {g.PITCH_X * 6:.2f})", side=-1,
        ext_from=(v.p(xs[0], g.Y_C - 5), v.p(xs[-1], g.Y_C - 5)))
    for k, (y, lab) in enumerate(((g.Y_C, f"{g.Y_C:.2f}"), (g.Y_B, f"{g.Y_B:.2f}"), (g.Y_A, f"{g.Y_A:.2f}"),
                                  (g.Y_LABEL, f"{g.Y_LABEL:.2f}"))):
        dim(ax, v.p(W, 0), v.p(W, y), 8 + 8 * k, lab, side=-1,
            ext_from=(v.p(W - g.CARD_R, 0), v.p(xs[-1] + 5, y)))
    dim(ax, v.p(xs[-1] + 3, g.Y_C - g.SLOT_L / 2), v.p(xs[-1] + 3, g.Y_C + g.SLOT_L / 2), 1.0, "8.00",
        side=-1, ext_from=(v.p(xs[-1] + 2.6, g.Y_C - 4), v.p(xs[-1] + 2.6, g.Y_C + 4)))
    leader(ax, v.p(xs[0] - 1.9, g.Y_A + 1.9), (v.p(xs[0], 0)[0] - 3, v.p(0, H)[1] + 6),
           "A:  7× Ø(5.00 + c)  THRU", ha="right")
    leader(ax, v.p(xs[0] - (2.5 + 0.14) * 0.71, g.Y_B - (2.5 + 0.14) * 0.71), (v.p(0, 0)[0] - 4, v.p(0, g.Y_B - 12)[1]),
           "B:  7× captive disc\n     see DETAIL C", ha="right")
    leader(ax, v.p(xs[0] - 2.05, g.Y_C - 2), (v.p(0, 0)[0] - 4, v.p(0, g.Y_C - 8)[1]),
           "C:  7× (4.00 + c)\n     × 8.00  THRU", ha="right")
    leader(ax, v.p(xs[3] + 2, g.Y_LABEL + 1.6), (v.p(xs[3], 0)[0] + 8, v.p(0, H)[1] + 6),
           "Engraved labels, depth 0.60, value of c")
    leader(ax, v.p(W - 0.9, H - 0.9), (v.p(W, 0)[0] + 4, v.p(0, H)[1] + 4), f"R{g.CARD_R:.2f} (ID-1)")
    # section line B-B
    yb = v.p(0, g.Y_B)[1]
    for xx, d in ((v.p(-4, 0)[0], 1), (v.p(W + 4, 0)[0], -1)):
        ax.plot([xx, xx + d * 6], [yb, yb], color="k", lw=THICK * 1.6)
        arrow(ax, (xx + d * 3, yb - 6), (0, -1), 3)
        ax.plot([xx + d * 3, xx + d * 3], [yb, yb - 3.5], color="k", lw=THIN)
        ax.text(xx + d * 3, yb - 8, "B", fontsize=VIEW_FS, family=FONT, weight="bold", ha="center", va="top")
    ax.plot([v.p(-4, 0)[0] + 6, v.p(W + 4, 0)[0] - 6], [yb, yb], color="k", lw=THIN, dashes=(24, 4, 2, 4))
    view_title(ax, v.p(W / 2, 0)[0], 258, "TOP VIEW", "2:1")

    # --- section B-B
    vs = View(ax, 62, 106, S)
    plates, discs = section_b_pieces()
    for p in plates:
        vs.poly(p, hatch="//////")
    for d in discs:
        vs.poly(d, hatch="\\\\\\\\")
    dim(ax, vs.p(W, 0), vs.p(W, T), 6, f"{T:.2f}", side=-1)
    view_title(ax, vs.p(W / 2, 0)[0], 98, "SECTION B-B", "2:1")
    ax.text(vs.p(W / 2, 0)[0], 92, "(discs hatched the other way: separate bodies printed in place)",
            fontsize=6.5, family=FONT, ha="center", va="top", style="italic")
    k = 4
    cx, cy = vs.p(xs[k], T / 2)
    ax.add_patch(Circle((cx, cy), 13, fill=False, lw=THIN))
    ax.text(cx + 10, cy + 10, "C", fontsize=VIEW_FS, family=FONT, weight="bold")

    # --- detail C, 8:1 (column c = 0.30)
    D = 8.0
    c = g.CLEARANCES[k]
    gap, rtip, h2 = disc_geom(c)
    vd = View(ax, 345, 200, D)
    span = 6.0
    plate_l = [(-span, 0), (-rtip - gap, 0), (-g.DISC_RMID - gap, h2), (-rtip - gap, T), (-span, T)]
    plate_r = [(span, 0), (rtip + gap, 0), (g.DISC_RMID + gap, h2), (rtip + gap, T), (span, T)]
    zt = T - g.DISC_SLOT_D
    disc = [(-rtip, 0), (rtip, 0), (g.DISC_RMID, h2), (g.DISC_RMID - (zt - h2), zt),
            (-g.DISC_RMID + (zt - h2), zt), (-g.DISC_RMID, h2)]
    vd.poly(plate_l, hatch="/////"); vd.poly(plate_r, hatch="/////"); vd.poly(disc, hatch="\\\\\\\\")
    # break lines
    for s_ in (-span, span):
        z = np.linspace(-0.3, T + 0.3, 30)
        vd.line(np.c_[s_ + 0.15 * np.sin(z * 6), z], THIN)
    vd.line([(0, -0.6), (0, T + 0.6)], THIN, "center")
    # dims
    dim(ax, vd.p(-g.DISC_RMID, h2), vd.p(g.DISC_RMID, h2), 22, f"Ø{2 * g.DISC_RMID:.2f}",
        ext_from=(vd.p(-g.DISC_RMID, h2), vd.p(g.DISC_RMID, h2)))
    dim(ax, vd.p(-rtip, 0), vd.p(rtip, 0), 8, f"Ø{2 * rtip:.2f}", side=-1)
    dim(ax, vd.p(-rtip - gap, 0), vd.p(rtip + gap, 0), 17, "Ø(5.00 + 2√2 × c)", side=-1)
    dim(ax, vd.p(span, 0), vd.p(span, T), 6, f"{T:.2f}", side=-1)
    dim(ax, vd.p(-span, T), vd.p(-span, zt), 13, f"{g.DISC_SLOT_D:.2f}", side=-1)  # slot depth
    # normal gap callout
    pa = np.array(vd.p(g.DISC_RMID - 0.75, h2 + 0.75))
    leader(ax, pa, (pa[0] + 8, pa[1] + 14), "gap c ⊥ 45° wall")
    ax.add_patch(Arc(vd.p(g.DISC_RMID + gap, h2), 9, 9, theta1=135, theta2=180, lw=THIN))
    ax.text(*(np.array(vd.p(g.DISC_RMID + gap, h2)) + [-9, 1.2]), "45°", fontsize=DIM_FS, family=FONT,
            bbox=dict(fc="white", ec="none", pad=0.4))
    view_title(ax, 345, 250, "DETAIL C  (c = 0.30)", "8:1")

    # --- clearance table
    rows = [["COL", "c", "A: hole Ø", "B: gap ⊥ / horiz.", "C: slot width"]]
    for i, c in enumerate(g.CLEARANCES):
        rows.append([str(i + 1), f"{c:.2f}", f"{g.HOLE_D + c:.2f}", f"{c:.2f} / {c * np.sqrt(2):.2f}",
                     f"{g.SLOT_W + c:.2f}"])
    table(ax, 292, 166, [11, 14, 22, 34, 26], rows, title="CLEARANCE SCALE  (all values mm)")

    notes(ax, 25, 70, [
        "1.  c = designed clearance (CAD value). Labels on the card show c in hundredths: '.25' = 0.25 mm.",
        "2.  Row A is tested with the reference pin Ø5.00, row C with the reference key 4.00 (sheet 2).",
        "3.  Row B prints in place: discs are separate bodies. Free-turning disc = usable rotating gap.",
        "4.  Print flat, top face up, no supports. 0.2 mm layers, 3 walls, 0.4 nozzle. Do not post-process holes.",
        "5.  Edges and text not dimensioned are for reference only. Untoleranced dims ±0.2.",
        "6.  Card outline per ISO/IEC 7810 ID-1 (85.60 × 53.98, R3.18). Bottom edge chamfer 0.40 × 45°.",
    ])
    title_block(ax, 1, 2, "TOLERANCE TEST CARD", "2:1  (DETAIL 8:1)", "≈15 g")
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, "G05_Tolerance_Test_Card_Drawing_EN_Sheet1.png"), dpi=200)
    plt.close(fig)


# ================================================================ sheet 2 : accessories
def thread_side(v, x0, z0, length, major, minor, external=True, chamfer=1.0):
    """Conventional thread representation (ISO 6410) in a side view."""
    R, r = major / 2, minor / 2
    if external:
        v.line([(x0 - R, z0), (x0 - R, z0 + length - chamfer), (x0 - R + chamfer, z0 + length),
                (x0 + R - chamfer, z0 + length), (x0 + R, z0 + length - chamfer), (x0 + R, z0)])
        v.line([(x0 - r, z0), (x0 - r, z0 + length - 0.2)], THIN)
        v.line([(x0 + r, z0), (x0 + r, z0 + length - 0.2)], THIN)
        v.line([(x0 - R, z0 + length - chamfer), (x0 + R, z0 + length - chamfer)], THIN)


def sheet2(pdf):
    fig, ax = new_sheet()
    S = 3.0

    # --- reference pin, front view 3:1
    v = View(ax, 60, 205, S)
    hr, r, L, Ht, chf = g.PIN_HEAD_D / 2, g.PIN_D / 2, g.PIN_L, g.PIN_HEAD_T, g.PIN_CHAMF
    v.line([(-hr, 0), (hr, 0), (hr, Ht), (r, Ht), (r, Ht + L - chf), (r - chf, Ht + L), (-r + chf, Ht + L),
            (-r, Ht + L - chf), (-r, Ht), (-hr, Ht), (-hr, 0)])
    v.line([(-r + chf, Ht + L - chf), (r - chf, Ht + L - chf)], THIN)
    v.line([(0, -1), (0, Ht + L + 1)], THIN, "center")
    dim(ax, v.p(-r, Ht + L), v.p(r, Ht + L), 8, f"Ø{g.PIN_D:.2f}", ext_from=(v.p(-r, Ht + L - chf), v.p(r, Ht + L - chf)))
    dim(ax, v.p(-hr, 0), v.p(hr, 0), 8, f"Ø{g.PIN_HEAD_D:.2f}", side=-1)
    dim(ax, v.p(hr, 0), v.p(hr, Ht), 6, f"{Ht:.2f}", side=-1)
    dim(ax, v.p(r, Ht), v.p(r, Ht + L), 14, f"{L:.2f}", side=-1, ext_from=(v.p(r, Ht), v.p(r, Ht + L)))
    leader(ax, v.p(r - chf / 2, Ht + L - chf / 2), (v.p(r, 0)[0] + 14, v.p(0, Ht + L)[1] + 10), "0.50 × 45°")
    view_title(ax, 60, 262, "REFERENCE PIN", "3:1")

    # --- reference key, front + side 3:1
    v = View(ax, 135, 205, S)
    bx, by, bz = g.KEY_BASE
    kw, kl, kh = g.KEY_W, g.KEY_L, g.KEY_H
    v.line([(-bx / 2, 0), (bx / 2, 0), (bx / 2, bz), (kw / 2, bz), (kw / 2, bz + kh), (-kw / 2, bz + kh),
            (-kw / 2, bz), (-bx / 2, bz), (-bx / 2, 0)])
    v.line([(0, -1), (0, bz + kh + 1)], THIN, "center")
    dim(ax, v.p(-kw / 2, bz + kh), v.p(kw / 2, bz + kh), 8, f"{kw:.2f}")
    dim(ax, v.p(-bx / 2, 0), v.p(bx / 2, 0), 8, f"{bx:.2f}", side=-1)
    dim(ax, v.p(bx / 2, 0), v.p(bx / 2, bz), 6, f"{bz:.2f}", side=-1)
    dim(ax, v.p(kw / 2, bz), v.p(kw / 2, bz + kh), 16, f"{kh:.2f}", side=-1,
        ext_from=(v.p(kw / 2, bz), v.p(kw / 2, bz + kh)))
    v2 = View(ax, 190, 205, S)
    v2.line([(-by / 2, 0), (by / 2, 0), (by / 2, bz), (kl / 2, bz), (kl / 2, bz + kh), (-kl / 2, bz + kh),
             (-kl / 2, bz), (-by / 2, bz), (-by / 2, 0)])
    v2.line([(0, -1), (0, bz + kh + 1)], THIN, "center")
    dim(ax, v2.p(-kl / 2, bz + kh), v2.p(kl / 2, bz + kh), 8, f"{kl:.2f}")
    dim(ax, v2.p(-by / 2, 0), v2.p(by / 2, 0), 8, f"{by:.2f}", side=-1)
    view_title(ax, 162, 262, "REFERENCE KEY  (front / side)", "3:1")

    # --- bolt front view 3:1
    v = View(ax, 262, 192, S)
    af, ht, bl = g.BOLT_HEAD_AF, g.BOLT_HEAD_T, g.BOLT_LEN
    v.line([(-af / 2, 0), (af / 2, 0), (af / 2, ht), (-af / 2, ht), (-af / 2, 0)])
    v.line([(0, 0), (0, ht)])
    thread_side(v, 0, ht, bl, g.TH_MAJOR, g.TH_MAJOR - 2 * g.TH_DEPTH, chamfer=1.5)
    v.line([(0, -1), (0, ht + bl + 1.5)], THIN, "center")
    dim(ax, v.p(-g.TH_MAJOR / 2, ht + bl), v.p(g.TH_MAJOR / 2, ht + bl), 8, f"Ø{g.TH_MAJOR:.2f}",
        ext_from=(v.p(-g.TH_MAJOR / 2, ht + bl - 1.5), v.p(g.TH_MAJOR / 2, ht + bl - 1.5)))
    dim(ax, v.p(-af / 2, 0), v.p(af / 2, 0), 8, f"{af:.2f} A/F", side=-1)
    dim(ax, v.p(af / 2, 0), v.p(af / 2, ht), 6, f"{ht:.2f}", side=-1)
    dim(ax, v.p(g.TH_MAJOR / 2, ht), v.p(g.TH_MAJOR / 2, ht + bl), 12, f"{bl:.2f}", side=-1,
        ext_from=(v.p(g.TH_MAJOR / 2, ht), v.p(g.TH_MAJOR / 2, ht + bl)))
    leader(ax, v.p(-g.TH_MAJOR / 2, ht + bl / 2), (v.p(-af / 2, 0)[0] - 6, v.p(0, ht + bl / 2)[1] + 8),
           "D12 × P2.0, 60°, RH", ha="right")
    view_title(ax, 262, 262, "THREAD TEST BOLT", "3:1")

    # --- thread profile detail 10:1
    vd = View(ax, 345, 205, 10.0)
    P, h = g.TH_PITCH, g.TH_DEPTH
    fl = h * np.tan(np.radians(30)); flat = (P - 2 * fl) / 2
    u = [0, flat, flat + fl, 2 * flat + fl, P]
    prof = []
    for k_ in range(2):
        for uu, rr in zip(u, [0, 0, h, h, 0]):
            prof.append((k_ * P + uu - P, rr))
    prof = np.array(prof)
    vd.line(np.c_[prof[:, 1], prof[:, 0]])                 # radial = horizontal, axial = vertical
    vd.line([(0, -P - 0.3), (0, P + 0.3)], THIN, "center")
    dim(ax, vd.p(h, -P + flat + fl), vd.p(h, flat + fl), 10, f"P {P:.2f}", side=-1,
        ext_from=(vd.p(h, -P + flat + fl), vd.p(h, flat + fl)))
    dim(ax, vd.p(0, -P), vd.p(h, -P), 6, f"{h:.2f}", side=-1)
    dim(ax, vd.p(h, flat + fl), vd.p(h, 2 * flat + fl), 4, f"{flat:.2f}", side=-1, text_pos=1.9,
        ext_from=(vd.p(h, flat + fl), vd.p(h, 2 * flat + fl)))
    # included 60 deg angle at the virtual apex of the crest
    apex = (h + (flat / 2) / np.tan(np.radians(30)), flat + fl + flat / 2)
    for uu in (flat, 2 * flat + 2 * fl):
        vd.line([apex, (h, flat + fl if uu == flat else 2 * flat + fl)], THIN)
    ax.add_patch(Arc(vd.p(*apex), 22, 22, theta1=150, theta2=210, lw=THIN))
    ax.text(*(np.array(vd.p(*apex)) + [-17, -1.2]), "60°", fontsize=DIM_FS, family=FONT)
    ax.text(335, 168, "minor Ø10.00 / major Ø12.00\nnut: radial offset c = .20 / .30 / .40",
            fontsize=6.8, family=FONT, va="top")
    view_title(ax, 352, 262, "THREAD PROFILE", "10:1")

    # --- nut bar: top view + section A-A, 2:1
    S2 = 2.0
    L_, W_, H_ = g.NUT_BAR
    v = View(ax, 52 + L_, 135, S2)
    v.line(np.array(rounded_rect_pts(L_, W_, 2.0) + rounded_rect_pts(L_, W_, 2.0)[:1]) - [L_ / 2, W_ / 2])
    for i, c in enumerate(g.NUT_CLEARANCES):
        x = (i - 1) * g.NUT_PITCH
        rin = g.TH_MAJOR / 2 + c
        v.circle(x, 0, rin + 0.8)                              # countersink edge
        v.circle(x, 0, g.TH_MAJOR / 2 - g.TH_DEPTH + c)         # minor = visible hole
        ax.add_patch(Arc(v.p(x, 0), 2 * rin * S2, 2 * rin * S2, theta1=10, theta2=280, lw=THIN))
        v.cross(x, 0, rin + 0.8)
    dim(ax, v.p(-L_ / 2, W_ / 2), v.p(L_ / 2, W_ / 2), 10, f"{L_:.2f}")
    dim(ax, v.p(L_ / 2, -W_ / 2), v.p(L_ / 2, W_ / 2), 26, f"{W_:.2f}", side=-1)
    dim(ax, v.p(-g.NUT_PITCH, -W_ / 2), v.p(0, -W_ / 2), 8, f"{g.NUT_PITCH:.2f}", side=-1,
        ext_from=(v.p(-g.NUT_PITCH, -7.5), v.p(0, -7.5)))
    dim(ax, v.p(0, -W_ / 2), v.p(g.NUT_PITCH, -W_ / 2), 8, f"{g.NUT_PITCH:.2f}", side=-1,
        ext_from=(v.p(0, -7.5), v.p(g.NUT_PITCH, -7.5)))
    leader(ax, v.p(g.NUT_PITCH + 4.5, 4.5), (v.p(L_ / 2, 0)[0] + 22, v.p(0, W_ / 2)[1] + 2),
           "3× internal thread D12 × P2.0 RH,\nradial clearance c = .20 / .30 / .40")
    leader(ax, v.p(g.NUT_PITCH - 3.5, -W_ / 2 + 0.6), (v.p(L_ / 2, 0)[0] + 18, v.p(0, -W_ / 2)[1] - 12),
           "Labels on front face, depth 0.60")
    # section line A-A
    ya = v.p(0, 0)[1]
    ax.plot([v.p(-L_ / 2 - 4, 0)[0], v.p(L_ / 2 + 4, 0)[0]], [ya, ya], color="k", lw=THIN, dashes=(24, 4, 2, 4))
    for xx in (v.p(-L_ / 2 - 6, 0)[0], v.p(L_ / 2 + 6, 0)[0]):
        ax.plot([xx - 3, xx + 3], [ya, ya], color="k", lw=THICK * 1.6)
        arrow(ax, (xx, ya - 6), (0, -1), 3)
        ax.plot([xx, xx], [ya, ya - 3.5], color="k", lw=THIN)
        ax.text(xx + 3, ya - 6, "A", fontsize=VIEW_FS, family=FONT, weight="bold", va="center")
    view_title(ax, 52 + L_, 180, "THREAD NUT BAR, TOP VIEW", "2:1")

    vs = View(ax, 52 + L_, 88, S2)
    pieces = []
    left = [(-L_ / 2, 0), (-L_ / 2, H_)]
    for i, c in enumerate(g.NUT_CLEARANCES):
        x = (i - 1) * g.NUT_PITCH
        rmin = g.TH_MAJOR / 2 - g.TH_DEPTH + c
        rin = g.TH_MAJOR / 2 + c
        d = 0.8
        pieces.append(left + [(x - rin - d, H_), (x - rin, H_ - d), (x - rmin, H_ - d),
                              (x - rmin, d), (x - rin, d), (x - rin - d, 0)])
        left = [(x + rin + d, 0), (x + rin, d), (x + rmin, d), (x + rmin, H_ - d), (x + rin, H_ - d),
                (x + rin + d, H_)]
    pieces.append(left + [(L_ / 2, H_), (L_ / 2, 0)])
    for p in pieces:
        vs.poly(p, hatch="//////")
    for i, c in enumerate(g.NUT_CLEARANCES):
        x = (i - 1) * g.NUT_PITCH
        rin = g.TH_MAJOR / 2 + c
        for sgn in (-1, 1):
            vs.line([(x + sgn * rin, 0.8), (x + sgn * rin, H_ - 0.8)], THIN)   # major Ø = thin
        vs.line([(x, -1), (x, H_ + 1)], THIN, "center")
    dim(ax, vs.p(L_ / 2, 0), vs.p(L_ / 2, H_), 6, f"{H_:.2f}", side=-1)
    leader(ax, vs.p(g.NUT_PITCH - g.TH_MAJOR / 2 - 0.4 - 0.4, H_ - 0.4),
           (vs.p(L_ / 2, 0)[0] + 18, vs.p(0, H_)[1] + 8), "0.80 × 45° both faces")
    view_title(ax, 52 + L_, 76, "SECTION A-A", "2:1")

    # --- fit results table (to fill in after printing)
    rows = [["c", "A: pin", "B: disc", "C: key", "Thread"]]
    for c in g.CLEARANCES:
        rows.append([f"{c:.2f}", "", "", "", "" if c in g.NUT_CLEARANCES else "n/a"])
    table(ax, 300, 150, [16, 22, 22, 22, 22], rows, row_h=6.0,
          title="FIT RESULTS  (fill in after printing)")
    ax.text(300, 98, "Key:  X = no fit   P = press   S = slide   F = free / turns",
            fontsize=6.8, family=FONT, va="top")

    notes(ax, 25, 58, [
        "1.  Print pin, key and bolt standing (axis vertical) so their walls match the card holes.",
        "2.  Thread is a custom 60° single-start profile, not ISO metric. Nut and bolt mate at every c.",
        "3.  Record results on this sheet and copy the chosen values into the next models' scripts.",
    ])
    title_block(ax, 2, 2, "TOLERANCE TEST ACCESSORIES", "3:1 / 2:1 / 10:1", "≈11 g (all four)")
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, "G05_Tolerance_Test_Card_Drawing_EN_Sheet2.png"), dpi=200)
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    with PdfPages(os.path.join(OUT, "G05_Tolerance_Test_Card_Drawing_EN.pdf")) as pdf:
        sheet1(pdf)
        sheet2(pdf)
        d = pdf.infodict()
        d["Title"] = "G05 Tolerance Test Card, Technical Drawing"
        d["Author"] = "Hoppnes"


if __name__ == "__main__":
    main()
