"""Hello Kitty Shelf – lowered shelves remix (Day 04).

Rebuilds the two middle shelves of the shelf body inside a 3MF project.
Usage:  python edit_shelves.py input.3mf output_body.stl [upper_shift_mm] [gap_mm]
        upper_shift_mm : how far the upper shelf moves down, printed size (default 5.0)
        gap_mm         : clear gap between the shelves, printed size (default 71.5)
Requires: numpy, trimesh, shapely, manifold3d, lxml
"""
import sys, zipfile, io, numpy as np, trimesh, manifold3d as mf
from lxml import etree
from shapely.geometry import box, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

NS = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
SCALE = float(np.hypot(0.599593661, 0.709444468))  # uniform scale used by the project (0.9289)
T, Z0, Z1 = 5.0, -30.0, 25.0                       # shelf thickness and depth, model units
UP_BOT0 = 28.814                                   # original upper-shelf underside, model units

def load_body(path3mf):
    raw = zipfile.ZipFile(path3mf).read('3D/Objects/object_2.model')
    root = etree.parse(io.BytesIO(raw)).getroot()
    o = [o for o in root.iterfind('.//m:object', NS) if o.get('id') == '1'][0]
    V = [[float(v.get(a)) for a in 'xyz'] for v in o.iterfind('.//m:vertex', NS)]
    F = [[int(f.get(a)) for a in ('v1', 'v2', 'v3')] for f in o.iterfind('.//m:triangle', NS)]
    return trimesh.Trimesh(np.array(V), np.array(F))

def section(m, z):
    p, _ = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).to_2D(to_2D=np.eye(4))
    return unary_union(p.polygons_full)

def extrude(poly, z0, z1):
    out = None
    for p in getattr(poly, 'geoms', [poly]):
        p = orient(p.buffer(0), 1.0)
        rings = [np.array(p.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in p.interiors]
        e = mf.Manifold.extrude(mf.CrossSection([r.tolist() for r in rings]), z1 - z0).translate([0, 0, z0])
        out = e if out is None else out + e
    return out

def main():
    src, dst = sys.argv[1], sys.argv[2]
    shift = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
    gap = float(sys.argv[4]) if len(sys.argv) > 4 else 71.5
    m = load_body(src)
    with_shelves, rim_only = section(m, 0), section(m, 27)        # shelves stop at z = 25
    old = [g for g in with_shelves.difference(rim_only).geoms if g.area > 400]   # the two bars
    cut = unary_union([g.buffer(0.05, join_style=2) for g in old]).difference(rim_only)
    cavity = max((Polygon(i) for i in rim_only.interiors), key=lambda p: p.area)
    up_bot = UP_BOT0 - shift / SCALE
    lo_top = up_bot - gap / SCALE
    def bar(y0):
        g = box(-200, y0, 200, y0 + T).intersection(cavity.buffer(0.4, join_style=2))
        return max(getattr(g, 'geoms', [g]), key=lambda p: p.area)
    body = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32),
                               tri_verts=np.asarray(m.faces, np.uint32)))
    body = body - extrude(cut, -31, 26)
    for y0 in (up_bot, lo_top - T):
        body = body + extrude(bar(y0), Z0, Z1)
    r = body.to_mesh()
    trimesh.Trimesh(np.asarray(r.vert_properties)[:, :3], np.asarray(r.tri_verts)).export(dst)
    print(f'upper shelf underside y={up_bot:.3f}, lower shelf top y={lo_top:.3f} (model units)')

if __name__ == '__main__':
    main()
