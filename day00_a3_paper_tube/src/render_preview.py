"""G00 - A3 paper tube: preview renders for the README (images/*.png).
Usage: python render_preview.py"""
import os
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import build_model as B

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
B.SEG, B.DZ = 160, 0.15
body, cap = B.build_body(), B.build_cap()
ZT = B.P["Z_COLLAR_TOP"]
BLUE, ORANGE = (0.30, 0.55, 0.75), (0.95, 0.55, 0.25)


def render(parts, fname, az=-35, el=22, size=(5, 8)):
    a, e = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    M = Rx @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]) @ Rz
    light = np.array([-0.4, 0.6, 0.7]); light /= np.linalg.norm(light)
    polys, cols, depth = [], [], []
    for man, base in parts:
        mm = man.to_mesh()
        T = (np.asarray(mm.vert_properties)[:, :3] @ M.T)[np.asarray(mm.tri_verts)]
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        vis = n[:, 2] > 0
        T, n = T[vis], n[vis]
        sh = 0.35 + 0.65 * np.clip(n @ light, 0, 1)
        polys.append(T[:, :, :2]); depth.append(T[:, :, 2].mean(1))
        cols.append(np.clip(np.array(base)[None] * sh[:, None], 0, 1))
    P = np.concatenate(polys); C = np.concatenate(cols); o = np.argsort(np.concatenate(depth))
    fig = plt.figure(figsize=size); ax = fig.add_axes([0, 0, 1, 1])
    ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=0.05))
    ax.autoscale(); ax.set_aspect("equal"); ax.axis("off"); ax.margins(0.05)
    fig.savefig(os.path.join(IMG, fname), dpi=160, facecolor="white")
    plt.close(fig)


render([(body, BLUE), (cap.translate((0, 0, ZT + 45)), ORANGE)], "G00_A3_Tube_exploded.png")
render([(body, BLUE), (cap.translate((0, 0, ZT)), ORANGE)], "G00_A3_Tube_assembled.png")
print("ok")
