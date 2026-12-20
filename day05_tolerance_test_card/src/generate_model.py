"""
G05 - Tolerance Test Card
Parametric model for calibrating fit clearances on an FDM printer
(Creality Ender 3 V3, 0.4 mm nozzle, Hyper PLA - rigid, no flex).

Parts
  1. Card       ID-1 size plate with three test rows sharing one clearance scale
                Row A: round holes  (nominal D5.00 + c)      -> tested with the pin
                Row B: captive print-in-place discs (normal gap c on 45 deg walls)
                Row C: rectangular slots (nominal 4.00 + c)  -> tested with the key
  2. Pin        D5.00 reference pin
  3. Key        4.00 x 6.00 reference key
  4. Bolt       D12 x P2.0 thread, 60 deg trapezoid profile
  5. Nut bar    three internal threads with radial clearance 0.20 / 0.30 / 0.40

Requires: manifold3d, trimesh, numpy, matplotlib (for the text outlines)
Run:      python generate_model.py  -> writes STL + 3MF into ../model/
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, JoinType, OpType
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

# ----------------------------------------------------------------- parameters
CARD_W, CARD_H, CARD_T = 85.60, 53.98, 3.00      # ISO/IEC 7810 ID-1
CARD_R = 3.18                                     # ID-1 corner radius
EDGE_CHAMFER = 0.40                               # bottom outer edge, fights elephant foot

CLEARANCES = [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]   # mm, shared by rows A/B/C
PITCH_X = 11.0
X0 = (CARD_W - PITCH_X * (len(CLEARANCES) - 1)) / 2        # first column centre

Y_LABEL = 49.0      # clearance labels (centre line)
Y_A = 41.0          # row A - holes
Y_B = 29.5          # row B - captive discs
Y_C = 15.0          # row C - slots
Y_TITLE = 5.0       # title strip

HOLE_D = 5.00                    # row A nominal
DISC_RMID = 4.00                 # row B disc radius at mid-height (45 deg diamond profile)
DISC_SLOT_W, DISC_SLOT_D = 0.80, 0.50
SLOT_W, SLOT_L = 4.00, 8.00      # row C nominal width, length (length is free)

TEXT_DEPTH = 0.60
SEG = 96                         # circular segments

PIN_D, PIN_L, PIN_HEAD_D, PIN_HEAD_T, PIN_CHAMF = 5.00, 9.0, 9.0, 2.0, 0.5
KEY_W, KEY_L, KEY_H = 4.00, 6.00, 9.0
KEY_BASE = (12.0, 10.0, 2.0)

TH_MAJOR, TH_PITCH, TH_DEPTH = 12.0, 2.0, 1.0      # 60 deg flanks -> minor D10
BOLT_LEN, BOLT_HEAD_AF, BOLT_HEAD_T = 12.0, 17.0, 4.0
NUT_CLEARANCES = [0.20, 0.30, 0.40]
NUT_BAR = (64.0, 20.0, 6.0)
NUT_PITCH = 20.0

TWIST_SIGN = +1

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model")


# ---------------------------------------------------------------- helpers
def _area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def even_odd(polys):
    """Orient contours by nesting depth (outer CCW, hole CW) so the default
    Positive fill rule of CrossSection reproduces even-odd glyph filling."""
    from matplotlib.path import Path
    out = []
    for i, p in enumerate(polys):
        depth = sum(Path(q).contains_point(p[0]) for j, q in enumerate(polys) if j != i)
        ccw = _area(p) > 0
        want_ccw = depth % 2 == 0
        out.append(p if ccw == want_ccw else p[::-1])
    return out


def text_cs(s, height, weight="bold"):
    """Text outline as a CrossSection, centred on (0,0), cap height ~= height."""
    fp = FontProperties(family="DejaVu Sans", weight=weight)
    tp = TextPath((0, 0), s, size=1.0, prop=fp)
    polys = [np.asarray(p, dtype=float) for p in tp.to_polygons() if len(p) >= 3]
    # scale so that the bounding height of digits/caps equals `height`
    ref = TextPath((0, 0), "0", size=1.0, prop=fp).get_extents()
    k = height / ref.height
    polys = [p * k for p in polys]
    allpts = np.vstack(polys)
    cx = (allpts[:, 0].min() + allpts[:, 0].max()) / 2
    cy = (allpts[:, 1].min() + allpts[:, 1].max()) / 2
    polys = [p - [cx, cy] for p in polys]
    return CrossSection(even_odd(polys))


def engrave(body, s, height, x, y, top_z, depth=TEXT_DEPTH):
    t = text_cs(s, height).extrude(depth + 0.2).translate((x, y, top_z - depth))
    return body - t


def rounded_rect(w, h, r, seg=SEG):
    sq = CrossSection.square((w - 2 * r, h - 2 * r)).translate((r, r))
    return sq.offset(r, join_type=JoinType.Round, quality=seg)


def revolve_profile(pts, seg=SEG):
    """pts: list of (radius, z) - revolved around Z."""
    return CrossSection([np.asarray(pts, float)]).revolve(seg)


def thread_section(major_d, pitch, depth, offset=0.0, n=180):
    """Polar cross-section of a single-start 60 deg thread at z = 0.
    Extruding it with twist 360*H/pitch gives an exact helical thread."""
    flank = depth * np.tan(np.radians(30))          # axial run of one flank
    flat = (pitch - 2 * flank) / 2                  # crest flat == root flat
    r_max, r_min = major_d / 2, major_d / 2 - depth
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    u = (th / (2 * np.pi)) * pitch
    r = np.empty_like(u)
    for i, ui in enumerate(u):
        if ui < flat:
            r[i] = r_min
        elif ui < flat + flank:
            r[i] = r_min + (ui - flat) / flank * depth
        elif ui < 2 * flat + flank:
            r[i] = r_max
        else:
            r[i] = r_max - (ui - 2 * flat - flank) / flank * depth
    r = r + offset
    return CrossSection([np.c_[r * np.cos(th), r * np.sin(th)]])


def threaded_rod(length, offset=0.0, z0=0.0):
    sec = thread_section(TH_MAJOR, TH_PITCH, TH_DEPTH, offset)
    turns = length / TH_PITCH
    # twist sign sets the hand; verified by self_test()
    return sec.extrude(length, n_divisions=int(turns * 48), twist_degrees=TWIST_SIGN * 360 * turns).translate((0, 0, z0))


def hexagon(af, h):
    r = af / np.sqrt(3)
    ang = np.radians(np.arange(6) * 60 + 30)
    return CrossSection([np.c_[r * np.cos(ang), r * np.sin(ang)]]).extrude(h)


# ---------------------------------------------------------------- parts
def make_card():
    base = rounded_rect(CARD_W, CARD_H, CARD_R)
    body = base.extrude(CARD_T)
    # bottom edge chamfer 45 deg: hull of the inset outline (z=0) and full outline (z=EDGE_CHAMFER)
    lower = base.offset(-EDGE_CHAMFER, join_type=JoinType.Round, quality=SEG)
    ch = Manifold.hull(Manifold.batch_boolean([
        lower.extrude(0.001),
        base.extrude(0.001).translate((0, 0, EDGE_CHAMFER))], OpType.Add))
    body = (body - base.offset(1.0).extrude(EDGE_CHAMFER)) + ch

    for i, c in enumerate(CLEARANCES):
        x = X0 + i * PITCH_X
        # row A - hole
        body -= Manifold.cylinder(CARD_T + 2, (HOLE_D + c) / 2, quality=SEG).translate((x, Y_A, -1))
        # row B - captive diamond disc; horizontal gap = c * sqrt(2) gives normal gap c
        g = c * np.sqrt(2)
        h2 = CARD_T / 2
        rtip = DISC_RMID - h2
        hole = revolve_profile([(0, -0.5), (rtip + g - 0.5, -0.5), (rtip + g, 0), (DISC_RMID + g, h2),
                                (rtip + g, CARD_T), (rtip + g - 0.5, CARD_T + 0.5), (0, CARD_T + 0.5)])
        disc = revolve_profile([(0, 0), (rtip, 0), (DISC_RMID, h2), (rtip, CARD_T), (0, CARD_T)])
        disc -= Manifold.cube((2 * rtip + 1, DISC_SLOT_W, DISC_SLOT_D + 0.2), center=True).translate(
            (0, 0, CARD_T - DISC_SLOT_D / 2 + 0.1))
        body = body - hole.translate((x, Y_B, 0)) + disc.translate((x, Y_B, 0))
        # row C - slot
        body -= Manifold.cube((SLOT_W + c, SLOT_L, CARD_T + 2), center=True).translate((x, Y_C, CARD_T / 2))
        # label
        body = engrave(body, f".{int(round(c * 100)):02d}", 3.2, x, Y_LABEL, CARD_T)

    for letter, y in (("A", Y_A), ("B", Y_B), ("C", Y_C)):
        body = engrave(body, letter, 3.2, 3.3, y, CARD_T)
    body = engrave(body, "G05 TOLERANCE CARD  mm", 2.8, CARD_W / 2, Y_TITLE, CARD_T)
    return body


def make_pin():
    head = Manifold.cylinder(PIN_HEAD_T, PIN_HEAD_D / 2, quality=SEG)
    shaft = revolve_profile([(0, 0), (PIN_D / 2, 0), (PIN_D / 2, PIN_L - PIN_CHAMF),
                             (PIN_D / 2 - PIN_CHAMF, PIN_L), (0, PIN_L)]).translate((0, 0, PIN_HEAD_T))
    return head + shaft


def make_key():
    base = Manifold.cube(KEY_BASE, center=True).translate((0, 0, KEY_BASE[2] / 2))
    bar = Manifold.cube((KEY_W, KEY_L, KEY_H), center=True).translate((0, 0, KEY_BASE[2] + KEY_H / 2))
    return base + bar


def make_bolt():
    head = hexagon(BOLT_HEAD_AF, BOLT_HEAD_T)
    rod = threaded_rod(BOLT_LEN, z0=BOLT_HEAD_T)
    # chamfer the start of the thread (1 mm x 45 deg)
    top = BOLT_HEAD_T + BOLT_LEN
    keep = revolve_profile([(0, 0), (TH_MAJOR / 2 + 1, 0), (TH_MAJOR / 2 + 1, top - 1.5),
                            (TH_MAJOR / 2 - TH_DEPTH - 0.3, top + 0.0), (0, top)])
    return head + (rod ^ keep)


def make_nut_bar():
    L, W, H = NUT_BAR
    bar = rounded_rect(L, W, 2.0).extrude(H).translate((-L / 2, -W / 2, 0))
    d = 0.8                                  # entry countersink, 45 deg, both faces
    for i, c in enumerate(NUT_CLEARANCES):
        x = (i - 1) * NUT_PITCH
        rin = TH_MAJOR / 2 + c
        hole = threaded_rod(H + 2, offset=c, z0=-1)
        cs_bot = revolve_profile([(0, -1), (rin + d + 1, -1), (rin, d), (0, d)])
        cs_top = revolve_profile([(0, H - d), (rin, H - d), (rin + d + 1, H + 1), (0, H + 1)])
        bar = bar - (hole + cs_bot + cs_top).translate((x, 0, 0))
        # clearance label engraved into the front face (y = -W/2)
        t = text_cs(f".{int(round(c * 100)):02d}", 2.8).extrude(TEXT_DEPTH + 0.2)
        bar -= t.rotate((90, 0, 0)).translate((x, -W / 2 + TEXT_DEPTH, H / 2))
    return bar


# ---------------------------------------------------------------- export
def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                           faces=np.asarray(mesh.tri_verts), process=True)


def self_test(bolt):
    """Check thread hand: on a right-hand thread, a point on the crest moves
    counter-clockwise (viewed from +Z) as z increases."""
    tm = to_trimesh(bolt)
    zs = [BOLT_HEAD_T + 3.0, BOLT_HEAD_T + 3.5]
    angs = []
    for z in zs:
        sec = tm.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
        pts = np.asarray(sec.vertices)[:, :2]
        r = np.hypot(pts[:, 0], pts[:, 1])
        crest = pts[r > TH_MAJOR / 2 - 0.05]
        a = np.unwrap(np.arctan2(crest[:, 1], crest[:, 0]))
        # use the circular mean of crest points
        angs.append(np.arctan2(np.sin(a).mean(), np.cos(a).mean()))
    d = (angs[1] - angs[0] + np.pi) % (2 * np.pi) - np.pi
    return "right-hand" if d > 0 else "left-hand"


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = {
        "G05_Tolerance_Card": make_card(),
        "G05_Reference_Pin": make_pin(),
        "G05_Reference_Key": make_key(),
        "G05_Thread_Bolt": make_bolt(),
        "G05_Thread_Nut_Bar": make_nut_bar(),
    }
    hand = self_test(parts["G05_Thread_Bolt"])
    assert hand == "right-hand", hand
    print("thread hand:", hand)
    # bed layout (Ender 3 V3: 220 x 220), parts placed around the card
    layout = {
        "G05_Tolerance_Card": (0, 0),
        "G05_Thread_Nut_Bar": (CARD_W / 2, -18),
        "G05_Thread_Bolt": (CARD_W + 14, CARD_H - 14),
        "G05_Reference_Pin": (CARD_W + 14, CARD_H - 36),
        "G05_Reference_Key": (CARD_W + 14, CARD_H - 52),
    }
    scene = trimesh.Scene()
    PLA = 1.24  # g/cm3
    for name, m in parts.items():
        assert m.status().name == "NoError", name
        tm = to_trimesh(m)
        assert tm.is_watertight, name
        tm.export(os.path.join(OUT, name + ".stl"))
        print(f"{name:24s} vol {tm.volume / 1000:6.2f} cm3  solid {tm.volume / 1000 * PLA:5.1f} g  "
              f"bbox {np.round(tm.extents, 2)}")
        dx, dy = layout[name]
        scene.add_geometry(tm.copy().apply_translation((dx, dy, 0)), node_name=name, geom_name=name)
    # centre the plate on the bed
    b = scene.bounds
    scene.apply_translation((-(b[0][0] + b[1][0]) / 2 + 110, -(b[0][1] + b[1][1]) / 2 + 110, 0))
    scene.export(os.path.join(OUT, "G05_Tolerance_Test_Plate.3mf"))
    print("plate bounds", np.round(scene.bounds, 1))


if __name__ == "__main__":
    main()
