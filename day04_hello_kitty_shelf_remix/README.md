# Day 04 – Hello Kitty Shelf: Lowered Shelves Remix

A modification of the "Hello Kitty Mini Shelf" print-in-place shelf. The two middle shelves were moved down to make a tall middle compartment. The outer envelope and print orientation were not changed.

![Technical drawing](G04_Hello_Kitty_Shelf_Remix_Drawing_EN.png)

## Changes (printed size, mm)

| Item | Original | Remix |
|---|---|---|
| Upper shelf underside (from base) | 110.09 | 105.09 (lowered 5.0) |
| Lower shelf top face (from base) | 63.65 | 33.59 (lowered 30.1) |
| Clear gap between shelves | 46.44 | **71.50** |
| Top compartment (at X−40) | 26.6 | 31.6 |
| Bottom compartment (centre) | 52.3 | 22.2 |
| Upper shelf length | ≈109.2 | ≈124.4 |
| Lower shelf length | ≈177.5 | ≈143.0 |
| Overall envelope | 230.0 × 166.7 × 55.7 | unchanged |

Shelf thickness is 4.64 mm, depth 51.09 mm, and each shelf sits 4.64 mm back from the front face, the same as the original.

## Files

| File | Description |
|---|---|
| `G04_Hello_Kitty_Shelf_Remix_Drawing_EN.pdf` / `.png` | Technical drawing G04-HKS-01 (A3, 1:1) |
| `edit_shelves.py` | Script that rebuilds the shelves inside the original 3MF project |

**No STL or 3MF is included.** The base model is published under the MakerWorld *Standard Digital File License*, which does not allow derived files to be shared. To make this remix yourself, download the original "Hello Kitty Mini Shelf" from MakerWorld and run:

```bash
pip install numpy trimesh shapely manifold3d lxml
python edit_shelves.py original.3mf G04_Hello_Kitty_Shelf_Remix_Body.stl 5 71.5
```

## Printing

- Printer: Creality Ender-3 V3 (220 × 220 bed), 0.4 mm nozzle, PLA
- Print flat with the back face on the bed. No supports.
- The part is rotated about 50° on the plate so that it fits the bed. Keep that orientation.

## Credits

The base model is "Hello Kitty Mini Shelf" by **Tinker Link** (MakerWorld). This shelf edit is a personal remix; the shelf-editing script and the technical drawing are my own work. Hello Kitty is a trademark of Sanrio.
