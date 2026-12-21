# Day 03: SKÅDIS Manga Pocket for One Book

A pocket for the IKEA SKÅDIS pegboard that holds one volume of the German edition of "Climber" (40 × 145 × 210 mm).
I made it from my own SKÅDIS manga shelf for 4 books (v1). I changed the size of the pocket and made the side walls taller. The hooks are the same as on v1, so it hangs on the pegboard the same way.

![Technical drawing](drawings/G03_Skadis_Manga_Pocket_Drawing_EN.png)

## Today's need

My girlfriend gave me a volume of the German edition of Climber as a gift, and she wanted me to hang it on my SKÅDIS pegboard. My manga shelf (v1) didn't work for it. The book is 145 mm wide but the v1 pocket is only 115 mm deep, and a single 40 mm book would sit loose in its 80 mm wide pocket. So I made a pocket just for this book. It holds the book snugly with the spine facing out, and it uses the same hooks as v1.

## Specs

| | v1, 4 books | G03, one book |
|---|---|---|
| Outer size (W × D × H) | 90 × 130 × 117.2 mm | 51 × 160.5 × 117.2 mm |
| Inner pocket (W × D) | 80 × 115 mm | 41 × 145.5 mm |
| Side wall height | 50 mm | 75 mm |
| Wall, base and back plate | 5, 2 and 5 mm | 5, 2 and 5 mm |
| Hooks | 4 SKÅDIS hooks, 40 × 40 mm apart | same |

- Book: 40 mm thick, 145 mm wide and 210 mm tall. It stands upright with the spine at the front.
- Clearance: 0.5 mm on each side of the book's thickness and 0.5 mm in depth. The front is open.

## Printing

| Setting | Value |
|---|---|
| Printer | Creality Ender 3 V3, 0.4 mm nozzle |
| Material | PLA |
| Layer height | 0.2 mm |
| Perimeters | 4 |
| Infill | 20% or more |
| Orientation | Standing on its base, as modelled |

The book sticks out about 15 cm from the pegboard, so don't go below these perimeter and infill values.

## Files

```
day03_skadis_manga_pocket/
├── README.md
├── models/
│   └── G03_Skadis_Manga_Pocket.stl              # ready to print
├── drawings/
│   ├── G03_Skadis_Manga_Pocket_Drawing_EN.pdf   # A3, ISO first angle projection, 1:2
│   └── G03_Skadis_Manga_Pocket_Drawing_EN.png
└── source/
    ├── G03_Skadis_Manga_Shelf_v1_4_Books.stl    # the v1 shelf for 4 books
    ├── build.py      # turns v1 into the pocket for one book (parametric)
    └── drawing.py    # makes the technical drawing
```

## Building it for another book

```bash
pip install trimesh manifold3d numpy matplotlib
python source/build.py source/G03_Skadis_Manga_Shelf_v1_4_Books.stl models/G03_Skadis_Manga_Pocket.stl
python source/drawing.py models/G03_Skadis_Manga_Pocket.stl drawings/G03_Skadis_Manga_Pocket_Drawing_EN
```

For a different book, change `BOOK_THICKNESS`, `BOOK_WIDTH` and `WALL_HEIGHT` at the top of `build.py`.
The dimensions on the technical drawing are written for this book, so change them in `drawing.py` as well.

## Credits

My own design, made on 18.12.2026.

IKEA and SKÅDIS are trademarks of Inter IKEA Systems B.V. This project has no connection to IKEA.
