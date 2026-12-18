"""G00 - A3 paper carrying tube: 2 parts, screw cap.
Parametric model for Creality Ender 3 V3 (0.4 mm nozzle). All dimensions in mm.

Usage:  python build_model.py   -> writes STL files to ../stl
"""
import numpy as np
import manifold3d as m3
import trimesh, json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl")
SEG = 256
DZ = 0.08

# ---------------- Parameters ----------------
P = dict(
    R_IN=20.0,        # inner diameter 40 (up to 10 A3 sheets)
    R_BODY=21.6,      # body outer diameter 43.2 (wall 1.6 = 4 lines x 0.4 nozzle)
    R_JOINT=25.0,     # collar / cap skirt outer diameter 50
    FLOOR=1.6,        # floor & cap top thickness
    H_BODY=190.0,     # bottom part height
    Z_COLLAR_TOP=176.0,
    COLLAR_STRAIGHT=5.0,
    NECK_ROOT=21.4,   # external thread root radius -> neck wall 1.4
    TH_DEPTH=1.2,     # thread depth
    PITCH=4.0,        # thread pitch
    CLR=0.4,          # radial clearance (FDM, 0.4 nozzle)
    H_CAP=130.0,      # top part height
    SKIRT=20.0,       # cap skirt (wide section)
    GROOVES=20,
    GROOVE_R=0.9,
    TAPER=1.5,
)
p = P
NECK_LEN = p["H_BODY"] - p["Z_COLLAR_TOP"]          # neck length
Z_CHAMF_BOT = p["Z_COLLAR_TOP"] - p["COLLAR_STRAIGHT"] - (p["R_JOINT"] - p["R_BODY"])


def revolve(pts):
    a = np.array(pts, float)
    area = 0.5 * np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1])
    if area < 0:
        a = a[::-1]
    cs = m3.CrossSection([a])
    return m3.Manifold.revolve(cs, SEG)


def profile(u):
    """trapezoidal thread profile, phase 0..1 -> height 0..1"""
    u = np.mod(u, 1.0)
    f = np.zeros_like(u)
    a, b, c = 0.125, 0.5, 0.625
    m = (u >= a) & (u < b); f[m] = (u[m] - a) / (b - a)
    m = (u >= b) & (u < c); f[m] = 1.0
    m = (u >= c); f[m] = (1.0 - u[m]) / (1.0 - c)
    return f


def thread_solid(z0, z1, r_base, r_inner, depth, taper=0.0, nth=None, dz=None):
    """Annular solid with outer surface r(theta,z) = r_base + depth*profile (right-hand helix)
    and inner radius r_inner."""
    nth = nth or SEG
    dz = dz or DZ
    nz = int(np.ceil((z1 - z0) / dz)) + 1
    zs = np.linspace(z0, z1, nz)
    th = np.linspace(0, 2 * np.pi, nth, endpoint=False)
    TH, Z = np.meshgrid(th, zs)                       # (nz, nth)
    u = (Z - p["PITCH"] * TH / (2 * np.pi)) / p["PITCH"]
    f = profile(u)
    if taper > 0:
        k = np.clip((Z - z0) / taper, 0, 1) * np.clip((z1 - Z) / taper, 0, 1)
        k = k * k * (3 - 2 * k)
        f = f * k
    R = r_base + depth * f
    outer = np.stack([R * np.cos(TH), R * np.sin(TH), Z], -1).reshape(-1, 3)
    inner = np.stack([r_inner * np.cos(TH), r_inner * np.sin(TH), Z], -1).reshape(-1, 3)
    V = np.vstack([outer, inner])
    N = nz * nth
    tris = []
    idx = lambda i, j: i * nth + (j % nth)
    I, J = np.meshgrid(np.arange(nz - 1), np.arange(nth), indexing="ij")
    I = I.ravel(); J = J.ravel()
    a = idx(I, J); b = idx(I, J + 1); c = idx(I + 1, J + 1); d = idx(I + 1, J)
    # outer surface (normals outward)
    tris += [np.stack([a, b, c], 1), np.stack([a, c, d], 1)]
    # inner surface (normals inward)
    tris += [np.stack([a + N, c + N, b + N], 1), np.stack([a + N, d + N, c + N], 1)]
    # bottom cap (i=0), normals down
    j = np.arange(nth)
    o0, o1 = idx(0, j), idx(0, j + 1)
    tris += [np.stack([o0, o0 + N, o1 + N], 1), np.stack([o0, o1 + N, o1], 1)]
    # top cap (i=nz-1), normals up
    t0, t1 = idx(nz - 1, j), idx(nz - 1, j + 1)
    tris += [np.stack([t0, t1 + N, t0 + N], 1), np.stack([t0, t1, t1 + N], 1)]
    F = np.vstack(tris).astype(np.uint32)
    mesh = m3.Mesh(vert_properties=V.astype(np.float32), tri_verts=F)
    man = m3.Manifold(mesh)
    assert man.status() == m3.Error.NoError, man.status()
    return man


def build_body():
    R_IN, RB, RJ, ZT, H = p["R_IN"], p["R_BODY"], p["R_JOINT"], p["Z_COLLAR_TOP"], p["H_BODY"]
    NR = p["NECK_ROOT"]
    pts = [(0, 0), (RB - 0.6, 0), (RB, 0.6),             # elephant-foot chamfer
           (RB, Z_CHAMF_BOT), (RJ, Z_CHAMF_BOT + (RJ - RB)),  # 45 deg shoulder
           (RJ, ZT - 0.5), (RJ - 0.5, ZT),                # collar
           (NR, ZT), (NR, H - 0.6), (NR - 0.6, H),        # neck
           (R_IN + 0.4, H), (R_IN, H - 0.4),
           (R_IN, p["FLOOR"]), (0, p["FLOOR"])]
    body = revolve(pts)
    th = thread_solid(ZT + 0.6, H - 0.4, NR, NR - 0.5, p["TH_DEPTH"], taper=p["TAPER"])
    return body + th


def build_cap():
    RJ, RB, RI, H = p["R_JOINT"], p["R_BODY"], p["R_IN"], p["H_CAP"]
    S = p["SKIRT"]
    outer = revolve([(0, 0), (RJ - 0.5, 0), (RJ, 0.5), (RJ, S), (RB, S + (RJ - RB)),
                     (RB, H - 0.8), (RB - 0.8, H), (0, H)])
    r_minor = p["NECK_ROOT"] + p["CLR"]                 # internal thread minor radius
    zthr = NECK_LEN + 1.5                               # threaded depth in cap
    bore = revolve([(0, -1), (RI, -1), (RI, H - p["FLOOR"]), (0, H - p["FLOOR"])])
    cone = revolve([(0, zthr - 0.01), (r_minor, zthr - 0.01), (RI, zthr + (r_minor - RI)), (0, zthr + (r_minor - RI))])
    cutter = thread_solid(-1.5, zthr, r_minor, RI - 1, p["TH_DEPTH"])
    lead = revolve([(0, -0.5), (r_minor + p["TH_DEPTH"] + 0.9, -0.5), (r_minor + p["TH_DEPTH"] + 0.9, 0.0), (r_minor - 0.5, 2.1), (0, 2.1)])
    cap = outer - bore - cone - cutter - lead
    # grip grooves
    g = []
    for k in range(p["GROOVES"]):
        a = 2 * np.pi * k / p["GROOVES"]
        x, y = (RJ + 0.4) * np.cos(a), (RJ + 0.4) * np.sin(a)
        s1 = m3.Manifold.sphere(p["GROOVE_R"], max(12, SEG // 10)).translate((x, y, -3))
        s2 = m3.Manifold.sphere(p["GROOVE_R"], max(12, SEG // 10)).translate((x, y, S - 3.5))
        g.append(m3.Manifold.batch_hull([s1, s2]))
    cap = cap - m3.Manifold.batch_boolean(g, m3.OpType.Add)
    return cap


def to_trimesh(man):
    mm = man.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=True)


if __name__ == "__main__":
    body = build_body(); cap = build_cap()
    tb, tc = to_trimesh(body), to_trimesh(cap)
    # print orientation: body upright, cap inverted (closed end on bed)
    tc_print = tc.copy()
    tc_print.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    tc_print.apply_translation([0, 0, -tc_print.bounds[0][2]])
    tb.export(f"{OUT}/G00_A3_Tube_Body.stl")
    tc_print.export(f"{OUT}/G00_A3_Tube_Cap.stl")
    # assembly preview
    ta = tc.copy(); ta.apply_translation([0, 0, p["Z_COLLAR_TOP"]])
    trimesh.util.concatenate([tb, ta]).export(f"{OUT}/G00_A3_Tube_Assembly_preview.stl")
    info = {}
    for n, t in [("body", tb), ("cap", tc_print)]:
        info[n] = dict(watertight=bool(t.is_watertight), volume_cm3=round(t.volume / 1000, 1),
                       bounds=np.round(t.bounds, 2).tolist(), faces=len(t.faces))
    info["inner_length_mm"] = p["Z_COLLAR_TOP"] + p["H_CAP"] - p["FLOOR"] - p["FLOOR"]
    print(json.dumps(info, indent=1))
