"""Day 02 - AirTag Card v2 technical drawing (A3 landscape, mm)."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle, PathPatch
from matplotlib.path import Path
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import manifold3d as m3
import build as B

p = B.P
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["hatch.linewidth"] = 0.35
LW, THIN = 0.55, 0.18
PW, PH = 420, 297
fig = plt.figure(figsize=(PW/25.4, PH/25.4))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(0, PH); ax.axis("off"); ax.set_aspect("equal")
ax.add_patch(Rectangle((10, 10), PW-20, PH-20, fill=False, lw=0.8))

BODY = B.build_body(); RING = B.build_ring(True); RING_U = B.build_ring(False)


def line(pts, lw=LW, ls="-", c="k", z=3):
    pts = np.array(pts); ax.plot(pts[:, 0], pts[:, 1], lw=lw, ls=ls, c=c, zorder=z, solid_capstyle="butt")


def cline(a, b):
    line([a, b], lw=THIN, ls=(0, (8, 2, 1, 2)))


def dim(a, b, off, text, vert=False, fs=6.5):
    a, b = np.array(a, float), np.array(b, float)
    n = np.array([1, 0]) if vert else np.array([0, 1])
    A, Bp = a + n*off, b + n*off
    sg = np.sign(off) if off else 1
    line([a, A + n*sg*1.5], lw=THIN); line([b, Bp + n*sg*1.5], lw=THIN)
    ax.annotate("", A, Bp, arrowprops=dict(arrowstyle="<|-|>", lw=THIN, mutation_scale=5, shrinkA=0, shrinkB=0, color="k"))
    m = (A + Bp)/2
    if vert:
        ax.text(m[0] - 1.2, m[1], text, fontsize=fs, ha="center", va="center", rotation=90,
                bbox=dict(fc="white", ec="none", pad=0.3), zorder=5)
    else:
        ax.text(m[0], m[1] + 0.9, text, fontsize=fs, ha="center", va="bottom",
                bbox=dict(fc="white", ec="none", pad=0.3), zorder=5)


def leader(xy, txy, text, fs=6.5, ha="left"):
    ax.annotate(text, xy, txy, fontsize=fs, ha=ha, va="center", zorder=6,
                arrowprops=dict(arrowstyle="-|>", lw=THIN, mutation_scale=5, color="k"))


def title(x, y, t):
    ax.text(x, y, t, fontsize=8.5, ha="center", weight="bold")


def cs_patch(polys, ox, oy, s, hatch=None, fc="white", lw=LW, ec="k", z=3):
    verts, codes = [], []
    for c in polys:
        c = np.asarray(c)
        if len(c) < 3:
            continue
        pts = np.c_[ox + c[:, 0]*s, oy + c[:, 1]*s]
        verts += list(pts) + [pts[0]]
        codes += [Path.MOVETO] + [Path.LINETO]*(len(pts)-1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=z))


def section_y0(m):
    """Section on the y=0 plane -> (x,z) polygons."""
    r = m.rotate((90, 0, 0))            # (x,y,z) -> (x,-z,y)
    polys = r.slice(0.0).to_polygons()
    out = []
    for c in polys:
        c = np.asarray(c)
        out.append(np.c_[c[:, 0], -c[:, 1]])
    return out


AT_COL = "0.45"


def airtag_outline(ox, oy, s, k=2.0):
    r, t = p["AT_D"]/2, p["AT_T"]
    pts = []
    for a in np.linspace(-90, 0, 12):
        pts.append((r - k + k*np.cos(np.radians(a)), B.ZA_BOT + k + k*np.sin(np.radians(a))))
    for a in np.linspace(0, 90, 12):
        pts.append((r - k + k*np.cos(np.radians(a)), B.ZA_BOT + t - k + k*np.sin(np.radians(a))))
    pts = np.array(pts); full = np.r_[pts, pts[::-1]*[-1, 1]]
    line(np.c_[ox + full[:, 0]*s, oy + full[:, 1]*s].tolist() + [[ox + full[0, 0]*s, oy + full[0, 1]*s]],
         lw=THIN*1.6, ls=(0, (5, 1.5, 1, 1.5)), c=AT_COL, z=2)


# ================= 1) FRONT VIEW 1:1 =================
cx, cy = 82, 205
W, H = p["W"], p["H"]
sl = BODY.slice(1.0).to_polygons()
for c in sl:
    c = np.asarray(c); c = np.r_[c, c[:1]]
    line(np.c_[cx + c[:, 0], cy + c[:, 1]], lw=LW if len(c) > 40 else LW*0.8)
for r, lw, ls in [(p["FLARE_R"], THIN*1.6, "-"), (p["BOSS_R"], LW, "-"), (p["BOSS_R"]-0.5, THIN*1.4, "-"),
                  (p["R_LIP"], LW, "-"), (B.R_POCKET, THIN*1.4, (0, (3, 1.5)))]:
    ax.add_patch(Circle((cx, cy), r, fill=False, lw=lw, ls=ls, zorder=3))
cline((cx - W/2 - 5, cy), (cx + W/2 + 5, cy)); cline((cx, cy - H/2 - 5), (cx, cy + H/2 + 5))
dim((cx - W/2, cy + H/2), (cx + W/2, cy + H/2), 7, f"{W:.2f}")
dim((cx - W/2, cy - H/2), (cx - W/2, cy + H/2), -14, f"{H:.2f}", vert=True)
dim((cx - p['FLARE_R'], cy - H/2), (cx + p['FLARE_R'], cy - H/2), -7, f"Ø{2*p['FLARE_R']:.0f}")
dim((cx - p['BOSS_R'], cy - H/2), (cx + p['BOSS_R'], cy - H/2), -14, f"Ø{2*p['BOSS_R']:.1f}")
kx, ky = B.KEY_XY
leader((cx + kx + 1.4, cy + ky + 1.4), (cx - 30, cy + H/2 + 17), f"Key ring hole Ø{p['KEY_D']:.0f}")
leader((cx + W/2 - 1, cy - H/2 + 1), (cx + W/2 + 6, cy - H/2 - 12), f"R{p['R_CORNER']} (ISO/IEC 7810 ID-1)")
leader((cx + p['R_LIP']*0.707, cy - p['R_LIP']*0.707), (cx + W/2 + 6, cy - 14), f"Front window Ø{2*p['R_LIP']:.1f}")
leader((cx + 30, cy + 15), (cx + W/2 + 6, cy + 20), f"Voronoi pattern, rib {p['RIB']} mm\nedge margin {p['MARGIN']} mm")
for sx in (cx - W/2 - 8, cx + W/2 + 8):
    ax.annotate("", (sx, cy - 0.3), (sx, cy + 7), arrowprops=dict(arrowstyle="-|>", lw=0.6, mutation_scale=7, color="k"))
    ax.text(sx, cy + 8, "A", fontsize=8, ha="center", weight="bold")
title(cx, cy + H/2 + 26, "FRONT VIEW (ASSEMBLY)  1:1")

# ================= 2) SECTION A-A 2:1 =================
S = 2.0; sx0, sy0 = 92, 92
CLIP = m3.Manifold.cube((60, 200, 60), True)
cs_patch(section_y0(BODY ^ CLIP), sx0, sy0, S, hatch="////")
for e in (-30, 30):
    zz = np.linspace(-0.6, 2.6, 9); xx = e + 0.6*np.sin(np.arange(9)*1.6)
    line(np.c_[sx0 + xx*S, sy0 + zz*S], lw=THIN*1.6)
cs_patch(section_y0(RING), sx0, sy0, S, hatch="\\\\\\\\", fc="0.93")
airtag_outline(sx0, sy0, S)
ax.text(sx0, sy0 + B.Z0*S, "AirTag Ø31.9 × 8", fontsize=6.5, ha="center", va="center", color=AT_COL)
cline((sx0, sy0 + (B.Z_BOT - 3)*S), (sx0, sy0 + (B.Z_TOP + 3)*S))
cline((sx0 - 50*S/2.2, sy0 + B.Z0*S), (sx0 + 50*S/2.2, sy0 + B.Z0*S))
xr = 22.5
dim((sx0 + xr*S, sy0 + B.Z_BOT*S), (sx0 + xr*S, sy0 + B.Z_TOP*S), 16, f"{B.Z_TOP - B.Z_BOT:.1f} overall", vert=True)
dim((sx0 + xr*S, sy0), (sx0 + xr*S, sy0 + p['T_PLATE']*S), 6, f"{p['T_PLATE']:.1f}", vert=True)
dim((sx0 - xr*S, sy0 + p['T_PLATE']*S), (sx0 - xr*S, sy0 + B.Z_TOP*S), -6, f"{B.Z_TOP - p['T_PLATE']:.1f}", vert=True)
dim((sx0 - xr*S, sy0 + B.Z_BOT*S), (sx0 - xr*S, sy0), -6, f"{-B.Z_BOT:.1f}", vert=True)
dim((sx0 - p['R_LIP']*S, sy0 + B.Z_TOP*S), (sx0 + p['R_LIP']*S, sy0 + B.Z_TOP*S), 6, f"Ø{2*p['R_LIP']:.1f}")
dim((sx0 - B.R_POCKET*S, sy0 + B.Z_BOT*S), (sx0 + B.R_POCKET*S, sy0 + B.Z_BOT*S), -7, f"Ø{2*B.R_POCKET:.1f} (AirTag pocket)")
leader((sx0 + 17.7*S, sy0 + 2.1*S), (sx0 + 30*S, sy0 + 11*S), "Lug in groove (locked)")
leader((sx0 - 10*S, sy0 + 5.4*S), (sx0 - 40*S, sy0 + 12*S), "1  Card body", ha="left")
leader((sx0 - 10*S, sy0 - 3.4*S), (sx0 - 40*S, sy0 - 10*S), "2  Locking ring", ha="left")
title(sx0, sy0 - 34, "SECTION A-A  2:1")

# ================= 3) BAYONET DEVELOPMENT 3:1 =================
S2 = 3.0; ux0, uy0 = 168, 52
a = B.LUG_ANG[0]; half = p["LUG_W"]/2
th0, th1 = a - half - 10, a + half + p["TWIST"] + 10
arc = lambda th: (th - th0) * np.pi/180 * B.R_BORE
X = lambda th: ux0 + arc(th)*S2
Z = lambda z: uy0 + z*S2
ax.add_patch(Rectangle((X(th0), Z(0)), (arc(th1))*S2, (B.Z_STEP)*S2, fc="white", ec="k", lw=LW, hatch="////", zorder=2))
# channel + groove (void)
slot = [(a - half - 2.5, 0), (a + half + 2.5, 0)]
ths = np.linspace(a - half - 2.5, a + half + 2.5 + p["TWIST"], 200)
def ceil(th):
    lead = th - a; f = np.clip((lead - (half + p["TWIST"] - 30))/30, 0, 1)
    return B.GRV_CEIL - f*(B.GRV_CEIL - B.GRV_END)
poly = [(X(a - half - 2.5), Z(0)), (X(a + half + 2.5), Z(0)), (X(a + half + 2.5), Z(B.GRV_FLOOR)),
        (X(a + half + 2.5 + p["TWIST"]), Z(B.GRV_FLOOR))]
poly += [(X(t), Z(ceil(t))) for t in ths[::-1]]
poly += [(X(a - half - 2.5), Z(B.GRV_CEIL))]
ax.add_patch(Polygon(poly, closed=True, fc="white", ec="k", lw=LW, zorder=3))
# lug: start (dashed) and locked (grey)
for off, st in [(0, dict(fc="none", ec="k", ls=(0, (2, 1)), lw=THIN*1.6)), (p["TWIST"], dict(fc="0.75", ec="k", lw=THIN*1.6))]:
    ax.add_patch(Rectangle((X(a - half + off), Z(B.LUG_Z0)), arc(a + half) * S2 - arc(a - half) * S2,
                           (B.LUG_Z1 - B.LUG_Z0)*S2, zorder=4, **st))
ax.annotate("", (X(a + p['TWIST']), Z(B.Z_STEP + 1.2)), (X(a), Z(B.Z_STEP + 1.2)),
            arrowprops=dict(arrowstyle="-|>", lw=0.6, mutation_scale=7, color="k"), zorder=6)
ax.text(X(a + p['TWIST']/2), Z(B.Z_STEP + 1.6), f"{p['TWIST']:.0f}° twist", fontsize=6.5, ha="center", zorder=6)
ax.annotate("", (X(a), Z(B.LUG_Z0 - 0.2)), (X(a), Z(-1.6)),
            arrowprops=dict(arrowstyle="-|>", lw=0.6, mutation_scale=7, color="k"), zorder=6)
ax.text(X(a) + 2, Z(-1.4), "push in", fontsize=6.5, ha="left")
leader((X(a + half + p['TWIST'] - 2), Z(B.GRV_END)), (X(th1) + 6, Z(3.6)),
       f"Ramp: ceiling {B.GRV_CEIL} to {B.GRV_END:.2f} (last 30°)\n0.08 mm interference at end = lock")
leader((X(th1 - 6), Z(1.0)), (X(th1) + 6, Z(1.0)), "Groove end = stop")
ax.text(X(th0), Z(0) - 8.5, f"Body bore, developed along Ø{2*B.R_BORE:.1f} (3 channels, 120° apart)", fontsize=6, va="top")
title(ux0 + arc(th1)*S2/2, Z(-6.4), "BAYONET DEVELOPMENT  3:1")
for z, lab in [(B.GRV_FLOOR, f"{B.GRV_FLOOR}"), (B.LUG_Z0, ""), (B.GRV_CEIL, f"{B.GRV_CEIL}")]:
    pass
dim((X(th0), Z(0)), (X(th0), Z(B.GRV_FLOOR)), -4, f"{B.GRV_FLOOR}", vert=True, fs=5.5)
dim((X(th0), Z(0)), (X(th0), Z(B.GRV_CEIL)), -10, f"{B.GRV_CEIL}", vert=True, fs=5.5)

# ================= 4) LOCKING RING, VIEW FROM BELOW 1:1 =================
rx, ry = 215, 190
rs = RING_U.slice(B.LUG_Z0 + 0.6).to_polygons() + RING_U.slice(B.Z_BOT + 0.3).to_polygons()
for c in rs:
    c = np.asarray(c); c = np.r_[c, c[:1]]
    line(np.c_[rx + c[:, 0], ry + c[:, 1]], lw=THIN*2)
ax.add_patch(Circle((rx, ry), p["FLARE_R"], fill=False, lw=LW))
cline((rx - 27, ry), (rx + 27, ry)); cline((rx, ry - 27), (rx, ry + 27))
leader((rx + np.cos(np.radians(B.LUG_ANG[0]))*18, ry + np.sin(np.radians(B.LUG_ANG[0]))*18),
       (rx + 12, ry + 33), f"{p['N_LUG']}× lug, {p['LUG_W']:.0f}°, {p['LUG_H']} mm")
leader((rx + p['BOSS_R']*0.9, ry - p['BOSS_R']*0.44), (rx + 28, ry - 26), "30× knurl")
title(rx, ry - 37, "2  LOCKING RING  1:1")
ax.text(rx, ry - 42, "print orientation: outer face on bed", fontsize=6, ha="center", color="0.3")

# ================= 5) Exploded isometric =================
def iso(rect, m, elev, azim, lim):
    import build as BB
    t = BB.to_trimesh(m)
    ia = fig.add_axes(rect, projection="3d")
    L = np.array([0.35, -0.55, 0.75]); L /= np.linalg.norm(L)
    s = np.clip(t.face_normals @ L, 0, 1)*0.6 + 0.35
    col = np.c_[s, s, s*1.02, np.ones_like(s)].clip(0, 1)
    ia.add_collection3d(Poly3DCollection(t.vertices[t.faces], facecolors=col, edgecolors=col, linewidths=0.1))
    ia.set_xlim(-lim, lim); ia.set_ylim(-lim, lim); ia.set_zlim(-lim*0.7, lim*0.7)
    ia.set_box_aspect((1, 1, 0.7)); ia.view_init(elev, azim); ia.axis("off"); ia.patch.set_alpha(0)
iso([0.63, 0.54, 0.34, 0.37], BODY + RING_U.rotate((0, 0, 0)).translate((0, 0, -22)) + B.airtag_dummy().translate((0, 0, -22)), -24, -50, 48)
ax.text(347, 278, "EXPLODED VIEW (from back, not to scale)", fontsize=8.5, ha="center", weight="bold")


# ================= Assembly + Notes + Title block =================
steps = ["ASSEMBLY",
         "1. Place the AirTag into the locking ring (2), either face up.",
         "2. Align the ring's lugs with the 3 channels in the body (1), push in from the back.",
         f"3. Twist ~{p['TWIST']:.0f}° clockwise (viewed from back); it wedges tight at the end.",
         "4. Battery change: twist back and remove the ring.",
         "",
         "NOTES",
         "1. Material: Hyper PLA (no flex required). PETG also works.",
         "2. Part 1: card face on bed. Part 2: outer face on bed. NO supports.",
         "3. 0.2 mm layers, 3 or 4 walls, 20% infill. Enable 'detect thin walls' for the pattern.",
         "4. Lock too tight: in build.py set GRV_END +0.05. Too loose: −0.05.",
         "5. AirTag rattles in pocket: change CLR_Z from 0.10 to 0.05.",
         f"6. Overall thickness {B.Z_TOP - B.Z_BOT:.1f} mm, split evenly across both card faces (+{B.Z_TOP-p['T_PLATE']:.1f} / −{-B.Z_BOT:.1f}).",
         f"7. Mass ≈ {(BODY.volume() + RING.volume())/1000*1.24*0.85:.0f} g (PLA). All dimensions in mm; unspecified chamfers 0.5×45°."]
for i, t in enumerate(steps):
    ax.text(282, 150 - i*4.4, t, fontsize=6.2, weight="bold" if t in ("ASSEMBLY", "NOTES") else "normal", va="top")

tx, ty, tw = 282, 10, 128
ax.add_patch(Rectangle((tx, ty), tw, 36, fill=False, lw=0.8))
for yy in (ty + 12, ty + 24): line([(tx, yy), (tx + tw, yy)], lw=THIN*1.5)
for xx in (tx + 64, tx + 96): line([(xx, ty), (xx, ty + 24)], lw=THIN*1.5)
def cell(x, y, lab, val, fs=7):
    ax.text(x + 1.5, y + 9, lab, fontsize=4.8, color="0.35")
    ax.text(x + 1.5, y + 2.8, val, fontsize=fs)
ax.text(tx + 2, ty + 30, "DAY 02  AirTag Card v2", fontsize=12, weight="bold", va="center")
ax.text(tx + tw - 2, ty + 30, "Daily 3D", fontsize=7, va="center", ha="right", color="0.35")
cell(tx, ty + 12, "Designer", "Hoppnes, Industrial Design")
cell(tx + 64, ty + 12, "Date", "2026-12-18")
cell(tx + 96, ty + 12, "Scale", "1:1 / 2:1 / 3:1")
cell(tx, ty, "Parts", "1 Card body, 2 Locking ring", fs=6.5)
cell(tx + 64, ty, "Material / Printer", "Hyper PLA, Ender 3 V3", fs=5.6)
cell(tx + 96, ty, "Sheet", "A3, 1/1")

fig.savefig(f"{B.OUT}/G02_AirTag_Card_Technical_Drawing.pdf")
fig.savefig(f"{B.OUT}/G02_AirTag_Card_Technical_Drawing.png", dpi=170)
print("ok")
