# Day 03 – SKÅDIS Manga Pocket (Single Book)

A single-book pocket for the **IKEA SKÅDIS** pegboard, sized for one German-edition volume of **"Climber"** (40 × 145 × 210 mm).
This is the single-book version of my own 4-book SKÅDIS manga shelf (v1). The pocket is resized and the side walls are raised. The hooks are the same as in v1, so the part fits the pegboard the same way.

![Technical drawing](drawings/G03_Skadis_Manga_Pocket_Drawing_EN.png)

## Today's need

My girlfriend gave me a volume of the German edition of *Climber* as a gift, and she wanted me to hang it on my SKÅDIS pegboard. My 4-book manga shelf (v1) didn't fit it: the book is 145 mm wide, but the v1 pocket is only 115 mm deep, and a single 40 mm thick book would be loose in its 80 mm wide pocket. So I made a pocket for this one book. It holds the book snugly, spine to the front, and it hangs on the pegboard with the same hooks as v1.

## Specs

| | v1 – 4 books | G03 – single book |
|---|---|---|
| Outer size (W × D × H) | 90 × 130 × 117.2 mm | **51 × 160.5 × 117.2 mm** |
| Inner pocket (W × D) | 80 × 115 mm | **41 × 145.5 mm** |
| Side wall height | 50 mm | **75 mm** |
| Wall / base / back plate | 5 / 2 / 5 mm | 5 / 2 / 5 mm |
| Hooks | 4 × SKÅDIS, 40 × 40 mm pitch | same |

- Book: 40 mm thick × 145 mm wide × 210 mm tall, standing upright with the spine to the front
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
├── models/
│   └── G03_Skadis_Manga_Pocket.stl              # print-ready model
├── drawings/
│   ├── G03_Skadis_Manga_Pocket_Drawing_EN.pdf   # A3, ISO first-angle, 1:2
│   └── G03_Skadis_Manga_Pocket_Drawing_EN.png
└── source/
    ├── G03_Skadis_Manga_Shelf_v1_4_Books.stl    # v1 base model (4 books)
    ├── build.py      # resizes v1 into the single-book pocket (parametric)
    └── drawing.py    # generates the technical drawing
```

## Rebuild / customise

```bash
pip install trimesh manifold3d numpy matplotlib
python source/build.py source/G03_Skadis_Manga_Shelf_v1_4_Books.stl models/G03_Skadis_Manga_Pocket.stl
python source/drawing.py models/G03_Skadis_Manga_Pocket.stl drawings/G03_Skadis_Manga_Pocket_Drawing_EN
```

To fit a different book, edit `BOOK_THICKNESS`, `BOOK_WIDTH` and `WALL_HEIGHT` at the top of `build.py`.
The technical drawing's dimensions are written for this book, so update them in `drawing.py` too.

## Credits

Original design by **Hoppnes**, 18.12.2026. Not a remix.

IKEA and SKÅDIS are trademarks of Inter IKEA Systems B.V. This project is not affiliated with IKEA.
