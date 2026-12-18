# Day 03 – SKÅDIS Manga Pocket (Single Book)

A single-book pocket for the **IKEA SKÅDIS** pegboard, sized for one German-edition volume of **"Climber"** (40 × 145 × 210 mm).
It is a remix of an existing SKÅDIS manga shelf: the pocket was resized and the side walls raised. The hooks are unchanged, so the part fits the pegboard exactly like the original.

![Technical drawing](drawings/G03_Skadis_Manga_Pocket_Drawing_EN.png)

## Specs

| | Original shelf | This remix |
|---|---|---|
| Outer size (W × D × H) | 90 × 130 × 117.2 mm | **51 × 160.5 × 117.2 mm** |
| Inner pocket (W × D) | 80 × 115 mm | **41 × 145.5 mm** |
| Side wall height | 50 mm | **75 mm** |
| Wall / base / back plate | 5 / 2 / 5 mm | 5 / 2 / 5 mm |
| Hooks | 4 × SKÅDIS, 40 × 40 mm pitch | unchanged |

- Book: 40 mm thick × 145 mm wide × 210 mm tall, standing upright, cover facing sideways, spine to the front
- Clearance: 0.5 mm on each side of the book's thickness, 0.5 mm in depth (the front is open)

## Printing

| Setting | Value |
|---|---|
| Printer | Creality Ender 3 V3, 0.4 mm nozzle |
| Material | PLA |
| Layer height | 0.2 mm |
| Perimeters | 4 |
| Infill | ≥ 20 % |
| Orientation | Standing on its base (as modelled) |

The book overhangs the pegboard by about 15 cm, so keep the perimeters and infill at or above these values.

## Files

```
day03_skadis_manga_pocket/
├── README.md
├── drawings/
│   ├── G03_Skadis_Manga_Pocket_Drawing_EN.pdf   # A3, ISO first-angle, 1:2
│   └── G03_Skadis_Manga_Pocket_Drawing_EN.png
└── source/
    ├── build.py      # resizes the original shelf STL (parametric)
    └── drawing.py    # generates the technical drawing
```

**No STL is included.** This part is derived from another designer's mesh, so only my own work (the resize script and the technical drawing) is published here. Download the original shelf from its author's page and rebuild the pocket in one step:

```bash
pip install trimesh manifold3d numpy matplotlib
python source/build.py original_shelf.stl G03_Skadis_Manga_Pocket.stl
python source/drawing.py G03_Skadis_Manga_Pocket.stl drawings/G03_Skadis_Manga_Pocket_Drawing_EN
```

To fit a different book, edit `BOOK_THICKNESS`, `BOOK_WIDTH` and `WALL_HEIGHT` at the top of `build.py`.
The technical drawing's dimensions are written for this book, so update them in `drawing.py` too.

## Credits

- Original SKÅDIS manga shelf: by its original designer (link to be added)
- Remix (pocket resize, raised walls, technical drawing): **Hoppnes**, 18.12.2026

IKEA and SKÅDIS are trademarks of Inter IKEA Systems B.V. This project is not affiliated with IKEA.
