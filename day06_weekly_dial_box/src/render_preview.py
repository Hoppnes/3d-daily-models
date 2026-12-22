"""Render the README images. Run after generate_model.py:  python render_preview.py"""
import os
import numpy as np
import pyvista as pv
import generate_model as g

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
BASE, LID, KNOB, CUP, VIT = "#7f97a3", "#e9e4d8", "#d9713c", "#f4f4f2", "#9fb58a"


def pd(m):
    tm = g.to_trimesh(m)
    return pv.PolyData(tm.vertices, np.c_[np.full(len(tm.faces), 3), tm.faces].ravel())


def shot(name, items, cam, size=(1600, 1100), zoom=1.0):
    p = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    p.set_background("white")
    for pos, k in (((300, -500, 600), .75), ((-500, -300, 300), .35), ((0, 500, 400), .25)):
        p.add_light(pv.Light(position=pos, intensity=k, light_type="scene light"))
    for m, c in items:
        p.add_mesh(pd(m), color=c, ambient=0.18, diffuse=0.85, specular=0.1,
                   smooth_shading=True, split_sharp_edges=True, feature_angle=25)
    p.camera_position = cam
    p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    p.screenshot(os.path.join(OUT, name))
    p.close()


def main():
    os.makedirs(OUT, exist_ok=True)
    base, lid, knob = g.make_base(), g.make_lid(), g.make_knob()
    trio = list(zip(g.make_set(), (VIT, CUP, KNOB)))

    def put(i, z=0):
        x, y = g.polar(g.R_CUPS, g.cup_angle(i))
        return [(m.translate((x, y, g.FLOOR + z)), c) for m, c in trio]

    def ring(skip=(), z=0):
        return [p for i in range(g.N) if i not in skip for p in put(i, z)]
    cam = [(130, -430, 330), (0, 0, 30), (0, 0, 1)]
    shot("G06_assembled.png", [(base, BASE), (lid, LID), (g.knob_at(g.KNOB_Z, knob), KNOB)]
         + ring(), cam, zoom=1.5)
    shot("G06_open.png", [(base, BASE)] + ring((0, 1)) + put(1, 56), [(130, -450, 330), (0, 0, 48), (0, 0, 1)],
         zoom=1.35)
    shot("G06_exploded.png", [(base, BASE), (lid.translate((0, 0, 100)), LID),
                              (g.knob_at(g.Z_LID_TOP + 140, knob), KNOB)] + ring(z=60),
         [(170, -640, 400), (0, 0, 112), (0, 0, 1)], size=(1300, 1400), zoom=1.22)
    # one set: apart, cut open, closed
    half = g.Manifold.cube((60, 60, 200)).translate((-30, -60, -10))
    items = [(m.translate((-48, 0, dz)), c) for (m, c), dz in zip(trio, (0, 12, 24))]
    items += [((m - half), c) for m, c in trio] + [(m.translate((48, 0, 0)), c) for m, c in trio]
    shot("G06_set.png", items, [(40, -300, 130), (0, 0, 42), (0, 0, 1)], zoom=1.55)
    vit, powder, cap = g.make_set()
    shot("G06_vitamin_cup.png", [(vit, VIT), (powder.translate((38, 0, 0)), CUP), (cap.translate((74, 0, 0)), KNOB)],
         [(37, -150, 190), (37, 0, 10), (0, 0, 1)], zoom=1.25)
    # funnel: from above, cut open on a bottle neck, from below
    neck = g.revolve([(10.9, -50), (12.6, -50), (12.6, -g.COLLAR_H), (10.9, -g.COLLAR_H)])
    half = g.Manifold.cube((80, 80, 200)).translate((-40, -80, -100))
    shot("G06_funnel.png", [(knob.translate((-58, 0, 0)), KNOB), (knob - half, KNOB), (neck - half, "#a9c7d8"),
                            (knob.rotate((125, 0, 0)).translate((58, 0, 0)), KNOB)],
         [(20, -260, 150), (0, 0, -6), (0, 0, 1)], zoom=1.15)
    shot("G06_lid_underside.png", [(lid.rotate((180, 0, 0)), LID)],
         [(60, 260, 320), (0, 0, -38), (0, 0, 1)], zoom=1.45)


if __name__ == "__main__":
    main()
