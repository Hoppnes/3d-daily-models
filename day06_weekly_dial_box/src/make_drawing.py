"""
G06: Weekly Dial Box, technical drawing (A3 landscape, ISO-E, 2 sheets)
Sections are cut from the model in generate_model.py, so the drawing always matches it.
Run after render_preview.py:  python make_drawing.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle, PathPatch
from matplotlib.path import Path
from matplotlib.backends.backend_pdf import PdfPages

import generate_model as g

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "drawings")
A3 = (420.0, 297.0)
PT = 72 / 25.4                       # points per mm
THICK, THIN = 0.50 * PT, 0.25 * PT
FONT = "DejaVu Sans"
DIM_FS, NOTE_FS, VIEW_FS = 7.5, 7.5, 9.5
DATE = "2026-12-23"
DWG_NO = "G06-BOX-05"
plt.rcParams["hatch.linewidth"] = 0.5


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
    cell(x0, y0 + 22, "PROJECT", "3D Daily Models, Day 06")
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
def section(m):
    """Cut at x = 0. Returns loops with u = y (front on the left) and v = z."""
    t = m.transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float))
    return t.slice(0.01).to_polygons()


def hatched(v, loops, hatch, lw=0.35 * PT):
    if not len(loops):
        return
    verts, codes = [], []
    for q in loops:
        q = v.P(q)
        verts += [*q, q[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
    v.ax.add_patch(PathPatch(Path(verts, codes), fc="white", ec="k", lw=lw, hatch=hatch))


def arc(r, a0, a1, n=120):
    a = np.radians(np.linspace(a0, a1, n))
    return np.c_[r * np.cos(a), r * np.sin(a)]


SET_HATCH = ("////////", "xxxx", "........")          # vitamin cup, powder cup, cap


def draw_set(v, P, u=0.0, z=0.0, lw=0.35 * PT):
    for m, h in zip(P["set"], SET_HATCH):
        hatched(v, section(m.translate((0, u, z))), h, lw)


def lid_outline(v, back):
    """Lid from above, window towards angle `back` (degrees)."""
    h = g.WIN_W / 2
    a = np.degrees(np.arcsin(h / g.R_OUT))
    e = np.sqrt(g.R_OUT ** 2 - h ** 2)
    c = g.WIN_RI + h
    th = np.radians(np.linspace(90, 270, 60))
    slot = np.r_[[(e, h)], np.c_[c + h * np.cos(th), h * np.sin(th)], [(e, -h)]]
    R = np.radians(back)
    M = np.array([[np.cos(R), np.sin(R)], [-np.sin(R), np.cos(R)]])
    v.line(slot @ M)
    v.line(arc(g.R_OUT, back + a, back + 360 - a))
    return M


def balloon(ax, tip, at, n):
    tip, at = np.array(tip, float), np.array(at, float)
    d = tip - at; d /= np.linalg.norm(d)
    s = at + d * 3.6
    ax.plot([s[0], tip[0]], [s[1], tip[1]], color="k", lw=THIN)
    ax.add_patch(Circle(tip, 0.7, fc="k"))
    ax.add_patch(Circle(at, 3.6, fc="white", ec="k", lw=THIN))
    ax.text(*at, str(n), fontsize=8, family=FONT, ha="center", va="center", weight="bold")


def save(fig, pdf, n):
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, f"G06_Weekly_Dial_Box_Drawing_EN_Sheet{n}.png"), dpi=200)
    plt.close(fig)


# ================================================================ sheet 1, assembly
def sheet1(pdf, P):
    fig, ax = new_sheet()
    title_block(ax, 1, 2, "WEEKLY DIAL BOX, ASSEMBLY", "1:1  (views 1:2)", f"≈{P['mass']['total']:.0f} g")

    # section A-A, 1:1
    v = View(ax, 134, 184, 1.0)
    ztop = g.KNOB_Z + g.KNOB_H
    hatched(v, section(P["base"]), "////")
    for y in (-g.R_CUPS, g.R_CUPS):
        draw_set(v, P, y, g.FLOOR)
    hatched(v, section(P["lid"]), "\\\\\\\\")
    hatched(v, section(g.knob_at(g.KNOB_Z, P["knob"])), "....")
    v.line([(0, -4), (0, ztop + 4)], THIN, "center")
    for s in (-1, 1):
        v.line([(s * g.R_CUPS, -3), (s * g.R_CUPS, g.Z_LID_TOP + 4)], THIN, "center")
    R = g.R_OUT
    dim(ax, v.p(R, 0), v.p(R, g.Z_LID_TOP), 7, f"{g.Z_LID_TOP:.1f}", side=-1)
    dim(ax, v.p(R, 0), v.p(R, ztop), 15, f"{ztop:.1f}", side=-1,
        ext_from=(v.p(R + 5, 0), v.p(g.KNOB_R, ztop)))
    dim(ax, v.p(-R, 0), v.p(-R, g.BASE_H), 7, f"{g.BASE_H:.1f}", side=1)
    dim(ax, v.p(-g.R_CUPS, 0), v.p(g.R_CUPS, 0), 6, f"Ø{2*g.R_CUPS:.0f} (cup circle)", side=-1)
    dim(ax, v.p(-R, 0), v.p(R, 0), 12, f"Ø{2*R:.0f}  (Ø185.6 over labels and grip ribs)", side=-1)
    view_title(ax, 82, 277, "SECTION A-A", "1:1, funnel screwed in, window at the front (left)")

    # top view, 1:2, window to the left
    v = View(ax, 76, 113, 0.5)
    M = lid_outline(v, 180)
    rm = g.KNOB_R - g.FUNNEL_WALL
    v.circle(0, 0, g.KNOB_R); v.circle(0, 0, rm, 0.35 * PT); v.circle(0, 0, g.SPOUT_BORE / 2, 0.35 * PT)
    v.circle(-g.R_CUPS, 0, g.CUP_D / 2, 0.35 * PT); v.circle(-g.R_CUPS, 0, g.CUP_D / 2 - 0.8, THIN)
    for i in range(1, g.N):
        q = np.radians(180 + i * g.STEP)
        v.circle(g.R_CUPS * np.cos(q), g.R_CUPS * np.sin(q), g.CUP_D / 2, 0.2 * PT, "hidden")
    v.line([(-30, -5), (-38, 0), (-30, 5), (-30, -5)], THIN)
    v.line([(-R - 14, 0), (R + 14, 0)], THIN, "center"); v.line([(0, -R - 6), (0, R + 6)], THIN, "center")
    for s in (-1, 1):
        x, y = v.p(s * (R + 14), 0)
        ax.plot([x - 2.5, x + 2.5], [y, y], color="k", lw=1.0 * PT, solid_capstyle="butt")
        arrow(ax, (x, y + 7), (0, 1)); ax.plot([x, x], [y, y + 5], color="k", lw=THIN)
        ax.text(x, y + 8, "A", fontsize=9, weight="bold", ha="center", va="bottom", family=FONT)
    leader(ax, v.p(-80, 16), (24, 156), "window 33 wide", ha="left")
    view_title(ax, 76, 60, "TOP VIEW", "1:2")

    # front view, 1:2
    v = View(ax, 186, 92, 0.5)
    zs = g.BASE_H + g.SKIRT_GAP
    v.poly([(-R, 0), (R, 0), (R, g.BASE_H), (-R, g.BASE_H)])
    h = g.WIN_W / 2
    rim = g.Z_RIM - g.CAP_H
    for s in (-1, 1):
        v.poly([(s * R, zs), (s * h, zs), (s * h, g.Z_LID_TOP), (s * R, g.Z_LID_TOP)])
    v.poly([(-g.CUP_D / 2, g.BASE_H), (g.CUP_D / 2, g.BASE_H), (g.CUP_D / 2, g.Z_RIM), (-g.CUP_D / 2, g.Z_RIM)], 0.35 * PT)
    v.line([(-g.CUP_D / 2, rim), (g.CUP_D / 2, rim)], 0.35 * PT)
    t = np.tan(np.radians(g.FUNNEL_SLOPE))
    ro, rk, sr = g.SPOUT_BORE / 2 + g.FUNNEL_WALL, g.KNOB_R, g.SHOULDER_R
    zi, zo = 1 + (rk - ro) * t, 1 + (sr - ro) * t
    v.poly([(q * x, g.KNOB_Z + z) for q, pts in ((1, [(sr, 0), (sr, zo), (rk, zi), (rk, g.KNOB_H)]),
            (-1, [(rk, g.KNOB_H), (rk, zi), (sr, zo), (sr, 0)])) for x, z in pts])
    for q in (-1, 1):
        v.line([(q * g.COLLAR_R, g.Z_LID_TOP), (q * g.COLLAR_R, g.KNOB_Z)], 0.35 * PT)
    v.line([(-rk, g.KNOB_Z + zi), (rk, g.KNOB_Z + zi)], 0.35 * PT)
    v.line([(-sr, g.KNOB_Z + zo), (sr, g.KNOB_Z + zo)], 0.35 * PT)
    for i in range(g.N):
        ac = g.cup_angle(i)
        if abs(ac + 90) > 60 and abs(ac + 90 - 360) > 60:
            continue
        items = [(g.text_cs(g.DAYS[i // 2], g.TEXT_H), 0, 28), (g.text_cs(g.HALVES[i % 2], g.SUB_H), -6, 16)]
        items += [(g.CrossSection.circle(2.0, 24), d, 16) for d in ([8] if i % 2 == 0 else [6, 12])]
        for cs, dx, z in items:
            for q in cs.to_polygons():
                q = np.vstack([q, q[:1]])
                aa = np.radians(ac) + (q[:, 0] + dx) / R
                v.line(np.c_[R * np.cos(aa), z + q[:, 1]], 0.15 * PT)
    leader(ax, v.p(12, 28), (206, 82), "raised 0.8, 14 labels", ha="left")
    view_title(ax, 186, 142, "FRONT VIEW", "1:2")

    # exploded picture and parts list
    img = plt.imread(os.path.join(HERE, "..", "images", "G06_exploded.png"))[..., :3]
    ys, xs = np.where(img.min(2) < 0.98)
    img = img[ys.min():ys.max(), xs.min():xs.max()]
    H = 146.0; W = H * img.shape[1] / img.shape[0]
    x0, y0 = 322 - W / 2, 126
    ax.imshow(img, extent=(x0, x0 + W, y0, y0 + H), zorder=0, interpolation="lanczos")
    ax.set_xlim(0, A3[0]); ax.set_ylim(0, A3[1])
    q = lambda fx, fy: (x0 + W * fx, y0 + H * fy)
    balloon(ax, q(.60, .96), (392, 268), 3)
    balloon(ax, q(.86, .80), (400, 246), 2)
    balloon(ax, q(.92, .565), (403, 222), 6)
    balloon(ax, q(.92, .485), (403, 204), 4)
    balloon(ax, q(.87, .357), (403, 180), 5)
    balloon(ax, q(.93, .20), (403, 146), 1)
    ax.text(322, 276, "EXPLODED VIEW", fontsize=VIEW_FS, family=FONT, weight="bold", ha="center")
    ax.text(322, 274.8, "NOT TO SCALE", fontsize=6.5, family=FONT, ha="center", va="top")
    M = P["mass"]
    table(ax, 240, 113, [12, 44, 12, 32, 60],
          [["NO.", "PART", "QTY", "SOLID MASS", "FILE"],
           ["1", "Base", "1", f"{M['base']:.0f} g", "G06_Base.stl"],
           ["2", "Lid", "1", f"{M['lid']:.0f} g", "G06_Lid.stl"],
           ["3", "Funnel knob", "1", f"{M['knob']:.0f} g", "G06_Funnel_Knob.stl"],
           ["4", "Powder cup", "14", f"{M['set'][1]:.1f} g each", "G06_Powder_Cups_Plate_x14.stl"],
           ["5", "Vitamin cup", "14", f"{M['set'][0]:.1f} g each", "G06_Vitamin_Cups_Plate_x14.stl"],
           ["6", "Cap", "14", f"{M['set'][2]:.1f} g each", "G06_Caps_Plate_x14.stl"]], title="PARTS LIST")
    notes(ax, 25, 50, [
        "1.  Screw the funnel in until it stops on the base. The lid can still turn and lift 3.2 mm.",
        "2.  Turn the lid. It climbs the teeth (2.4 mm) and drops into the next of 14 positions, 25.71° apart.",
        "3.  Unscrew the funnel (two turns) to lift the lid off and refill the box.",
        "4.  One raised dot marks AM and two mark PM, so the position can be read by touch.",
        "5.  Parts 4, 5 and 6 screw together. Lifting the set out brings powder and vitamins at once.",
        "6.  The funnel also pours the powder into a bottle. Its collar rests on the bottle neck.",
        "7.  All parts print without supports in the orientation of the STL files.",
    ])
    save(fig, pdf, 1)


# ================================================================ sheet 2, parts
def sheet2(pdf, P):
    fig, ax = new_sheet()
    title_block(ax, 2, 2, "WEEKLY DIAL BOX, PARTS", "AS SHOWN", "see parts list")
    R = g.R_OUT

    # base, top view 1:2
    v = View(ax, 80, 217, 0.5)
    v.circle(0, 0, R); v.circle(0, 0, R - g.WALL)
    for i in range(g.N):
        x, y = g.polar(g.R_CUPS, g.cup_angle(i))
        v.circle(x, y, g.CUP_D / 2 + g.CLEARANCE_SLIDE, 0.35 * PT)
        b = g.cup_angle(i)
        for s in (-1, 1):                                      # tooth tips
            e = [(r * np.cos(np.radians(b) + s * (np.pi * r / 2 / g.N - .05 - g.TOOTH_H / 2) / r),
                  r * np.sin(np.radians(b) + s * (np.pi * r / 2 / g.N - .05 - g.TOOTH_H / 2) / r))
                 for r in (g.TOOTH_RI, g.TOOTH_RO)]
            v.line(e, THIN)
    v.circle(0, 0, g.TOOTH_RO, 0.35 * PT); v.circle(0, 0, g.TOOTH_RI, 0.35 * PT); v.circle(0, 0, g.TOWER_R, 0.35 * PT)
    v.circle(0, 0, g.TH_D / 2 + g.CLEARANCE_THREAD)
    v.circle(0, 0, g.R_CUPS, THIN, "hidden")
    v.line([(-R - 5, 0), (R + 5, 0)], THIN, "center"); v.line([(0, -R - 5), (0, R + 5)], THIN, "center")
    x, y = g.polar(g.R_CUPS + 11, g.cup_angle(3)), 0
    leader(ax, v.p(x[0], x[1]), (128, 188), f"14× Ø{g.CUP_D + 2 * g.CLEARANCE_SLIDE:.1f},\n{g.POCKET_H:.0f} high", ha="left")
    x = g.polar(g.TOOTH_RO, 40)
    leader(ax, v.p(*x), (128, 251), "14 teeth, Ø52 to Ø64\nsee DETAIL B", ha="left")
    x = g.polar(g.TH_D / 2, 100)
    leader(ax, v.p(*x), (36, 263), f"thread D{g.TH_D + 2 * g.CLEARANCE_THREAD:.0f}, {g.SOCKET:.0f} deep", ha="left")
    dim(ax, v.p(-R, 0), v.p(R, 0), 52, f"Ø{2*R:.0f}", side=-1, ext_from=(v.p(-R, -4), v.p(R, -4)))
    view_title(ax, 92, 274, "1  BASE, TOP VIEW", "1:2")

    # lid, underside 1:2
    v = View(ax, 228, 217, 0.5)
    M = lid_outline(v, -90)
    a = np.degrees(np.arcsin(g.WIN_W / 2 / (R - g.SKIRT_WALL)))
    v.line(arc(R - g.SKIRT_WALL, -90 + a, 270 - a), 0.35 * PT)
    v.circle(0, 0, g.COLLAR_R + g.CLEARANCE_ROTATE)
    for i in range(g.N):
        b = np.radians(g.cup_angle(i) + g.STEP / 2)
        for hw, lw in ((-g.TOOTH_H / 2, THIN), (g.TOOTH_H / 2, 0.35 * PT)):
            pts = []
            for r, ss in ((g.TOOTH_RI, (-1, 1)), (g.TOOTH_RO, (1, -1))):
                w = np.pi * r / 2 / g.N - g.TOOTH_SIDE + hw
                pts += [(r * np.cos(b + s * w / r), r * np.sin(b + s * w / r)) for s in ss]
            v.poly(pts, lw)
    v.line([(-R - 5, 0), (R + 5, 0)], THIN, "center"); v.line([(0, -R - 5), (0, R + 5)], THIN, "center")
    y = -np.sqrt(R ** 2 - (g.WIN_W / 2) ** 2)
    dim(ax, v.p(-g.WIN_W / 2, y), v.p(g.WIN_W / 2, y), 7, f"{g.WIN_W:.0f}", side=-1)
    dim(ax, v.p(0, 0), v.p(0, -g.WIN_RI), 56, f"{g.WIN_RI:.0f}", side=-1,
        ext_from=(v.p(R + 4, 0), v.p(4, -g.WIN_RI)))
    leader(ax, v.p(*g.polar(g.TH_D / 2 + .3, 110)), (184, 263), f"Ø{2 * (g.COLLAR_R + g.CLEARANCE_ROTATE):.1f} through", ha="left")
    leader(ax, v.p(*g.polar(R - .9, 40)), (273, 254), f"skirt 1.8,\n{g.Z_RIM - g.BASE_H - g.SKIRT_GAP:.1f} deep", ha="left")
    view_title(ax, 240, 274, "2  LID, UNDERSIDE", "1:2")

    # one set, section 1:1
    v = View(ax, 350, 209, 1.0)
    draw_set(v, P)
    v.line([(0, -4), (0, g.SET_H + 4)], THIN, "center")
    w, zr = g.CUP_D / 2, g.SET_H - g.CAP_H
    dim(ax, v.p(-w, 0), v.p(w, 0), 7, f"Ø{g.CUP_D:.1f}", side=-1)
    dim(ax, v.p(w, 0), v.p(w, g.VIT_H), 8, f"{g.VIT_H:.1f}", side=-1)
    dim(ax, v.p(w, g.VIT_H), v.p(w, zr), 8, f"{g.POWDER_BODY:.1f}", side=-1)
    dim(ax, v.p(w, 0), v.p(w, g.SET_H), 17, f"{g.SET_H:.1f}", side=-1)
    dim(ax, v.p(-w, g.CUP_FLOOR), v.p(-w, g.CUP_FLOOR + g.VIT_DEPTH), 8, f"{g.VIT_DEPTH:.0f} free", side=1)
    ax.text(*v.p(0, 35), "POWDER\n" + f"{P['ml']:.0f} ml", fontsize=6.5, family=FONT, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=1))
    for n, z in ((6, g.SET_H - 2), (4, 32), (5, 17)):
        balloon(ax, v.p(-w + 0.6, z), v.p(-w - 21, z + 1), n)
    ax.add_patch(Circle(v.p(-w + 1.5, g.VIT_H - 3.5), 6, fill=False, lw=THIN))
    ax.text(*v.p(-w - 6.5, g.VIT_H + 1.5), "C", fontsize=8.5, weight="bold", family=FONT)
    view_title(ax, 350, 275, "4, 5, 6  ONE SET, SECTION", "1:1")

    # detail C, joint 4:1
    s = 4.0
    v = View(ax, 210 + (g.CUP_D / 2 + 1.0) * s, 62 - (g.VIT_H - 9.5) * s, s)
    draw_set(v, P, lw=THICK * 0.7)
    box = Rectangle((210, 62), 34, 48, fill=False, lw=THIN, transform=ax.transData)
    ax.add_patch(box)
    for p in ax.patches[-4:-1]:
        p.set_clip_path(box)
    leader(ax, v.p(-g.J_R + 0.4, g.VIT_H - 4.1), (254, 100), "Ø28, pitch 3, lead 6, two starts,\n45° flanks, right hand")
    leader(ax, v.p(-g.J_RIM + 0.9, g.VIT_H - 0.9), (254, 84), "45° cone seat closes the joint")
    leader(ax, v.p(-g.J_BORE + 1.2, g.VIT_H - 5.0), (254, 70), "same joint for cap and vitamin cup")
    view_title(ax, 227, 114, "DETAIL C", "4:1")

    # vitamin cup from above, 1:1
    v = View(ax, 368, 82, 1.0)
    v.circle(0, 0, g.CUP_D / 2); v.circle(0, 0, g.J_R - g.J_DEPTH, 0.35 * PT)
    h, q = g.VIT_WALL / 2, np.sqrt((g.J_R - g.J_DEPTH) ** 2 - (g.VIT_WALL / 2) ** 2)
    c45 = np.cos(np.pi / 4)
    T45 = np.array([[c45, c45], [-c45, c45]])
    for k in range(4):
        a = k * np.pi / 2
        K = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        v.line(np.array([(q, h), (h, h), (h, q)]) @ T45 @ K, 0.35 * PT)
    v.cross(0, 0, g.CUP_D / 2)
    leader(ax, v.p(-7.5, 7.5), (336, 100), f"cross {g.VIT_WALL:.1f} thick", ha="left")
    dim(ax, v.p(-g.J_R + g.J_DEPTH, 0), v.p(g.J_R - g.J_DEPTH, 0), 20, f"Ø{2*(g.J_R-g.J_DEPTH):.1f} mouth", side=-1)
    view_title(ax, 368, 111, "5  VITAMIN CUP, 4 POCKETS", "1:1, top view")

    # funnel knob, section 1:1
    v = View(ax, 350, 151, 1.0)
    hatched(v, section(P["knob"]), "....")
    rm = g.KNOB_R - g.FUNNEL_WALL
    v.line([(-rm, g.KNOB_H), (rm, g.KNOB_H)], 0.35 * PT)
    v.line([(0, -g.SPOUT_L - 3), (0, g.KNOB_H + 3)], THIN, "center")
    w, L = g.KNOB_R, g.SPOUT_L
    dim(ax, v.p(w, 0), v.p(w, g.KNOB_H), 7, f"{g.KNOB_H:.0f}", side=-1, ext_from=(v.p(g.SHOULDER_R, 0), v.p(w, g.KNOB_H)))
    C = g.COLLAR_H
    dim(ax, v.p(w, -C), v.p(w, 0), 7, f"{C:.1f}", side=-1, ext_from=(v.p(g.COLLAR_R, -C), v.p(g.SHOULDER_R, 0)))
    dim(ax, v.p(w, -L), v.p(w, -C), 15, f"{L - C:.0f}", side=-1, ext_from=(v.p(g.TH_D / 2, -L), v.p(g.COLLAR_R, -C)))
    dim(ax, v.p(-g.SPOUT_BORE / 2, -L), v.p(g.SPOUT_BORE / 2, -L), 6, f"Ø{g.SPOUT_BORE:.1f} bore", side=-1)
    ax.text(*v.p(0, 14), f"Ø{2 * rm:.1f} mouth\nØ{2 * w:.1f} outside", fontsize=6.5, family=FONT, ha="center",
            va="center", bbox=dict(fc="white", ec="none", pad=1))
    leader(ax, v.p(-g.TH_D / 2, -12), (322, 130), f"D{g.TH_D:.1f}, pitch 3,\ntwo starts", ha="right")
    leader(ax, v.p(-g.COLLAR_R, -3), (322, 145), f"collar Ø{2 * g.COLLAR_R:.0f}", ha="right")
    leader(ax, v.p(-g.SHOULDER_R, 3), (322, 158), f"Ø{2 * g.SHOULDER_R:.0f}", ha="right")
    view_title(ax, 350, 182, "3  FUNNEL KNOB, SECTION", "1:1")

    # detail B, teeth unrolled at the mean radius, 4:1
    r = (g.TOOTH_RI + g.TOOTH_RO) / 2
    p = 2 * np.pi * r / g.N
    q0 = p / 4 - g.TOOTH_SIDE
    T, s = g.TOOTH_H, 4.0
    v = View(ax, 108, 100, s)
    top = g.Z_RIM - g.SEAT_GAP                                 # tips of the base teeth
    U = 1.35 * p

    def profile(first, tip, root):
        pts = []
        for k in range(-3, 4):
            c = (k + first) * p
            pts += [(c - q0 - T / 2, root), (c - q0 + T / 2, tip), (c + q0 - T / 2, tip), (c + q0 + T / 2, root)]
        pts = np.array(pts)
        u = np.unique(np.r_[pts[:, 0], -U, U]); u = u[(u >= -U) & (u <= U)]
        return np.c_[u, np.interp(u, pts[:, 0], pts[:, 1])]
    lo = profile(0, top, top - T) - [0, top]
    hi = profile(.5, g.Z_RIM - T, g.Z_RIM) - [0, top]
    hatched(v, [np.r_[[(-U, -T - 2.5)], lo, [(U, -T - 2.5)]]], "////", THICK)
    hatched(v, [np.r_[[(U, g.SEAT_GAP + g.LID_T)], hi[::-1], [(-U, g.SEAT_GAP + g.LID_T)]]], "\\\\\\\\", THICK)
    dim(ax, v.p(U, -T), v.p(U, 0), 6, f"{T:.1f}", side=-1, ext_from=(v.p(U, -T), v.p(q0 - T / 2, 0)))
    dim(ax, v.p(-U, g.SEAT_GAP), v.p(-U, g.SEAT_GAP + g.LID_T), 6, f"{g.LID_T:.1f}", side=1)
    dim(ax, v.p(0, -T - 2.5), v.p(p, -T - 2.5), 6, f"{p:.2f} at Ø58  (25.71°)", side=-1)
    ax.text(*v.p(0, -T - .6), "BASE", fontsize=8, family=FONT, weight="bold", ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=1))
    ax.text(*v.p(-p / 2, 1.3), "LID", fontsize=8, family=FONT, weight="bold", ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=1))
    leader(ax, v.p(0, g.SEAT_GAP / 2), (104, 126), "0.2 gap, tips never touch", ha="left")
    leader(ax, v.p(p - q0, -T / 2 + .1), (154, 126), "45° flanks", ha="left")
    view_title(ax, 108, 137, "DETAIL B, TEETH UNROLLED, LID CLOSED", "4:1")

    table(ax, 184, 152, [52, 24, 34],
          [["FIT", "GAP (radial)", "SETTING"],
           ["Cup in pocket", f"{g.CLEARANCE_SLIDE:.2f}", "CLEARANCE_SLIDE"],
           ["Lid bore on funnel collar", f"{g.CLEARANCE_ROTATE:.2f}", "CLEARANCE_ROTATE"],
           ["Funnel thread", f"{g.CLEARANCE_THREAD:.2f}", "CLEARANCE_THREAD"],
           ["Cup and cap threads", f"{g.CLEARANCE_JOINT:.2f}", "CLEARANCE_JOINT"]], title="FITS (mm)", fs=6.4, header_fs=6.4)
    notes(ax, 25, 62, [
        "1.  Base and cups print standing. Lid, knob and caps print with the top face on the bed.",
        "2.  0.2 mm layers, 3 walls, 15% infill, 0.4 mm nozzle, Hyper PLA. No supports.",
        "3.  Funnel thread: right hand, 60°, pitch 3, lead 6, two starts. All threads are my own profiles, not ISO metric.",
        "4.  Outer walls: base 1.6, lid skirt 1.8. Base floor 1.6. Lid 2.4.",
        "5.  The cross stops 0.3 below the powder cup, so pockets stay separate when the cup is turned.",
        "6.  Untoleranced dimensions ±0.2.",
    ])
    save(fig, pdf, 2)


def main():
    os.makedirs(OUT, exist_ok=True)
    P = dict(base=g.make_base(), lid=g.make_lid(), knob=g.make_knob(), set=g.make_set())
    kg = lambda m: m.volume() / 1000 * 1.24
    P["mass"] = dict(base=kg(P["base"]), lid=kg(P["lid"]), knob=kg(P["knob"]), set=[kg(m) for m in P["set"]])
    P["mass"]["total"] = kg(P["base"]) + kg(P["lid"]) + kg(P["knob"]) + 14 * sum(P["mass"]["set"])
    P["ml"] = g.powder_ml()
    with PdfPages(os.path.join(OUT, "G06_Weekly_Dial_Box_Drawing_EN.pdf")) as pdf:
        sheet1(pdf, P)
        sheet2(pdf, P)
        d = pdf.infodict()
        d["Title"] = "G06 Weekly Dial Box, Technical Drawing"
        d["Author"] = "Hoppnes"


if __name__ == "__main__":
    main()
