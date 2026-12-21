# Day 05: Tolerance Test Card

Drawing G05-TOL-01 (A3, 2 sheets), made on 2026-12-20.
Printer: Creality Ender 3 V3 with a 0.4 mm nozzle. Material: Hyper PLA, which is rigid.

A card the size of a credit card that I use to find out which fit clearances really work on my printer and filament, and to check printed fasteners against them.

![Sheet 1](drawings/G05_Tolerance_Test_Card_Drawing_EN_Sheet1.png)

## Today's need

A friend's robotics course project needs a lot of fasteners, so we have been printing nuts and bolts for it in batches. In every batch some parts fit and some don't, and trying each one on the robot wastes time. We needed a quick way to check printed bolts and nuts that gives the same answer every time, and this card does that. It shows which clearance gives a good fit on this printer, and we check the bolts and nuts from each batch with it before they go into the robot.

Earlier models, like the threaded cap on day 00 and the bayonet ring on day 02, used clearances I guessed. From day 06 on, every fit uses the values I measured with this card.

## Why a test card

FDM prints are never exactly to size. Holes come out smaller, outer walls come out bigger and the first layer spreads out (elephant's foot). How much depends on the printer, the nozzle, the filament and the slicer settings. Hyper PLA is rigid, so a part can't bend a little to fit. The gap either works or it doesn't. The card replaces my guess of "probably 0.2 mm" with a measured number.

## What's in it

| Part | File | What it's for |
|---|---|---|
| Tolerance card | `G05_Tolerance_Card.stl` | ID-1 card (85.60 × 53.98 × 3.00) with three test rows |
| Reference pin | `G05_Reference_Pin.stl` | Ø5.00 pin for row A |
| Reference key | `G05_Reference_Key.stl` | 4.00 × 6.00 key for row C |
| Thread bolt | `G05_Thread_Bolt.stl` | D12, 2.0 pitch, 60°, right hand |
| Thread nut bar | `G05_Thread_Nut_Bar.stl` | 3 inner threads with 0.20, 0.30 and 0.40 radial clearance |
| Full plate | `G05_Tolerance_Test_Plate.3mf` | All five parts laid out on a 220 × 220 bed |

All three rows on the card use the same clearance steps, c = 0.10, 0.15, 0.20, 0.25, 0.30, 0.40 and 0.50 mm. The value is engraved above each column, so `.25` means 0.25 mm.

- Row A, round fit: holes of Ø(5.00 + c), tested with the Ø5.00 pin.
- Row B, parts printed in place that turn: discs with a 45° diamond profile, printed inside their pockets. Here c is the gap measured at right angles to the 45° wall, so the horizontal gap is c × √2. If a disc turns freely, that gap works for hinges and other moving parts.
- Row C, flat wall fit: slots of (4.00 + c) × 8.00, tested with the 4.00 key. Use it for sliders, dovetails and tabs.
- Thread test: one bolt and three nut holes. It shows how much radial clearance a printed thread needs.

## Print settings

- Print the card flat with the top face up. Print the pin, key and bolt standing up, so their walls are printed the same way as the holes in the card. No supports.
- 0.2 mm layers, 3 walls, 0.4 mm nozzle. Don't drill, sand or clean the holes afterwards, because the point is to measure the print as it comes off the bed.
- The solid volume is about 15 g for the card and about 11 g for the four extra parts. The real weight depends on the infill.

## Reading the results

Try every fit and write it down with these letters: X = doesn't fit, P = press fit, S = slides, F = free or turns.

| c (mm) | A: pin | B: disc | C: key | Thread |
|---|---|---|---|---|
| 0.10 | | | | n/a |
| 0.15 | | | | n/a |
| 0.20 | | | | |
| 0.25 | | | | n/a |
| 0.30 | | | | |
| 0.40 | | | | |
| 0.50 | | | | n/a |

Then put the values you picked into the settings of the next models' scripts:

```python
CLEARANCE_PRESS  = ...   # smallest c in row A marked P
CLEARANCE_SLIDE  = ...   # smallest c in row A or C marked S
CLEARANCE_ROTATE = ...   # smallest c in row B that turns freely
CLEARANCE_THREAD = ...   # smallest nut that turns by hand
```

## Building it again from the source

```bash
pip install -r requirements.txt
cd src
python generate_model.py   # writes STL and 3MF to ../model/
python make_drawing.py     # writes PDF and PNG to ../drawings/
```

Every dimension is a named setting at the top of `generate_model.py`. The drawing script reads the same settings, so the model and the drawing always match. Before exporting, the model script checks that every mesh is closed and that the thread turns the right way.

## Files

```
day05_tolerance_test_card/
├── README.md
├── requirements.txt
├── model/      G05_*.stl, G05_Tolerance_Test_Plate.3mf
├── drawings/   G05_Tolerance_Test_Card_Drawing_EN.pdf (and a PNG for each sheet)
└── src/        generate_model.py, make_drawing.py
```

## Notes

- The thread is my own 60° single start profile, not ISO metric, so don't use it with metal bolts or nuts.
- The card follows the ISO/IEC 7810 ID-1 card size, so it fits in a wallet slot and I can keep it with me as a reference.
- My own design.
