# Day 05 — Tolerance Test Card

**Series:** 3D Daily Models · **Drawing:** G05-TOL-01 (A3, 2 sheets) · **Date:** 2026-12-20
**Printer:** Creality Ender 3 V3, 0.4 mm nozzle · **Material:** Hyper PLA (rigid)

A credit-card-sized calibration and inspection tool for checking which **fit clearances** actually work on my printer and filament, and for checking printed fasteners against them.

![Sheet 1](drawings/G05_Tolerance_Test_Card_Drawing_EN_Sheet1.png)

## Today's need

A friend's robotics course project needs a large number of fasteners, so we have been series-printing nuts and bolts for it. When parts come off the printer in batches, some will fit and some won't, and checking each one by trial and error on the robot wastes time. We needed a quick, repeatable way to check the printed bolts and nuts. This card is that tool. It shows which clearance gives a reliable fit on this printer, and we use it to check the bolts and nuts from each batch before they go into the robot.

Earlier models (the threaded cap on Day 00, the bayonet ring on Day 02) used assumed clearances. From Day 06 on, every fit is based on the values measured with this card.

## Why a test card

FDM prints are not dimensionally exact. Holes print undersize, outer walls print oversize, and the first layer spreads (elephant foot). The error depends on the printer, nozzle, filament and slicer settings. Hyper PLA is rigid, so a fit cannot rely on the part flexing into place: the gap either works or it doesn't. The card turns "probably 0.2 mm" into a measured number.

## What's in it

| Part | File | Purpose |
|---|---|---|
| Tolerance card | `G05_Tolerance_Card.stl` | ID-1 card (85.60 × 53.98 × 3.00), three test rows |
| Reference pin | `G05_Reference_Pin.stl` | Ø5.00 pin for row A |
| Reference key | `G05_Reference_Key.stl` | 4.00 × 6.00 key for row C |
| Thread bolt | `G05_Thread_Bolt.stl` | D12 × P2.0, 60°, right-hand |
| Thread nut bar | `G05_Thread_Nut_Bar.stl` | 3 internal threads, radial clearance .20 / .30 / .40 |
| Full plate | `G05_Tolerance_Test_Plate.3mf` | All five parts arranged for a 220 × 220 bed |

All three card rows share one clearance scale: **c = 0.10 / 0.15 / 0.20 / 0.25 / 0.30 / 0.40 / 0.50 mm**. The value is engraved above each column (`.25` = 0.25 mm).

- **Row A: round fit.** Holes Ø(5.00 + c), tested with the Ø5.00 pin.
- **Row B: print-in-place rotation.** Captive discs with 45° diamond profiles, printed inside their pockets. c is the gap measured normal to the 45° wall (horizontal gap = c·√2). If a disc turns freely, that gap works for hinges and other moving parts.
- **Row C: flat-wall fit.** Slots (4.00 + c) × 8.00, tested with the 4.00 key. Use this for sliders, dovetails and tabs.
- **Thread test.** One bolt and three nut holes. It shows how much radial clearance a printed thread needs.

## Print settings

- Card flat, top face up. Pin, key and bolt standing (axis vertical), so their walls are printed in the same orientation as the card holes. No supports.
- 0.2 mm layers, 3 walls, 0.4 mm nozzle. Do not drill, sand or clean the holes afterwards: the point is to measure the raw print.
- Solid volume ≈ 15 g for the card and ≈ 11 g for the four accessories. Actual weight depends on infill.

## How to read the results

Try every fit and record it with this key: **X** = no fit · **P** = press fit · **S** = slides · **F** = free / turns.

| c (mm) | A: pin | B: disc | C: key | Thread |
|---|---|---|---|---|
| 0.10 | | | | — |
| 0.15 | | | | — |
| 0.20 | | | | |
| 0.25 | | | | — |
| 0.30 | | | | |
| 0.40 | | | | |
| 0.50 | | | | — |

Then copy the chosen values into the parameters of the next models' scripts:

```python
CLEARANCE_PRESS  = ...   # smallest c in row A marked P
CLEARANCE_SLIDE  = ...   # smallest c in row A/C marked S
CLEARANCE_ROTATE = ...   # smallest c in row B that turns freely
CLEARANCE_THREAD = ...   # smallest nut that runs by hand
```

## Rebuild from source

```bash
pip install -r requirements.txt
cd src
python generate_model.py   # writes STL + 3MF to ../model/
python make_drawing.py     # writes PDF + PNG to ../drawings/
```

Every dimension is a named parameter at the top of `generate_model.py`. The drawing script imports those parameters, so the model and the drawing stay in sync. Before export, the model script checks that every mesh is watertight and verifies the thread hand.

## Files

```
day05_tolerance_test_card/
├── README.md
├── requirements.txt
├── model/      G05_*.stl, G05_Tolerance_Test_Plate.3mf
├── drawings/   G05_Tolerance_Test_Card_Drawing_EN.pdf (+ PNG per sheet)
└── src/        generate_model.py, make_drawing.py
```

## Notes

- The thread is a custom 60° single-start profile. It is not ISO metric, so do not use it with metal hardware.
- The card outline follows ISO/IEC 7810 ID-1, so the card fits in a wallet slot as a reference.
- Original design. Not a remix.
