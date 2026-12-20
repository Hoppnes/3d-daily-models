"""
G03 - SKADIS Manga Pocket (single book) - designed by Hoppnes
Derived from my own v1 SKADIS manga shelf (4 books).

Takes the v1 shelf (90 x 130 x 117.2 mm, inner pocket 80 x 115 mm,
side walls 50 mm) and resizes it for ONE book, without touching the
SKADIS hooks (40 x 40 mm pitch stays exactly the same).

Usage:
    pip install trimesh manifold3d numpy
    python source/build.py source/G03_Skadis_Manga_Shelf_v1_4_Books.stl models/G03_Skadis_Manga_Pocket.stl
"""
import sys
import numpy as np
import trimesh
import manifold3d as mf

# ---------------- parameters (mm) ----------------
BOOK_THICKNESS = 40.0     # book spine thickness  -> pocket width (X)
BOOK_WIDTH     = 145.0    # book width            -> pocket depth (Y)
CLEARANCE_X    = 1.0      # total clearance across the pocket (0.5 per side)
CLEARANCE_Y    = 0.5      # depth clearance (front is open)
WALL_HEIGHT    = 75.0     # new side wall height (v1: 50)

# v1 shelf reference values
ORIG_INNER_X, ORIG_INNER_Y, ORIG_WALL_H = 80.0, 115.0, 50.0
ORIG_WIDTH, PLATE_REAR_Y = 90.0, 120.0


def to_mf(t):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                               tri_verts=np.asarray(t.faces, np.uint32)))


def to_tm(m):
    g = m.to_mesh()
    return trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def stretch(m, axis, at, amount, lo, hi):
    """Cut model at plane axis=at, move the far side by `amount` and
    fill the gap with the extruded 1 mm cross-section (prismatic regions only)."""
    def b(a0, a1):
        lim = [[lo[0], hi[0]], [lo[1], hi[1]], [lo[2], hi[2]]]
        lim[axis] = [a0, a1]
        return box(lim[0][0], lim[0][1], lim[1][0], lim[1][1], lim[2][0], lim[2][1])
    t = [0, 0, 0]; t[axis] = amount
    near = m ^ b(lo[axis], at)
    far = (m ^ b(at, hi[axis])).translate(t)
    sl = m ^ b(at - 0.5, at + 0.5)
    sc = [1, 1, 1]; sc[axis] = amount + 1.0
    t0 = [0, 0, 0]; t0[axis] = -(at - 0.5)
    t1 = [0, 0, 0]; t1[axis] = at - 0.5
    mid = sl.translate(t0).scale(sc).translate(t1)
    return near + far + mid


def build(src_path, out_path):
    M = to_mf(trimesh.load(src_path))
    LO, HI = (-1, -1, -1), (200, 200, 200)

    # 1) narrow the pocket (X). Hooks are taken out first, re-centred afterwards.
    dX = ORIG_INNER_X - (BOOK_THICKNESS + CLEARANCE_X)
    hooks = M ^ box(20, 70, PLATE_REAR_Y - 0.2, 140, 25, 95)   # 0.2 mm root stays inside plate
    body = M - box(-1, ORIG_WIDTH + 1, PLATE_REAR_Y, 140, -1, 130)
    c = ORIG_WIDTH / 2
    left = body ^ box(-1, c - dX / 2, -1, 141, -1, 130)          # X 20..70 is prismatic
    right = (body ^ box(c + dX / 2, ORIG_WIDTH + 1, -1, 141, -1, 130)).translate([-dX, 0, 0])
    M = left + right + hooks.translate([-dX / 2, 0, 0])

    # 2) deepen the pocket (Y) - cut in the straight middle section
    dY = (BOOK_WIDTH + CLEARANCE_Y) - ORIG_INNER_Y
    M = stretch(M, 1, 60.0, dY, LO, HI)

    # 3) raise only the side walls (Z) - front R20 round is kept
    dZ = WALL_HEIGHT - ORIG_WALL_H
    W = ORIG_WIDTH - dX
    inner_y = BOOK_WIDTH + CLEARANCE_Y
    walls_box = box(-1, 5, -1, inner_y + 0.5, -1, 60) + box(W - 5, W + 1, -1, inner_y + 0.5, -1, 60)
    rest, walls = M - walls_box, M ^ walls_box
    walls = stretch(walls, 2, 20.0, dZ, LO, HI)
    M = rest + walls

    out = to_tm(M)
    assert out.is_watertight
    out.export(out_path)
    print("saved", out_path, "size", np.round(out.extents, 2), "volume cm3", round(M.volume() / 1000, 1))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
