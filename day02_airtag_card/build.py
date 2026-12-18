"""Day 02 - AirTag Card v2. Credit-card size (ISO/IEC 7810 ID-1); the AirTag passes
through the middle of the card (equal protrusion on both faces). Bayonet lock for
rigid Hyper PLA (no flex needed):
  1) Card body: plate + front boss + fixed front lip
  2) Locking ring: cup holding the AirTag from the back + 3 lugs, locks after a ~40 deg twist
Assembly coordinates: plate z=0..2, AirTag centre z=1. All dimensions in mm."""
import numpy as np
import manifold3d as m3
import trimesh, os
from scipy.spatial import Voronoi

OUT = os.path.dirname(os.path.abspath(__file__))
SEG = 240

P = dict(
    W=85.60, H=53.98, R_CORNER=3.18, T_PLATE=2.0,
    AT_D=31.9, AT_T=8.0,
    CLR_R=0.20,           # AirTag radial clearance
    CLR_Z=0.10,           # axial clearance AirTag <-> lip
    LIP_T=0.6,            # lip thickness (3 layers)
    R_LIP=14.4,           # lip inner radius (Ø28.8 window)
    SLEEVE=1.2,           # locking-ring sleeve wall thickness
    CLR_B=0.15,           # sleeve <-> body radial clearance
    BOSS_R=19.3,          # boss outer radius (top)
    FLARE_R=22.0,         # radius where the boss meets the plate (45 deg flare)
    N_LUG=3, LUG_W=25.0, LUG_H=0.7,   # lug count, angular width, radial height
    TWIST=40.0,           # locking twist angle
    KEY_D=4.0,            # key ring hole
    PATTERN=True, RIB=1.4, MARGIN=3.2, SEED=7, N_CELL=70,
)
p = P
Z0 = p["T_PLATE"] / 2                         # AirTag centre
ZA_BOT, ZA_TOP = Z0 - p["AT_T"]/2, Z0 + p["AT_T"]/2   # -3, 5
R_POCKET = p["AT_D"]/2 + p["CLR_R"]           # 16.15
R_SLV_O = R_POCKET + p["SLEEVE"]              # 17.35
R_BORE = R_SLV_O + p["CLR_B"]                 # 17.50
R_LUG = R_SLV_O + p["LUG_H"]                  # 18.05
R_GRV = R_LUG + 0.3                           # 18.35
Z_LIP_IN = ZA_TOP + p["CLR_Z"]                # 5.1
Z_TOP = Z_LIP_IN + p["LIP_T"]                 # 5.7
Z_LIPB_IN = ZA_BOT - p["CLR_Z"]               # -3.1
Z_BOT = Z_LIPB_IN - p["LIP_T"]                # -3.7
Z_SLV_TOP = Z_LIP_IN - 1.1                    # 4.0 sleeve top
Z_STEP = Z_SLV_TOP + 0.1                      # 4.1
LUG_Z0, LUG_Z1 = 1.4, 2.8                     # lug z range (assembled)
GRV_FLOOR, GRV_CEIL, GRV_END = 1.2, 3.05, LUG_Z1 - 0.08  # ramp: ceiling 3.05 -> 2.72
LUG_ANG = [i * 360 / p["N_LUG"] + 90 for i in range(p["N_LUG"])]


def fix(pts):
    pts = [(float(a), float(b)) for a, b in pts]
    a = sum(pts[i][0]*pts[(i+1) % len(pts)][1] - pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]


def revolve(pts, deg=360.0, seg=SEG):
    return m3.Manifold.revolve(m3.CrossSection([fix(pts)]), seg, deg)


def sector(pts, a0, a1):
    """Revolve a profile between a0 and a1 degrees."""
    return revolve(pts, a1 - a0, SEG).rotate((0, 0, a0))


def rounded_rect(w, h, r, n=24):
    pts = []
    for cx, cy, a0 in [(w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)]:
        for t in np.linspace(np.radians(a0), np.radians(a0+90), n):
            pts.append((cx + r*np.cos(t), cy + r*np.sin(t)))
    return fix(pts)


def circle(cx, cy, r, n=64):
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    return fix(list(zip(cx + r*np.cos(t), cy + r*np.sin(t))))


KEY_XY = (-p["W"]/2 + 6.0, p["H"]/2 - 6.0)


def pattern_cs():
    """Voronoi cut-out pattern (CrossSection)."""
    rng = np.random.default_rng(p["SEED"])
    W, H = p["W"], p["H"]
    pts = []
    while len(pts) < p["N_CELL"]:           # simple Poisson-disk sampling
        q = rng.uniform([-W/2-6, -H/2-6], [W/2+6, H/2+6])
        if all(np.hypot(*(q - o)) > 6.2 for o in pts):
            pts.append(q)
    vor = Voronoi(np.array(pts))
    area = m3.CrossSection([rounded_rect(W - 2*p["MARGIN"], H - 2*p["MARGIN"], 1.5)])
    keep = m3.CrossSection([circle(0, 0, p["FLARE_R"] + 2.6)]) + \
        m3.CrossSection([circle(*KEY_XY, p["KEY_D"]/2 + 2.6)])
    area = area - keep
    holes = m3.CrossSection()
    for reg in vor.regions:
        if not reg or -1 in reg:
            continue
        poly = vor.vertices[reg]
        cell = m3.CrossSection([fix(poly)]).offset(-p["RIB"]/2, m3.JoinType.Round, 2, 12)
        cell = cell ^ area
        if cell.area() > 3.0:
            holes = holes + cell.offset(-0.0, m3.JoinType.Round)
    return holes


def build_body():
    plate_cs = m3.CrossSection([rounded_rect(p["W"], p["H"], p["R_CORNER"])])
    plate_cs = plate_cs - m3.CrossSection([circle(*KEY_XY, p["KEY_D"]/2, 48)])
    if p["PATTERN"]:
        plate_cs = plate_cs - pattern_cs()
    plate = m3.Manifold.extrude(plate_cs, p["T_PLATE"])
    boss = revolve([(0, 0), (p["FLARE_R"], 0), (p["FLARE_R"], p["T_PLATE"]),
                    (p["BOSS_R"], p["T_PLATE"] + p["FLARE_R"] - p["BOSS_R"]),
                    (p["BOSS_R"], Z_TOP - 0.5), (p["BOSS_R"] - 0.5, Z_TOP), (0, Z_TOP)])
    body = plate + boss
    cav = revolve([(0, -1), (R_BORE, -1), (R_BORE, Z_STEP), (R_POCKET, Z_STEP),
                   (R_POCKET, Z_LIP_IN - 0.5), (R_POCKET - 0.5, Z_LIP_IN), (p["R_LIP"], Z_LIP_IN),
                   (p["R_LIP"], Z_TOP + 1), (0, Z_TOP + 1)])
    body = body - cav
    # bayonet: entry channels + ramped groove
    half = p["LUG_W"]/2
    for a in LUG_ANG:
        body = body - sector([(R_BORE - 0.3, -1), (R_GRV, -1), (R_GRV, GRV_CEIL), (R_BORE - 0.3, GRV_CEIL)],
                             a - half - 2.5, a + half + 2.5)
        # groove: lug leading edge travels from a+half to a+half+TWIST
        n = 40
        for k in range(n):
            t0 = a - half - 2.5 + k * (p["LUG_W"] + 5 + p["TWIST"]) / n
            t1 = t0 + (p["LUG_W"] + 5 + p["TWIST"]) / n + 0.05
            lead = t1 - a                                     # angle of this slice relative to the lug centre
            ramp0 = half + p["TWIST"] - 30                  # ramp start
            f = np.clip((lead - ramp0) / 30.0, 0, 1)
            ceil = GRV_CEIL - f * (GRV_CEIL - GRV_END)
            body = body - sector([(R_BORE - 0.3, GRV_FLOOR), (R_GRV, GRV_FLOOR), (R_GRV, ceil), (R_BORE - 0.3, ceil)], t0, t1)
    return body


def build_ring(locked=True):
    ring = revolve([(p["R_LIP"], Z_BOT), (p["BOSS_R"] - 0.5, Z_BOT), (p["BOSS_R"], Z_BOT + 0.5),
                    (p["BOSS_R"], -(p["FLARE_R"] - p["BOSS_R"])), (p["FLARE_R"], 0.0),
                    (R_SLV_O, 0.0), (R_SLV_O, Z_SLV_TOP - 0.3), (R_SLV_O - 0.3, Z_SLV_TOP),
                    (R_POCKET, Z_SLV_TOP), (R_POCKET, Z_LIPB_IN + 0.5), (R_POCKET - 0.5, Z_LIPB_IN),
                    (p["R_LIP"], Z_LIPB_IN)])
    half = p["LUG_W"]/2
    for a in LUG_ANG:
        ring = ring + sector([(R_SLV_O - 0.2, LUG_Z0), (R_LUG, LUG_Z0 + 0.5), (R_LUG, LUG_Z1),
                              (R_SLV_O - 0.2, LUG_Z1)], a - half, a + half)
    # grip knurls
    for i in range(30):
        a = np.radians(i * 12)
        c = m3.Manifold.cylinder(1.0 - 0.0, 0.55, 0.55, 16).translate(
            (np.cos(a)*(p["BOSS_R"] + 0.15), np.sin(a)*(p["BOSS_R"] + 0.15), Z_BOT))
        ring = ring - c
    if locked:
        ring = ring.rotate((0, 0, p["TWIST"]))
    return ring


def to_trimesh(m):
    mg = m.to_mesh()
    return trimesh.Trimesh(np.array(mg.vert_properties)[:, :3], np.array(mg.tri_verts), process=False)


def airtag_dummy(k=2.0):
    r, t = p["AT_D"]/2, p["AT_T"]
    pts = [(0, 0)]
    for a in np.linspace(-90, 0, 10):
        pts.append((r - k + k*np.cos(np.radians(a)), k + k*np.sin(np.radians(a))))
    for a in np.linspace(0, 90, 10):
        pts.append((r - k + k*np.cos(np.radians(a)), t - k + k*np.sin(np.radians(a))))
    pts.append((0, t))
    return revolve(pts).translate((0, 0, ZA_BOT))


if __name__ == "__main__":
    body = build_body()
    ring_u = build_ring(locked=False)
    ring = build_ring(locked=True)
    at = airtag_dummy()
    v = lambda m: round(m.volume(), 3)
    print("body vol cm3", round(body.volume()/1000, 2), "genus", body.genus())
    print("ring vol cm3", round(ring.volume()/1000, 2))
    print("[locked] body^ring", v(body ^ ring), " body^AirTag", v(body ^ at), " ring^AirTag", v(ring ^ at))
    # insertion path: unlocked ring moving up from below
    worst = max(v(body ^ ring_u.translate((0, 0, -dz))) for dz in np.linspace(0, 8, 33))
    print("[insertion] max overlap", worst)
    # twist path
    rot = [v(body ^ ring_u.rotate((0, 0, a))) for a in np.linspace(0, p["TWIST"], 21)]
    print("[twist] overlap", rot)
    # AirTag rattle: axial play between the lips
    for dz in (0.1, 0.2, 0.3):
        print(f"AirTag +{dz}: body", v(body ^ at.translate((0, 0, dz))), " -", dz, ": ring", v(ring ^ at.translate((0, 0, -dz))))
    zb = to_trimesh(body).bounds; zr = to_trimesh(ring).bounds
    print("overall thickness", round(max(zb[1][2], zr[1][2]) - min(zb[0][2], zr[0][2]), 2), "bounds", np.round(zb, 2).tolist())
    # export in print orientation
    to_trimesh(body).export(f"{OUT}/G02_AirTag_Card_Body.stl")
    to_trimesh(ring_u.translate((0, 0, -Z_BOT))).export(f"{OUT}/G02_AirTag_Card_Locking_Ring.stl")
    for f in ["G02_AirTag_Card_Body.stl", "G02_AirTag_Card_Locking_Ring.stl"]:
        t = trimesh.load(f"{OUT}/{f}"); print(f, "watertight", t.is_watertight, np.round(t.bounds, 2).tolist())
