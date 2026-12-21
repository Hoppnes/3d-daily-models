# G00: A3 Paper Carrying Tube with Screw Cap

A small tube in two parts for carrying rolled A3 drawings in a bag. You roll the sheet along its long edge, slide it into the bottom body and screw the top cap on like a bottle cap. It prints on a Creality Ender 3 V3 with a 0.4 mm nozzle and needs no supports.

This was day 00 of my daily 3D model series, a trial day.

| Exploded | Assembled |
|---|---|
| ![Exploded view](images/G00_A3_Tube_exploded.png) | ![Assembled view](images/G00_A3_Tube_assembled.png) |

## Today's need

I had to hand in a technical drawing at my university. It was a single A3 sheet of 90 g/m² paper and I had no other copy. I was taking it there by public transport, where a loose sheet or a folder gets bent or crushed easily in the crowd, and any damage would have been permanent. The project tubes I could buy were too big for my bag. So I designed this tube and printed it the same day. The drawing stays rolled inside a rigid case, the screw cap keeps it closed and the whole tube fits in my bag.

## Main specs

| | |
|---|---|
| Capacity | up to 10 rolled A3 sheets (297 × 420 mm) |
| Inner diameter | Ø40 mm |
| Usable inner length | 302.8 mm (the short edge of A3 is 297 mm) |
| Outer diameter | Ø43.2 mm at the body, Ø50 mm at the joint |
| Closed length | 306 mm |
| Wall thickness | 1.6 mm, which is 4 lines with a 0.4 mm nozzle |
| Thread | Trapezoidal, Ø45.2 with 4 mm pitch, right hand, single start, about 3 turns |
| Thread clearance | 0.4 mm radial |
| Parts | 2 (bottom body 190 mm, top cap 130 mm) |
| Weight | about 100 g of PLA |

## Files

```
day00_a3_paper_tube/
├── stl/
│   ├── G00_A3_Tube_Body.stl              # part 1, already in print orientation
│   ├── G00_A3_Tube_Cap.stl               # part 2, already in print orientation (upside down)
│   └── G00_A3_Tube_Assembly_preview.stl  # assembled, only for viewing, do not print
├── drawings/
│   ├── G00_A3_Tube_Drawing_EN.pdf        # A3 technical drawing (vector)
│   └── G00_A3_Tube_Drawing_EN.png
├── images/                               # renders for this README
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
| Slicer profile | Creality Print, Ender 3 V3 0.4 nozzle speed profile |
| Material | PLA or PETG (PETG is better if you carry it in a bag) |
| Layer height | 0.24 to 0.28 mm |
| Walls | 4 (a solid 1.6 mm wall) |
| Infill | 10% |
| Supports | none |
| Orientation | Body standing on its base, cap upside down on its closed end. The STLs are already oriented. |
| Z seam | Aligned to the back or random, so the thread stays smooth |

Both parts fit on the bed together, so you can print them in one job.

If the cap is too tight, set XY compensation to −0.1 mm or scale the cap to 100.5%. If it is too loose, lower `CLR` in `build_model.py` and build the model again.

## Assembly and use

1. Roll the A3 sheets along the long edge so the roll is 297 mm tall.
2. Slide the roll into the bottom body.
3. Put the cap over the paper that sticks out and screw it on clockwise, about 3 turns, until it sits on the collar.

## Technical drawing

[`drawings/G00_A3_Tube_Drawing_EN.pdf`](drawings/G00_A3_Tube_Drawing_EN.pdf) has the assembly view, section A-A of the assembly, sections of both parts at 1:2, a 5:1 detail of the thread profile, an exploded isometric view, notes and the title block.

![Technical drawing](drawings/G00_A3_Tube_Drawing_EN.png)

## Design notes

- The thread profile is trapezoidal with flanks at 45° or less to the axis, so both the inner and outer thread print without supports in their print orientation.
- The cap stops on a collar on the body, so the closing force goes into the collar and not into the thread.
- A 0.6 mm chamfer at the base deals with elephant's foot, and every shoulder has a 45° chamfer.
- The cap has 20 shallow grooves (R0.9) around it for grip.
- The 1.6 mm wall is an exact multiple of the 0.4 mm line width, so it prints solid with no gaps.

## Building the model again

All the geometry is parametric. The dimensions are in the `P` dictionary in `src/build_model.py`.

```bash
cd src
pip install -r requirements.txt
python build_model.py      # writes ../stl/*.stl
python draw_drawing.py     # writes ../drawings/*.pdf and *.png
python render_preview.py   # writes ../images/*.png
```

Made with [manifold3d](https://github.com/elalish/manifold) for geometry and booleans, [trimesh](https://trimesh.org) for STL export and matplotlib for the drawing.

---

Designed by Hoppnes, Industrial Design, Istanbul Beykent University, December 2026
