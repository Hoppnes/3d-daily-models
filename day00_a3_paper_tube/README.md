# G00 – A3 Paper Carrying Tube (Screw Cap)

A compact, two-part tube for carrying rolled A3 drawings in a bag. The A3 sheet is rolled along its long edge, slid into the bottom body, and the top cap is screwed on like a bottle cap. Designed to print on a **Creality Ender 3 V3** with a **0.4 mm nozzle**, without supports.

*Day 00 (trial) of my daily 3D model series.*

| Exploded | Assembled |
|---|---|
| ![Exploded view](images/G00_A3_Tube_exploded.png) | ![Assembled view](images/G00_A3_Tube_assembled.png) |

## Today's need

I had to hand in a technical drawing at my university: a single A3 sheet of 90 g/m² paper, and the only copy, with no backup to fall back on. I was taking it there by public transport, where a loose sheet or a folder easily gets bent, creased or crushed in the crowd, and any damage to the drawing would have been permanent. Ready-made project tubes were too big to carry in my bag. So I designed this tube to be printed the same day: the drawing stays rolled inside a rigid case, the screw cap keeps it shut, and the whole tube fits in my bag.

## Key specs

| | |
|---|---|
| Capacity | up to 10 sheets of A3 (297 × 420 mm), rolled |
| Inner diameter | Ø40 mm |
| Usable inner length | 302.8 mm (A3 short edge = 297 mm) |
| Outer diameter | Ø43.2 mm body · Ø50 mm at the joint |
| Overall length (closed) | 306 mm |
| Wall thickness | 1.6 mm (= 4 lines with a 0.4 mm nozzle) |
| Thread | Trapezoidal Ø45.2 × 4 mm pitch, right-hand, single-start, ~3 turns |
| Thread clearance | 0.4 mm radial |
| Parts | 2 (bottom body 190 mm, top cap 130 mm) |
| Mass | ~100 g PLA |

## Files

```
day00_a3_paper_tube/
├── stl/
│   ├── G00_A3_Tube_Body.stl              # part 1 – already in print orientation
│   ├── G00_A3_Tube_Cap.stl               # part 2 – already in print orientation (inverted)
│   └── G00_A3_Tube_Assembly_preview.stl  # assembled, for viewing only (do not print)
├── drawings/
│   ├── G00_A3_Tube_Drawing_EN.pdf        # A3 technical drawing (vector)
│   └── G00_A3_Tube_Drawing_EN.png
├── images/                               # README renders
└── src/                                  # parametric Python source
    ├── build_model.py
    ├── draw_drawing.py
    ├── render_preview.py
    └── requirements.txt
```

## Print settings

| Setting | Value |
|---|---|
| Printer | Creality Ender 3 V3, 0.4 mm nozzle |
| Slicer profile | Creality Print "Ender-3 V3 – 0.4 nozzle" (speed) |
| Material | PLA or PETG (PETG recommended for carrying in a bag) |
| Layer height | 0.24–0.28 mm |
| Walls | 4 (solid 1.6 mm wall) |
| Infill | 10% |
| Supports | none |
| Orientation | Body upright (base on bed) · Cap inverted (closed end on bed) – STLs are already oriented |
| Z-seam | Aligned to back or random (keeps the thread smooth) |

Both parts fit on the bed together and can be printed in a single job.

**Fit tuning:** if the cap is too tight, set XY compensation to −0.1 mm or scale the cap to 100.5%. If it is too loose, reduce `CLR` in `build_model.py` and regenerate.

## Assembly & use

1. Roll the A3 sheet(s) along the long edge so the roll is 297 mm tall.
2. Slide the roll into the bottom body.
3. Place the cap over the protruding paper and screw it on clockwise (~3 turns) until it seats on the collar.

## Technical drawing

[`drawings/G00_A3_Tube_Drawing_EN.pdf`](drawings/G00_A3_Tube_Drawing_EN.pdf): assembly view, assembly section A-A, section views of both parts (scale 1:2), thread profile detail (scale 5:1), exploded isometric, notes and title block.

![Technical drawing](drawings/G00_A3_Tube_Drawing_EN.png)

## Design notes

- **Thread profile:** trapezoidal with flanks of ≤45° to the axis, so internal and external threads print without supports in their print orientations.
- **Collar stop:** the cap seats on a collar on the body, so closing torque goes into the collar rather than the thread.
- **Printability:** a 0.6 mm chamfer at the base counters elephant's foot, and all shoulders are 45° chamfers.
- **Grip:** 20 shallow grooves (R0.9) around the cap skirt.
- **Wall thickness:** 1.6 mm, an exact multiple of the 0.4 mm line width, so walls print solid with no infill gaps.

## Regenerating the model

All geometry is parametric (dimensions are in the `P` dictionary in `src/build_model.py`).

```bash
cd src
pip install -r requirements.txt
python build_model.py      # -> ../stl/*.stl
python draw_drawing.py     # -> ../drawings/*.pdf, *.png
python render_preview.py   # -> ../images/*.png
```

Built with [manifold3d](https://github.com/elalish/manifold) (geometry/booleans), [trimesh](https://trimesh.org) (STL export) and matplotlib (drawing).

---

Designed by **Hoppnes**, Industrial Design, Istanbul Beykent University · December 2026
