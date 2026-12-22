# Day 06: Weekly Dial Box

Drawing G06-BOX-05 (A3, 2 sheets), made on 2026-12-23.
Printer: Creality Ender 3 V3 with a 0.4 mm nozzle. Material: Hyper PLA, which is rigid.

A round box that holds one week of supplements in 14 sets, one for each morning and one for each evening. A set is a powder cup with a screw cap and a vitamin cup with 4 pockets that screws on underneath. The lid has a single window. When you turn it, it clicks into the next position, and one pull takes out the powder and the vitamins together. The knob on top is also a funnel for pouring the powder into a bottle.

| Assembled | Lid off |
|---|---|
| ![Assembled](images/G06_assembled.png) | ![Lid off](images/G06_open.png) |

## Today's need

A friend of mine works from home and has a large, tidy corner for sports supplements. I made this box as a housewarming gift for that corner. My friend keeps pre workout portions ready at home and pours them into a bottle, so I wanted the powder, the vitamins and a funnel in one place. Each portion is prepared once a week, the lid turns to the right day, and the knob on top comes off as the funnel.

## How it works

I had no magnets, springs or steel balls at home, and PLA is too stiff for a printed spring. So the lid does the work with its own weight.

- The base has a ring of 14 teeth with 45° sides, and the lid has the same teeth facing down. When you turn the lid, it climbs the teeth and then drops into the next position. That drop is the click.
- The lid lifts by 2.4 mm while it turns, so it doesn't scrape across the caps.
- The knob in the middle is a funnel that screws into the base. It stops on the base and not on the lid, so the lid turns freely while the funnel is fully tight. It leaves 3.2 mm for the lid to climb the teeth, but the lid can't come off.
- Without the funnel, the lid lifts straight off and the box is open for refilling.
- To fill a bottle, unscrew the funnel (two turns) and put it in the bottle neck. The thread is on the outside of the spout, so the inside is smooth and powder doesn't catch on it. Four small channels under the collar let the air out of the bottle.
- The cap and the vitamin cup use the same screw joint, a thread with two starts that closes in about three quarters of a turn. It ends on a 45° cone, which centres the parts and keeps the powder in. The floor of the powder cup is also the lid of the vitamin cup.
- A cross inside the vitamin cup makes 4 pockets, so different vitamins stay apart. It stops 0.3 mm below the powder cup, so that one can turn freely.
- The days are raised letters on the outside wall. One raised dot means AM and two mean PM, so the position can be found by touch.

![Vitamin cup with 4 pockets, powder cup and cap](images/G06_vitamin_cup.png)

![The knob as a funnel: from above, cut open in a bottle neck, from below](images/G06_funnel.png)

![One set: apart, cut open and closed](images/G06_set.png)

![Exploded view](images/G06_exploded.png)

## Specs

| | |
|---|---|
| Outer size | Ø185.6 × 87.0 mm |
| One set | Ø30.4 × 56.8 mm, 14 in the box |
| Powder cup | about 17.7 ml under the cap |
| Vitamin cup | 4 pockets, 12 mm deep, about 1.6 ml each |
| Fits in one pocket | round tablets up to Ø10.9 mm lying flat, capsules of size 3 and smaller |
| Cup thread | Ø28, pitch 3, lead 6, two starts, 45° flanks |
| Positions | 14, 25.7° apart |
| Funnel | mouth Ø41.6, bore Ø14.8, spout Ø20.4 × 12 mm, for bottle necks from Ø21 inside |
| Funnel thread | D20.4, pitch 3, lead 6, two starts, right hand, my own 60° profile (not ISO metric) |
| Mass | about 516 g if printed solid, less with infill |

## Files

| File | Print | Orientation |
|---|---|---|
| `model/G06_Base.stl` | 1 | Standing on its floor |
| `model/G06_Lid.stl` | 1 | Top face on the bed |
| `model/G06_Funnel_Knob.stl` | 1 | Wide mouth on the bed, spout up |
| `model/G06_Powder_Cups_Plate_x14.stl` | 1 | Standing, all 14 on one plate |
| `model/G06_Vitamin_Cups_Plate_x14.stl` | 1 | Standing, all 14 on one plate |
| `model/G06_Caps_Plate_x14.stl` | 1 | Top face on the bed, all 14 on one plate |
| `model/G06_Powder_Cup.stl`, `G06_Vitamin_Cup.stl`, `G06_Cap.stl` | test | One of each, to check the threads first |

The STLs are already in print orientation. The drawing is in `drawings/` as a PDF and one PNG for each sheet, and the Python source is in `src/`.

## Print settings

- 0.2 mm layers, 3 walls, 15% infill, no supports.
- Print one powder cup, one vitamin cup and one cap first. If they screw together well, print the plates.
- The base and the lid are 186 mm wide, so each one needs its own plate.

## Using it

1. Fill the vitamin cup, screw the powder cup on top, fill it and close it with the cap.
2. Unscrew the funnel, lift the lid off and put the sets in.
3. Put the lid back with its teeth on the ring and screw the funnel in until it stops.
4. Turn the lid until the window is over the day you need, and lift the set out.
5. Unscrew the funnel, put it in the bottle, open the cap and pour the powder in. Unscrew the bottom cup for the vitamins.
6. Wipe the funnel dry before you screw it back, so no wet powder gets into the thread.
7. Put the empty set back and leave the window over it.
8. When you carry the box, keep it upright with an empty pocket under the window, because nothing holds the set there.

## Good to know

- The screw joints hold powder but they are not airtight. Some powders and tablets take up moisture, so fill only a few days ahead in humid weather. Effervescent tablets are too big for the pockets and are better off in their own tube.
- Printed PLA has fine grooves that hold powder and it is not certified for food. Use it for dry contents only and wipe the cups before refilling. Don't put them in the dishwasher.
- It is not child resistant.

- Large capsules (size 0 and 00) don't fit in the pockets. Set `VIT_WALL = 0` and `VIT_DEPTH = 18` for one open space.

## Changing the fit

The gaps are named settings at the top of `src/generate_model.py`. These are starting values, to be updated with the results of the [day 05 tolerance card](../day05_tolerance_test_card).

| Setting | Value (mm) | What it changes |
|---|---|---|
| `CLEARANCE_SLIDE` | 0.20 | Set in its pocket |
| `CLEARANCE_ROTATE` | 0.30 | Lid bore on the funnel collar |
| `CLEARANCE_THREAD` | 0.30 | Funnel in the base |
| `CLEARANCE_JOINT` | 0.30 | Threads between cap, powder cup and vitamin cup |

`POWDER_BODY` and `VIT_DEPTH` set the height of the two cups, and the box follows. Change `DAYS` for labels in another language.

```bash
pip install -r requirements.txt
cd src
python generate_model.py    # writes the STLs and checks the fit
python render_preview.py    # writes the pictures
python make_drawing.py      # writes the drawing
```

`generate_model.py` puts the parts together and stops with an error if they overlap when the box is closed, while the lid turns or when a set is lifted out.

My own design.
