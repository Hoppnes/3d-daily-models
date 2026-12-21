# Day 04: Hello Kitty Shelf with Lowered Shelves (Remix)

I changed the "Hello Kitty Mini Shelf", a shelf that prints in one piece, by moving its two middle shelves down to make a tall compartment in the middle. The outer shape and the print orientation are the same as the original.

![Technical drawing](G04_Hello_Kitty_Shelf_Remix_Drawing_EN.png)

## Today's need

My girlfriend collects the Hello Kitty figures from McDonald's, and she wanted a shelf in the shape of Hello Kitty to put them on. She needed it quickly, so this time I didn't design one from scratch. I downloaded an existing model and changed it.

The middle compartment of the original shelf is only 46 mm tall, so the figures didn't fit. I moved both shelves down to give the middle compartment 71.5 mm of clear height. The outer size didn't change, so it still prints in one piece on my Ender 3 V3. I also wrote the change as a script where the shelf spacing is a setting, so anyone who needs other spacing can change it (see [Changing the shelf spacing](#changing-the-shelf-spacing)).

## Changes (printed size, mm)

| Item | Original | Remix |
|---|---|---|
| Underside of the upper shelf, from the base | 110.09 | 105.09 (5.0 lower) |
| Top of the lower shelf, from the base | 63.65 | 33.59 (30.1 lower) |
| Clear gap between the shelves | 46.44 | 71.50 |
| Top compartment (at X = −40) | 26.6 | 31.6 |
| Bottom compartment (centre) | 52.3 | 22.2 |
| Upper shelf length | about 109.2 | about 124.4 |
| Lower shelf length | about 177.5 | about 143.0 |
| Outer size | 230.0 × 166.7 × 55.7 | the same |

The shelves are 4.64 mm thick and 51.09 mm deep, and each one sits 4.64 mm behind the front face, just like the original.

## Files

| File | What it is |
|---|---|
| `G04_Hello_Kitty_Shelf_Remix_Drawing_EN.pdf` and `.png` | Technical drawing G04-HKS-01 (A3, 1:1) |
| `edit_shelves.py` | The script that rebuilds the shelves inside the original 3MF project |

There is no STL or 3MF here. The original model is published under the MakerWorld Standard Digital File License, which does not allow changed files to be shared. To make this remix yourself, download the original "Hello Kitty Mini Shelf" from MakerWorld and run:

```bash
pip install numpy trimesh shapely manifold3d lxml
python edit_shelves.py original.3mf G04_Hello_Kitty_Shelf_Remix_Body.stl 5 71.5
```

## Changing the shelf spacing

The last two arguments of `edit_shelves.py` set where the shelves go, in millimetres at printed size:

| Argument | What it does | This build |
|---|---|---|
| `upper_shift_mm` | How far the upper shelf moves down from where it was | `5` |
| `gap_mm` | Clear gap between the two shelves | `71.5` |

```bash
# example: keep the upper shelf where it was and make an 80 mm gap
python edit_shelves.py original.3mf body.stl 0 80
```

The outer shape stays the same, so a bigger gap only takes height away from the bottom compartment:

bottom compartment (centre) ≈ 103.4 − `upper_shift_mm` − `gap_mm` − 4.6

With the upper shelf 5 mm lower, a 71.5 mm gap leaves 22.2 mm and an 85 mm gap leaves 8.7 mm. Keep the gap under about 90 mm, or the lower shelf runs into the curved floor. The lower shelf gets shorter as it moves down because the head gets narrower towards the bottom, and the upper shelf gets longer as it moves down.

## Printing

- Printer: Creality Ender 3 V3 (220 × 220 bed), 0.4 mm nozzle, PLA
- Print it flat with the back face on the bed. No supports.
- The part is turned about 50° on the plate so it fits on the bed. Keep it that way.

## Credits

The original model is "Hello Kitty Mini Shelf" by Tinker Link on MakerWorld. This shelf change is my personal remix. The script that changes the shelves and the technical drawing are my own work. Hello Kitty is a trademark of Sanrio.
