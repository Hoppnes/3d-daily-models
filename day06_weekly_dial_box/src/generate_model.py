"""
G06: Weekly Dial Box
Round box for one week of supplements. 14 sets (7 days, AM and PM) stand under a
rotating lid with one window. Each set is a powder cup with a screw cap and a
vitamin cup that screws on underneath, so one pull takes out both. All parts are rigid PLA, no springs,
magnets or screws to buy.

How the click works
  The base has a ring of 14 teeth with 45 deg flanks and the lid has the same
  teeth facing down. Turning the lid makes it climb the teeth, and its own weight
  drops it into the next position. The funnel knob in the middle seats on the base
  and not on the lid, so the lid turns while the knob is fully tight. It leaves room
  for the lid to climb the teeth but not to come off. Without it, the lid lifts off.

The knob is also a funnel. Its thread is on the outside of the spout, so the
inside is smooth, and the spout fits into the neck of a bottle.

Parts: base (1), lid (1), knob (1), powder cup, cap and vitamin cup (14 of each)
Run:   python generate_model.py   writes STL files into ../model/ and checks the fit
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

# ---------------------------------------------------------------- fit settings
CLEARANCE_SLIDE = 0.20     # radial gap, cup in its pocket
CLEARANCE_ROTATE = 0.30    # radial gap, lid bore on the funnel collar
CLEARANCE_THREAD = 0.30    # radial gap, knob thread
CLEARANCE_JOINT = 0.30     # radial gap, threads between cap, powder cup and vitamin cup

# ---------------------------------------------------------------- labels
DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
HALVES = ["AM", "PM"]      # one raised dot for AM, two for PM

# ---------------------------------------------------------------- dimensions (mm)
N = 14
STEP = 360.0 / N
R_CUPS = 74.0              # circle the cups sit on

CUP_D, CUP_WALL, CUP_FLOOR = 30.4, 1.2, 1.4
VIT_DEPTH = 12.0           # free height for vitamins
VIT_WALL = 1.2             # dividers, a cross that makes 4 pockets
POWDER_BODY = 32.0         # powder cup, from rim to rim
CAP_H = 4.8                # part of the cap above the rim

# one joint for everything: two starts, 45 deg flanks, closes on a 45 deg cone
J_P, J_LEAD, J_DEPTH = 3.0, 6.0, 0.9
J_R = CUP_D / 2 - CUP_WALL                 # inner radius of the cups = root of the inner thread
J_PLUG = 5.4                               # threaded plug, up to the start of the cone
J_RIM = CUP_D / 2 - 0.3                    # cone radius at the rim
J_MALE = J_R - CLEARANCE_JOINT             # crest of the outer thread
J_LEN = J_PLUG + J_RIM - J_MALE            # plug tip to rim
J_BORE = J_MALE - J_DEPTH - 1.2            # hollow inside the plug

VIT_H = CUP_FLOOR + VIT_DEPTH + J_LEN
SET_H = VIT_H + POWDER_BODY + CAP_H

FLOOR = 1.6
WALL = 1.6
R_OUT = 92.0
BASE_H = 40.0              # height of the outer wall
POCKET_H, POCKET_WALL = 14.0, 1.6

Z_RIM = FLOOR + SET_H      # top of the caps, the lid rests here
SEAT_GAP = 0.20            # teeth never bottom out, so the lid closes on the caps
TOOTH_H = 2.6
TOOTH_RI, TOOTH_RO = 26.0, 32.0
TOOTH_SIDE = 0.05          # taken off each side of a tooth
RIB = 1.6

LID_T = 2.4
SKIRT_WALL, SKIRT_GAP = 1.8, 0.6
WIN_W, WIN_RI = 33.0, 45.0 # window width and its inner end

TH_D, TH_P, TH_DEPTH = 20.4, 3.0, 1.2     # funnel thread, right hand, 60 deg
TH_LEAD = 6.0                              # two starts, two turns to take it out
Z_LID_TOP = Z_RIM + LID_T
TOWER_R = 14.0             # threaded socket in the middle of the base
TOWER_TOP = Z_RIM - 0.6
SOCKET = 14.0              # threaded depth
LIFT = 3.2                 # free height above the closed lid, the teeth need 2.4
COLLAR_R = 12.5            # smooth collar, the lid turns on it and it seats on the socket
COLLAR_H = Z_LID_TOP + LIFT - TOWER_TOP
TH_L = 12.0                # threaded length below the collar
SPOUT_L, SPOUT_BORE = COLLAR_H + TH_L, 14.8
KNOB_Z = Z_LID_TOP + LIFT  # shoulder of the funnel when it is screwed in
KNOB_R, KNOB_H = 23.4, 23.0                # funnel above the shoulder
FUNNEL_WALL = 2.6                          # measured horizontally
FUNNEL_SLOPE = 55.0                        # degrees from horizontal
SHOULDER_R = 17.0          # flat ring that keeps the lid from coming off

TEXT_H, SUB_H, TEXT_D = 8.0, 5.5, 0.8
SEG = 192
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model")


# ---------------------------------------------------------------- helpers
def cyl(r, h, z=0.0, seg=SEG):
    return Manifold.cylinder(h, r, r, seg).translate((0, 0, z))


def revolve(pts, seg=SEG):
    return CrossSection([np.asarray(pts, float)]).revolve(seg)


def polar(r, deg):
    a = np.radians(deg)
    return r * np.cos(a), r * np.sin(a)


def cup_angle(i):
    """Position 0 (MON AM) is at the front, the week runs left to right."""
    return -90.0 + i * STEP


def thread_section(offset=0.0, n=180):
    flank = TH_DEPTH * np.tan(np.radians(30))
    flat = (TH_P - 2 * flank) / 2
    rmax, rmin = TH_D / 2, TH_D / 2 - TH_DEPTH
    u = np.linspace(0, TH_LEAD, n, endpoint=False)
    r = np.interp(u % TH_P, [0, flat, flat + flank, 2 * flat + flank, TH_P],
                  [rmin, rmin, rmax, rmax, rmin]) + offset
    th = u / TH_LEAD * 2 * np.pi
    return CrossSection([np.c_[r * np.cos(th), r * np.sin(th)]])


def thread(length, offset=0.0):
    turns = length / TH_LEAD
    return thread_section(offset).extrude(length, n_divisions=int(turns * 48),
                                          twist_degrees=360 * turns)


def text_cs(s, height):
    fp = FontProperties(family="DejaVu Sans", weight="bold")
    k = height / TextPath((0, 0), "H", size=1.0, prop=fp).get_extents().height
    polys = [np.asarray(p) * k for p in TextPath((0, 0), s, size=1.0, prop=fp).to_polygons()
             if len(p) >= 3]
    # TrueType outlines run clockwise and holes run the other way
    polys = [p[::-1] for p in polys]
    lo = np.min([p.min(0) for p in polys], 0)
    hi = np.max([p.max(0) for p in polys], 0)
    return CrossSection([p - (lo + hi) / 2 for p in polys])


def on_wall(cs, deg, z):
    """Wrap a flat outline around the outside of the base wall."""
    m = cs.extrude(TEXT_D + 0.4).refine_to_length(1.2)

    def bend(p):
        a = np.radians(deg) + p[0] / R_OUT
        r = R_OUT - 0.4 + p[2]
        return [r * np.cos(a), r * np.sin(a), z + p[1]]
    return m.warp(bend)


def tooth(centre_deg):
    """One tooth pointing up, tip at z = 0, root at z = -TOOTH_H."""
    pts = []
    for r in (TOOTH_RI, TOOTH_RO):
        q = 2 * np.pi * r / N / 4 - TOOTH_SIDE
        for hw, z in ((q - TOOTH_H / 2, 0), (q + TOOTH_H / 2, -TOOTH_H),
                      (q + TOOTH_H / 2, -TOOTH_H - 0.5)):
            for s in (-1, 1):
                a = np.radians(centre_deg) + s * hw / r
                pts.append((r * np.cos(a), r * np.sin(a), z))
    return Manifold.hull_points(np.array(pts))


# ---------------------------------------------------------------- parts
def joint_thread(rmax, z0, z1, n=96):
    """Thread solid with crest radius rmax. Its phase depends on z only (0 = plug tip)."""
    flat = (J_P - 2 * J_DEPTH) / 2
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    u = (th / (2 * np.pi) * J_LEAD) % J_P
    k = [0, flat, flat + J_DEPTH, 2 * flat + J_DEPTH, J_P]
    r = np.interp(u, k, [rmax - J_DEPTH] * 2 + [rmax] * 2 + [rmax - J_DEPTH])
    turns = (z1 - z0) / J_LEAD
    return CrossSection([np.c_[r * np.cos(th), r * np.sin(th)]]).extrude(
        z1 - z0, n_divisions=max(2, int(turns * 48)), twist_degrees=360 * turns) \
        .rotate((0, 0, 360 * z0 / J_LEAD)).translate((0, 0, z0))


def plug(top):
    """Outer half of the joint, tip at z = 0, with a plain body up to z = top."""
    rmin = J_MALE - J_DEPTH
    R = CUP_D / 2
    core = revolve([(0, 0), (rmin - 0.4, 0), (rmin, 0.4), (rmin, J_PLUG - J_DEPTH),
                    (R, J_PLUG - J_MALE + R), (R, top), (0, top)], 96)
    keep = revolve([(0, 0), (rmin - 0.2, 0), (J_MALE + 0.2, J_DEPTH + 0.4), (J_MALE + 0.2, J_PLUG + 0.3),
                    (0, J_PLUG + 0.3)], 96)
    return core + (joint_thread(J_MALE, 0, J_PLUG + 0.2) ^ keep)


def bore(rim, z_low, low):
    """Inner half of the joint as a cutter. low = profile points from the axis up to radius J_R."""
    z0 = rim - J_LEN
    rmin = J_R - J_DEPTH
    c = revolve(low + [(J_R, z0 - 0.2), (rmin, z0 - 0.2 + J_DEPTH), (0, z0 - 0.2 + J_DEPTH)], 96)
    c += joint_thread(J_R, -0.2, J_LEN + 0.2).translate((0, 0, z0))
    c += revolve([(0, rim - (J_RIM - rmin)), (rmin, rim - (J_RIM - rmin)), (J_RIM, rim),
                  (J_RIM, rim + 1), (0, rim + 1)], 96)
    return c


def make_vitamin_cup():
    R = CUP_D / 2
    body = revolve([(0, 0), (R - 0.6, 0), (R, 0.6), (R, VIT_H), (0, VIT_H)], 96)
    f = CUP_FLOOR
    cup = body - bore(VIT_H, f, [(0, f), (J_R - 1, f), (J_R, f + 1)])
    # the cross stops 0.3 below the powder cup, so that one can turn freely above it
    for a in (45, 135) if VIT_WALL else ():
        cup += Manifold.cube((2 * J_R + 1, VIT_WALL, VIT_DEPTH - 0.3 + 0.5)) \
            .translate((-J_R - 0.5, -VIT_WALL / 2, f - 0.5)).rotate((0, 0, a))
    return cup


def make_powder_cup():
    """z = 0 is the tip of the threaded plug. The powder space reaches down into the plug."""
    rim = J_LEN + POWDER_BODY
    f = CUP_FLOOR
    zc = J_PLUG - J_DEPTH + 1.2
    return plug(rim) - bore(rim, f, [(0, f), (J_BORE - 1, f), (J_BORE, f + 1), (J_BORE, zc),
                                     (J_R, zc + J_R - J_BORE)])


def make_cap():
    """z = 0 is the tip of the threaded plug."""
    top = J_LEN + CAP_H
    c = plug(top) - cyl(J_BORE, top - 1.6 + 1, -1, 96)
    for i in range(20):                                      # grip grooves
        x, y = polar(CUP_D / 2 + 0.5, i * 18)
        c -= cyl(1.0, CAP_H, J_LEN + 0.8, 24).translate((x, y, 0))
    return c


def make_set():
    """One closed set standing on z = 0: vitamin cup, powder cup, cap."""
    z1 = VIT_H - J_LEN
    return [make_vitamin_cup(), make_powder_cup().translate((0, 0, z1)),
            make_cap().translate((0, 0, z1 + POWDER_BODY))]


def make_base():
    e = 0.4                                                  # elephant foot chamfer
    body = revolve([(0, 0), (R_OUT - e, 0), (R_OUT, e), (R_OUT, BASE_H),
                    (R_OUT - WALL, BASE_H), (R_OUT - WALL, FLOOR), (0, FLOOR)])
    # tooth ring: a thin tube that widens inwards at 45 deg, so it needs no support
    root = Z_RIM - SEAT_GAP - TOOTH_H
    grow = (TOOTH_RO - WALL) - TOOTH_RI
    body += revolve([(TOOTH_RO - WALL, 0.5), (TOOTH_RO, 0.5), (TOOTH_RO, root),
                     (TOOTH_RI, root), (TOOTH_RI, root - 1.2),
                     (TOOTH_RO - WALL, root - 1.2 - grow)])
    for i in range(N):
        body += tooth(cup_angle(i)).translate((0, 0, Z_RIM - SEAT_GAP))
    # threaded socket for the funnel, tied to the ring by four ribs
    z0 = TOWER_TOP - 3
    body += cyl(TOWER_R, TOWER_TOP - 0.5, 0.5)
    for k in range(4):
        body += Manifold.cube((TOOTH_RO - WALL / 2, RIB, z0 - 1.0 - 0.5)) \
            .translate((0, -RIB / 2, 0.5)).rotate((0, 0, 45 + 90 * k))
    c = CLEARANCE_THREAD
    rin = TH_D / 2 + c
    body -= cyl(rin - TH_DEPTH, TOWER_TOP, FLOOR)
    body -= thread(SOCKET + 1, c).translate((0, 0, TOWER_TOP - SOCKET))
    body -= revolve([(0, TOWER_TOP - TH_DEPTH), (rin - TH_DEPTH, TOWER_TOP - TH_DEPTH),
                     (rin + 0.4, TOWER_TOP + 0.4), (0, TOWER_TOP + 0.4)])
    # pockets
    rp = CUP_D / 2 + CLEARANCE_SLIDE
    for i in range(N):
        x, y = polar(R_CUPS, cup_angle(i))
        body += cyl(rp + POCKET_WALL, POCKET_H - 0.5, 0.5, 96).translate((x, y, 0))
    for i in range(N):
        x, y = polar(R_CUPS, cup_angle(i))
        body -= revolve([(0, FLOOR), (rp, FLOOR), (rp, POCKET_H - 0.8), (rp + 1.0, POCKET_H + 0.2),
                         (0, POCKET_H + 0.2)], 96).translate((x, y, 0))
    # raised day labels
    for i in range(N):
        a = cup_angle(i)
        body += on_wall(text_cs(DAYS[i // 2], TEXT_H), a, 28.0)
        dx = np.degrees(6.0 / R_OUT)
        body += on_wall(text_cs(HALVES[i % 2], SUB_H), a - dx, 16.0)
        for d in ([8.0] if i % 2 == 0 else [6.0, 12.0]):
            body += on_wall(CrossSection.circle(2.0, 32).translate((d, 0)), a, 16.0)
    return body


def make_lid():
    """In assembly position: underside at Z_RIM, window at the front."""
    zs = BASE_H + SKIRT_GAP
    e = 0.6
    lid = revolve([(0, Z_RIM), (R_OUT - SKIRT_WALL, Z_RIM), (R_OUT - SKIRT_WALL, zs), (R_OUT, zs),
                   (R_OUT, Z_LID_TOP - e), (R_OUT - e, Z_LID_TOP), (0, Z_LID_TOP)])
    for k in range(56):                                      # grip ribs
        x, y = polar(R_OUT - 0.2, k * 360 / 56)
        lid += cyl(1.0, Z_LID_TOP - 1.2 - zs, zs, 24).translate((x, y, 0))
    for i in range(N):                                       # teeth pointing down
        t = tooth(0).rotate((180, 0, 0)).rotate((0, 0, cup_angle(i) + STEP / 2))
        lid += t.translate((0, 0, Z_RIM - TOOTH_H))
    lid -= cyl(COLLAR_R + CLEARANCE_ROTATE, 20, Z_RIM - 5)
    # window, open at the outer edge so two fingers can reach the cup
    win = CrossSection.square((WIN_W, 80)).translate((-WIN_W / 2, WIN_RI + WIN_W / 2)) \
        + CrossSection.circle(WIN_W / 2, 96).translate((0, WIN_RI + WIN_W / 2))
    lid -= win.extrude(Z_LID_TOP + 5).rotate((0, 0, 180))
    tri = CrossSection([np.array([(-5, -30), (0, -38), (5, -30)], float)])
    lid -= tri.extrude(2).translate((0, 0, Z_LID_TOP - 0.6))
    return lid


def make_knob():
    """Funnel knob in its own frame: z = 0 is the shoulder above the lid."""
    t = np.tan(np.radians(FUNNEL_SLOPE))
    ri, rm = SPOUT_BORE / 2, KNOB_R - FUNNEL_WALL
    z_in = 1.0 + (rm - ri) * t                               # top of the inner cone
    z_out = 1.0 + (SHOULDER_R - FUNNEL_WALL - ri) * t        # outside leaves the shoulder
    rmin = TH_D / 2 - TH_DEPTH
    k = revolve([(0, -COLLAR_H), (COLLAR_R - 0.4, -COLLAR_H), (COLLAR_R, -COLLAR_H + 0.4), (COLLAR_R, 0),
                 (SHOULDER_R, 0), (SHOULDER_R, z_out), (KNOB_R, z_in),
                 (KNOB_R, KNOB_H - 0.6), (KNOB_R - 0.6, KNOB_H), (0, KNOB_H)])
    for i in range(24):                                      # grip grooves on the lip
        x, y = polar(KNOB_R + 1.2, i * 15)
        k -= cyl(2.2, KNOB_H, z_in - 5, 32).translate((x, y, 0))
    for i in range(4):                                       # air channels, for use on a bottle
        k -= Manifold.cube((SHOULDER_R + 1, 2.0, 1.6)).translate((0, -1.0, -COLLAR_H - 0.8)).rotate((0, 0, 45 + 90 * i))
    keep = revolve([(0, -SPOUT_L), (rmin - 0.2, -SPOUT_L), (TH_D / 2 + 0.2, -SPOUT_L + TH_DEPTH + 0.4),
                    (TH_D / 2 + 0.2, 1.2 - COLLAR_H), (0, 1.2 - COLLAR_H)])
    k += (thread(TH_L + 0.5).translate((0, 0, -SPOUT_L)) + cyl(rmin, TH_L + 1.2, -SPOUT_L)) ^ keep
    return k - revolve([(0, -SPOUT_L - 1), (ri, -SPOUT_L - 1), (ri, 1.0), (rm, z_in), (rm, KNOB_H + 1), (0, KNOB_H + 1)])


# ---------------------------------------------------------------- assembly and checks
def knob_at(base_z, knob):
    """Turn the funnel so its thread is in phase with the socket at this height."""
    dz = (base_z - SPOUT_L) - (TOWER_TOP - SOCKET)
    return knob.rotate((0, 0, 360 * dz / TH_LEAD)).translate((0, 0, base_z))


def clash(a, b):
    return (a ^ b).volume()


def check(base, lid, knob):
    vit, powder, cap = make_set()
    one = vit + powder + cap
    cups = [one.translate((*polar(R_CUPS, cup_angle(i)), FLOOR)) for i in range(N)]
    allcups = Manifold.batch_boolean(cups, __import__("manifold3d").OpType.Add)
    res = {}
    res["powder cup screwed on vitamin cup"] = clash(vit, powder)
    res["cap screwed on powder cup"] = clash(powder, cap)
    res["sets in pockets"] = clash(base, allcups)
    res["closed lid on base"] = clash(base, lid)
    res["closed lid on caps"] = clash(lid, allcups)
    seat = knob_at(KNOB_Z, knob)
    res["funnel screwed in, in socket"] = clash(base, seat)
    res["funnel screwed in, on closed lid"] = clash(lid, seat)
    res["lid lifting off without the funnel"] = max(
        clash(lid.translate((0, 0, z)), base + allcups) for z in (1, 5, 15, 30, 60))
    assert clash(base, seat.translate((0, 0, 1.5))) > 1, "thread must hold the funnel"
    assert clash(lid.translate((0, 0, LIFT + 0.2)), seat) > 1, "funnel must hold the lid"
    lift = TOOTH_H - SEAT_GAP + 0.05
    res["lid turning over the teeth"] = max(
        clash(lid.rotate((0, 0, a)).translate((0, 0, lift)), base + allcups + seat)
        for a in np.linspace(0, STEP, 13))
    play = 0.0
    while clash(lid.rotate((0, 0, play + 0.05)), base) < 1e-3 and play < 5:
        play += 0.05
    out = lid.rotate((0, 0, play))
    res["lifting a set out, lid off centre"] = max(
        clash(out, cups[0].translate((0, 0, z))) for z in (1, 5, 15, 30, 50, 70))
    for k, v in res.items():
        print(f"  {k:36s} overlap {v:8.4f} mm3")
        assert v < 0.3, k
    assert clash(lid.rotate((0, 0, STEP / 2)), base) > 1, "teeth must hold the lid"
    assert clash(vit, powder.translate((0, 0, 1.0))) > 1, "threads must hold the vitamin cup"
    print(f"  lift needed to turn {TOOTH_H - SEAT_GAP:.2f} mm, the funnel leaves {LIFT:.2f} mm")
    print(f"  lid play {play:.2f} deg each way = {np.radians(play) * R_CUPS:.2f} mm at the cups")


def powder_ml():
    """Volume under the cap of a closed set."""
    rim = J_LEN + POWDER_BODY
    space = (cyl(J_R + 0.5, rim - J_LEN - 0.1, 0.1) - make_powder_cup()).decompose()
    return max(space, key=lambda m: m.volume()).volume() / 1000


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts))


def main():
    os.makedirs(OUT, exist_ok=True)
    base, lid, knob = make_base(), make_lid(), make_knob()
    print("fit checks")
    check(base, lid, knob)
    flip = lambda m, z: m.rotate((180, 0, 0)).translate((0, 0, z))
    singles = {"G06_Powder_Cup": make_powder_cup(), "G06_Vitamin_Cup": make_vitamin_cup(),
               "G06_Cap": flip(make_cap(), J_LEN + CAP_H)}
    parts = {"G06_Base": base, "G06_Lid": flip(lid, Z_LID_TOP), "G06_Funnel_Knob": flip(knob, KNOB_H), **singles}
    for name, m in singles.items():
        plate = Manifold()
        for i in range(14):
            plate += m.translate(((i % 4) * 35, (i // 4) * 35, 0))
        parts[name + "s_Plate_x14"] = plate
    print("parts, in print orientation")
    for name, m in parts.items():
        tm = to_trimesh(m)
        assert m.status().name == "NoError" and tm.is_watertight, name
        n = len(m.decompose())
        assert n == (14 if "x14" in name else 1), (name, n)
        assert abs(tm.bounds[0][2]) < 1e-3, name
        tm.export(os.path.join(OUT, name + ".stl"))
        print(f"  {name:20s} {tm.volume/1000:7.1f} cm3  {tm.volume/1000*1.24:6.1f} g solid  "
              f"{np.round(tm.extents, 2)}")
    ml = powder_ml()
    r1 = (J_R - VIT_WALL / np.sqrt(2)) / (1 + np.sqrt(2))
    print(f"  one vitamin pocket {(np.pi*J_R**2 - 4*J_R*VIT_WALL + VIT_WALL**2)*VIT_DEPTH/4000:.1f} ml, "
          f"largest round tablet lying flat D{2*r1:.1f}")
    print(f"  powder space {ml:.1f} ml, vitamin space D{2*J_R:.1f} x {VIT_DEPTH:.0f}, "
          f"mouth D{2*(J_R-J_DEPTH):.1f}, set {SET_H:.1f} high")


if __name__ == "__main__":
    main()
