"""G00 - A3 paper tube: technical drawing (A3 sheet). Usage: python draw_drawing.py"""
import os
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle, FancyBboxPatch
from matplotlib.collections import PolyCollection
import manifold3d as m3
import build_model as B

DRAW_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")

p = B.P
plt.rcParams.update({"font.family": "DejaVu Sans", "hatch.linewidth": 0.25, "font.size": 6.5})
LW_THICK, LW_THIN = 0.7, 0.3

body = B.build_body(); cap = B.build_cap()
VOL = (body.volume() + cap.volume()) / 1000
ZT = p["Z_COLLAR_TOP"]

fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297)
ax.set_aspect("equal"); ax.axis("off")

# ---------- border ----------
ax.add_patch(Rectangle((20, 10), 390, 277, fill=False, lw=1.0))


def section_polys(man):
    cs = man.rotate((90, 0, 0)).slice(0.0)
    return [np.c_[c[:, 0], -c[:, 1]] for c in cs.to_polygons()]


def draw_section(polys, cx, by, s, hatch="////", fc="white"):
    verts, codes = [], []
    for c in polys:
        pts = np.c_[cx + c[:, 0] * s, by + c[:, 1] * s]
        verts += list(pts) + [pts[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc=fc, ec="k", lw=LW_THICK * 0.8, hatch=hatch))


def centerline(x, y1, y2):
    ax.plot([x, x], [y1, y2], color="k", lw=LW_THIN, ls=(0, (12, 3, 2, 3)))


def arrow(p1, p2):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle="<|-|>", lw=LW_THIN, color="k",
                                                      mutation_scale=5, shrinkA=0, shrinkB=0))


def vdim(x, y1, y2, txt, ext=None, side=-1, fs=6.5):
    """dikey olcu. ext: (x1, x2) olcu cizgisinin uzatma kaynaklari"""
    if ext:
        for xe, ye in zip(ext, (y1, y2)):
            ax.plot([xe, x + side * -1.5 * -1], [ye, ye], lw=LW_THIN, color="k") if False else \
                ax.plot([xe, x - 1.5 * side], [ye, ye], lw=LW_THIN, color="k")
    arrow((x, y1), (x, y2))
    ax.text(x + side * 1.2, (y1 + y2) / 2, txt, rotation=90, ha="center", va="center", fontsize=fs,
            bbox=dict(fc="white", ec="none", pad=0.4))


def hdim(y, x1, x2, txt, ext=None, side=1, fs=6.5, tx=None):
    if ext:
        for xe, ye in zip((x1, x2), ext):
            ax.plot([xe, xe], [ye, y + 1.5 * side], lw=LW_THIN, color="k")
    arrow((x1, y), (x2, y))
    ax.text(tx if tx is not None else (x1 + x2) / 2, y + side * 1.4, txt, ha="center", va="center",
            fontsize=fs, bbox=dict(fc="white", ec="none", pad=0.4))


def label(x, y, title, scale):
    ax.text(x, y, title, ha="center", va="top", fontsize=8.5, weight="bold")
    ax.text(x, y - 4, scale, ha="center", va="top", fontsize=6.5)


S = 0.5     # 1:2
BY = 42     # base line

# ======= 1) ASSEMBLY FRONT VIEW =======
cx1 = 62
R, RB, RJ, NR, RI = p["R_IN"], p["R_BODY"], p["R_JOINT"], p["NECK_ROOT"], p["R_IN"]
zc0 = B.Z_CHAMF_BOT
H_TOT = ZT + p["H_CAP"]
outline = [(RB - 0.6, 0), (RB, 0.6), (RB, zc0), (RJ, zc0 + RJ - RB), (RJ, ZT - 0.5), (RJ - 0.5, ZT),
           (RJ - 0.5, ZT), (RJ, ZT + 0.5), (RJ, ZT + p["SKIRT"]), (RB, ZT + p["SKIRT"] + RJ - RB),
           (RB, H_TOT - 0.8), (RB - 0.8, H_TOT)]
o = np.array(outline)
full = np.vstack([np.c_[o[:, 0], o[:, 1]], np.c_[-o[::-1, 0], o[::-1, 1]]])
ax.add_patch(plt.Polygon(np.c_[cx1 + full[:, 0] * S, BY + full[:, 1] * S], closed=True, fc="#f4f4f4",
                         ec="k", lw=LW_THICK))
for (r, z) in outline:
    if 0 < z < H_TOT:
        ax.plot([cx1 - r * S, cx1 + r * S], [BY + z * S] * 2, color="k", lw=LW_THIN)
# hidden neck / thread lines
for xr in (NR, NR + p["TH_DEPTH"]):
    for sg in (-1, 1):
        ax.plot([cx1 + sg * xr * S] * 2, [BY + ZT * S, BY + p["H_BODY"] * S], color="k", lw=LW_THIN, ls=(0, (3, 1.5)))
ax.plot([cx1 - NR * S, cx1 + NR * S], [BY + p["H_BODY"] * S] * 2, color="k", lw=LW_THIN, ls=(0, (3, 1.5)))
# grip grooves
for k in range(p["GROOVES"]):
    a = 2 * np.pi * k / p["GROOVES"]
    if np.cos(a) <= 0.05:
        continue
    x = RJ * np.sin(a); w = 1.05 * np.cos(a)
    ax.add_patch(FancyBboxPatch((cx1 + (x - w) * S, BY + (ZT) * S), 2 * w * S, (p["SKIRT"] - 3.5) * S,
                                boxstyle="round,pad=0,rounding_size=0.3", fc="#dcdcdc", ec="k", lw=0.2))
centerline(cx1, BY - 4, BY + H_TOT * S + 4)
vdim(cx1 - RJ * S - 10, BY, BY + H_TOT * S, f"{H_TOT:.0f}", ext=(cx1 - RB * S, cx1 - RB * S + 0.0001))
vdim(cx1 - RJ * S - 4, BY, BY + ZT * S, f"{ZT:.0f}", ext=(cx1 - RB * S, cx1 - RJ * S))
hdim(BY + (ZT + 12) * S, cx1 - RJ * S, cx1 + RJ * S, "")
ax.text(cx1 + RJ * S + 2, BY + (ZT + 12) * S, f"Ø{2*RJ:.0f}", va="center", fontsize=6.5)
hdim(BY + 100 * S, cx1 - RB * S, cx1 + RB * S, f"Ø{2*RB:.1f}")
label(cx1, BY - 9, "ASSEMBLY, FRONT VIEW", "Scale 1:2")
ax.text(cx1 + RB * S + 2, BY + (ZT + p["SKIRT"] + 30) * S, "TOP CAP", fontsize=6, rotation=90, va="center")
ax.text(cx1 + RB * S + 2, BY + 80 * S, "BOTTOM BODY", fontsize=6, rotation=90, va="center")

# ======= 2) ASSEMBLY SECTION =======
cx2 = 135
cap_asm = cap.translate((0, 0, ZT))
draw_section(section_polys(body), cx2, BY, S, hatch="//////")
draw_section(section_polys(cap_asm), cx2, BY, S, hatch="\\\\\\\\\\\\")
# visible inner edges behind the section plane
for z in (p["FLOOR"], H_TOT - p["FLOOR"]):
    ax.plot([cx2 - RI * S, cx2 + RI * S], [BY + z * S] * 2, color="k", lw=LW_THIN)
ax.plot([cx2 - RI * S, cx2 + RI * S], [BY + p["H_BODY"] * S] * 2, color="k", lw=LW_THIN)
centerline(cx2, BY - 4, BY + H_TOT * S + 4)
# paper roll
ax.add_patch(Rectangle((cx2 - (RI - 2) * S, BY + (p["FLOOR"] + 2) * S), 2 * (RI - 2) * S, 297 * S, fc="#fff3c4", ec="#c9a227",
                       lw=0.4, ls="--", zorder=0.5, alpha=0.9))
ax.text(cx2, BY + 150 * S, "A3 roll\n297 mm", ha="center", va="center", fontsize=6, color="#8a6d00")
vdim(cx2 + RJ * S + 6, BY + p["FLOOR"] * S, BY + (H_TOT - p["FLOOR"]) * S, f"Inner length {H_TOT-2*p['FLOOR']:.1f}",
     ext=(cx2 + RI * S, cx2 + RI * S), side=1)
hdim(BY + 60 * S, cx2 - RI * S, cx2 + RI * S, f"Ø{2*RI:.0f}")
label(cx2, BY - 9, "ASSEMBLY, SECTION A-A", "Scale 1:2")
ax.add_patch(plt.Circle((cx2 + (RJ - 2) * S, BY + (ZT + 8) * S), 8, fill=False, lw=LW_THIN, ls="--"))
ax.text(cx2 + (RJ - 2) * S + 6, BY + (ZT + 8) * S + 8, "B", fontsize=8, weight="bold")

# ======= 3) BOTTOM BODY SECTION =======
cx3 = 205
draw_section(section_polys(body), cx3, BY, S, hatch="//////")
for z in (p["FLOOR"], p["H_BODY"]):
    ax.plot([cx3 - RI * S, cx3 + RI * S], [BY + z * S] * 2, color="k", lw=LW_THIN)
centerline(cx3, BY - 4, BY + p["H_BODY"] * S + 4)
L = cx3 - RJ * S
vdim(L - 12, BY, BY + p["H_BODY"] * S, f"{p['H_BODY']:.0f}", ext=(cx3 - RB * S, cx3 - NR * S))
vdim(L - 5, BY, BY + ZT * S, f"{ZT:.0f}", ext=(cx3 - RB * S, cx3 - RJ * S))
vdim(cx3 + RJ * S + 5, BY + ZT * S, BY + p["H_BODY"] * S, f"{B.NECK_LEN:.0f}", ext=(cx3 + RJ * S, cx3 + NR * S), side=1)
vdim(cx3 + RJ * S + 5, BY + zc0 * S, BY + ZT * S, f"{ZT-zc0:.1f}", ext=(cx3 + RB * S, cx3 + RJ * S), side=1)
hdim(BY - 3.5, cx3 - RB * S, cx3 + RB * S, f"Ø{2*RB:.1f}", ext=(BY, BY), side=-1)
hdim(BY + 40 * S, cx3 - RI * S, cx3 + RI * S, f"Ø{2*RI:.0f}")
ax.annotate(f"Floor {p['FLOOR']}", xy=(cx3 + 8 * S, BY + 1.2 * S), xytext=(cx3 + RJ * S + 3, BY + 14 * S),
            fontsize=6, arrowprops=dict(arrowstyle="-|>", lw=LW_THIN, mutation_scale=5))
ax.annotate(f"External thread Tr Ø{2*(NR+p['TH_DEPTH']):.1f}×{p['PITCH']:.0f}\nright-hand, single-start, ~{(B.NECK_LEN-1)/p['PITCH']:.0f} turns", xy=(cx3 + (NR + 1.0) * S, BY + (ZT + 9) * S),
            xytext=(cx3 + 10, BY + p["H_BODY"] * S + 9), fontsize=6,
            arrowprops=dict(arrowstyle="-|>", lw=LW_THIN, mutation_scale=5))
ax.annotate("45° chamfer", xy=(cx3 - (RB + 2) * S, BY + (zc0 + 2) * S), xytext=(L - 22, BY + (zc0 - 25) * S), fontsize=6,
            arrowprops=dict(arrowstyle="-|>", lw=LW_THIN, mutation_scale=5))
label(cx3, BY - 9, "PART 1: BOTTOM BODY (section)", "Scale 1:2, print upright with the base on the bed")

# ======= 4) TOP CAP SECTION =======
cx4 = 272; by4 = 152
draw_section(section_polys(cap), cx4, by4, S, hatch="\\\\\\\\\\\\")
ax.plot([cx4 - RI * S, cx4 + RI * S], [by4 + (p["H_CAP"] - p["FLOOR"]) * S] * 2, color="k", lw=LW_THIN)
centerline(cx4, by4 - 4, by4 + p["H_CAP"] * S + 4)
vdim(cx4 - RJ * S - 10, by4, by4 + p["H_CAP"] * S, f"{p['H_CAP']:.0f}", ext=(cx4 - RJ * S, cx4 - RB * S))
vdim(cx4 - RJ * S - 4, by4, by4 + p["SKIRT"] * S, f"{p['SKIRT']:.0f}", ext=(cx4 - RJ * S, cx4 - RJ * S))
vdim(cx4 + RJ * S + 5, by4, by4 + (B.NECK_LEN + 1.5) * S, f"{B.NECK_LEN+1.5:.1f}", ext=(cx4 + RJ * S, cx4 + RI * S), side=1)
hdim(by4 - 3.5, cx4 - RJ * S, cx4 + RJ * S, f"Ø{2*RJ:.0f}", ext=(by4, by4), side=-1)
hdim(by4 + (p["H_CAP"] + 4) * S, cx4 - RB * S, cx4 + RB * S, f"Ø{2*RB:.1f}", ext=(by4 + p["H_CAP"] * S, by4 + p["H_CAP"] * S))
hdim(by4 + 70 * S, cx4 - RI * S, cx4 + RI * S, f"Ø{2*RI:.0f}")
ax.annotate(f"Internal thread Ø{2*(NR+p['CLR']+p['TH_DEPTH']):.1f}/Ø{2*(NR+p['CLR']):.1f}×{p['PITCH']:.0f}\n{p['GROOVES']} grip grooves R{p['GROOVE_R']}",
            xy=(cx4 + (NR + 1) * S, by4 + 8 * S), xytext=(cx4 + RJ * S + 2, by4 + 38 * S), fontsize=6,
            arrowprops=dict(arrowstyle="-|>", lw=LW_THIN, mutation_scale=5))
label(cx4, by4 - 9, "PART 2: TOP CAP (section)", "Scale 1:2, print upside down with the closed end on the bed")

# ======= 5) DETAIL B - thread profile 5:1 =======
DS = 5.0
dx0, dy0 = 324, 165        # detail window lower-left
z_lo, z_hi = ZT + 2.0, ZT + 12.0
r_lo, r_hi = RI - 1.0, RJ + 1.0
win = np.array([[r_lo, z_lo], [r_hi, z_lo], [r_hi, z_hi], [r_lo, z_hi]])
clipbox = Rectangle((dx0, dy0), (r_hi - r_lo) * DS, (z_hi - z_lo) * DS, transform=ax.transData)


def draw_detail(polys, hatch):
    verts, codes = [], []
    for c in polys:
        pts = np.c_[dx0 + (c[:, 0] - r_lo) * DS, dy0 + (c[:, 1] - z_lo) * DS]
        verts += list(pts) + [pts[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    pp = PathPatch(Path(verts, codes), fc="white", ec="k", lw=0.6, hatch=hatch)
    ax.add_patch(pp); pp.set_clip_path(clipbox)


draw_detail(section_polys(body), "//////")
draw_detail(section_polys(cap_asm), "\\\\\\\\\\\\")
ax.add_patch(Rectangle((dx0, dy0), (r_hi - r_lo) * DS, (z_hi - z_lo) * DS, fill=False, lw=LW_THIN, ls="--"))
X = lambda r: dx0 + (r - r_lo) * DS
Y = lambda z: dy0 + (z - z_lo) * DS
# pitch dimension: body thread crests (right section, theta=0)
# u = z/P mod 1 -> crest at u in [0.5, 0.625]
z_crest = [z for z in np.arange(z_lo, z_hi, 0.001) if 0.5 <= (z / p["PITCH"]) % 1 < 0.501]
zc = z_crest[0] + 0.25
ax.plot([X(NR + p["TH_DEPTH"]), X(r_hi) + 3], [Y(zc)] * 2, lw=LW_THIN, color="k")
ax.plot([X(NR + p["TH_DEPTH"]), X(r_hi) + 3], [Y(zc + 4)] * 2, lw=LW_THIN, color="k")
arrow((X(r_hi) + 2, Y(zc)), (X(r_hi) + 2, Y(zc + 4)))
ax.text(X(r_hi) + 3.5, Y(zc + 2), "P = 4", rotation=90, va="center", fontsize=6.5)
yy = Y(z_hi) + 3
for r in (NR, NR + p["TH_DEPTH"]):
    ax.plot([X(r)] * 2, [Y(z_hi), yy + 1.5], lw=LW_THIN, color="k")
arrow((X(NR), yy), (X(NR + p["TH_DEPTH"]), yy))
ax.text(X(NR + p["TH_DEPTH"] / 2), yy + 2.2, f"{p['TH_DEPTH']}", ha="center", fontsize=6.5)
ax.text(X(r_lo) + 1, Y(z_lo) + 2, "body", fontsize=6, bbox=dict(fc="white", ec="none", pad=0.3))
ax.text(X(r_hi) - 1, Y(z_lo) + 2, "cap", fontsize=6, ha="right", bbox=dict(fc="white", ec="none", pad=0.3))
ax.text(dx0 + (r_hi - r_lo) * DS / 2, dy0 - 3, "DETAIL B: Thread profile (Scale 5:1)", ha="center", va="top",
        fontsize=8, weight="bold")
ax.text(dx0 + (r_hi - r_lo) * DS / 2, dy0 - 7.5,
        f"Trapezoidal profile, flanks ≤45° (no supports needed)\nCrest and root flat 0.5, radial clearance {p['CLR']}",
        ha="center", va="top", fontsize=6)


# ======= 6) Isometric exploded view =======
def render(meshes, ox, oy, sc, az=-35, el=22):
    a, e = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    M = Rx @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]) @ Rz
    polys, cols, depth = [], [], []
    light = np.array([-0.4, 0.6, 0.7]); light /= np.linalg.norm(light)
    for man, base in meshes:
        mm = man.to_mesh()
        V = np.asarray(mm.vert_properties)[:, :3] @ M.T
        F = np.asarray(mm.tri_verts)
        T = V[F]
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        nn = np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; n = n / nn
        vis = n[:, 2] > 0
        T, n = T[vis], n[vis]
        sh = 0.35 + 0.65 * np.clip(n @ light, 0, 1)
        polys.append(T[:, :, :2]); depth.append(T[:, :, 2].mean(1))
        cols.append(np.clip(np.array(base)[None, :] * sh[:, None], 0, 1))
    P_ = np.concatenate(polys); C = np.concatenate(cols); D = np.concatenate(depth)
    o_ = np.argsort(D)
    P_ = P_[o_] * sc + np.array([ox, oy]); C = C[o_]
    pc = PolyCollection(P_, facecolors=C, edgecolors=C, linewidths=0.05, rasterized=True)
    ax.add_collection(pc)


B.SEG, B.DZ = 128, 0.2
body_lo, cap_lo = B.build_body(), B.build_cap()
render([(body_lo, (0.30, 0.55, 0.75)), (cap_lo.translate((0, 0, ZT + 45)), (0.95, 0.55, 0.25))],
       386, 100, 0.40)
ax.text(386, 246, "Exploded isometric", ha="center", fontsize=8, weight="bold")

# ======= Notes =======
nx, ny = 236, 124
notes = [
    "NOTES  (0.4 mm nozzle)",
    "1. Material: PLA or PETG (PETG recommended for carrying in a bag).",
    "2. Layer 0.24 to 0.28 mm, 4 walls (1.6 mm solid wall), infill 10%.",
    "3. NO supports. Creality Print, Ender 3 V3 0.4 nozzle speed profile.",
    "4. Z-seam aligned to back or random at thread zone; ironing off.",
    "5. If cap is too tight: XY compensation −0.1 mm or scale cap to 100.5%.",
    f"6. Closing: ~{(B.NECK_LEN-1)/p['PITCH']:.0f} turns clockwise; cap stops when seated on the collar.",
    f"7. Usable inner length {H_TOT-2*p['FLOOR']:.1f} mm > A3 short edge 297 mm.",
    "8. Unspecified chamfers 0.5 × 45°. All dimensions in mm.",
]
for i, t in enumerate(notes):
    ax.text(nx, ny - i * 4.6, t, fontsize=7 if i == 0 else 6.3, weight="bold" if i == 0 else "normal", va="top")

# ======= Title block =======
tx, ty, tw, th = 250, 10, 160, 52
ax.add_patch(Rectangle((tx, ty), tw, th, fill=False, lw=1.0))
rows = [ty + 40, ty + 30, ty + 20, ty + 10]
for y in rows:
    ax.plot([tx, tx + tw], [y, y], lw=LW_THIN, color="k")
ax.plot([tx + 80, tx + 80], [ty, ty + 40], lw=LW_THIN, color="k")
ax.plot([tx + 120, tx + 120], [ty, ty + 40], lw=LW_THIN, color="k")
ax.text(tx + 3, ty + 46, "A3 PAPER CARRYING TUBE WITH SCREW CAP", fontsize=10, weight="bold", va="center")


def cell(x, y, k, v):
    ax.text(x + 2, y + 7.3, k, fontsize=5, color="#555")
    ax.text(x + 2, y + 3, v, fontsize=7, va="center")


cell(tx, ty + 30, "Designed by", "Hoppnes")
cell(tx + 80, ty + 30, "Date", "13.12.2026")
cell(tx + 120, ty + 30, "Scale", "1:2 / 5:1")
cell(tx, ty + 20, "Institution", "Istanbul Beykent Univ., Industrial Design")
cell(tx + 80, ty + 20, "Material", "PLA / PETG")
cell(tx + 120, ty + 20, "Printer", "Ender 3 V3")
cell(tx, ty + 10, "Parts", "1 Bottom body, 2 Top cap")
cell(tx + 80, ty + 10, "Mass (PLA, approx.)", f"~{round(VOL*1.24/5)*5:.0f} g")
cell(tx + 120, ty + 10, "Paper", "A3, max. 10 sheets")
cell(tx, ty, "Files", "G00_A3_Tube_Body.stl, G00_A3_Tube_Cap.stl")
cell(tx + 80, ty, "Thread", f"Tr Ø{2*(NR+p['TH_DEPTH']):.1f}×{p['PITCH']:.0f} RH")
cell(tx + 120, ty, "Sheet", "1 / 1, A3")
# projection method (ISO E)
ax.text(tx - 3, ty + 3, "ISO-E", fontsize=5, ha="right")

fig.savefig(f"{DRAW_OUT}/G00_A3_Tube_Drawing_EN.pdf")
fig.savefig(f"{DRAW_OUT}/G00_A3_Tube_Drawing_EN.png", dpi=200)
print("ok")
