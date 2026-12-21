# Day 02: AirTag Card (v2)

An AirTag holder the size of a credit card (ISO/IEC 7810 ID-1, 85.60 × 53.98 mm) that fits in a wallet card slot. The AirTag sits through the middle of the card, so it sticks out the same amount on both faces (3.7 mm on each side, 9.4 mm in total).

I print with Hyper PLA, which is rigid, so nothing in this design has to bend. The AirTag sits in a locking ring. You push the ring into the card from the back and turn it about 40°. A ramp at the end of the bayonet groove wedges the ring tight. The card also has a Voronoi pattern and a Ø4 hole for a key ring.

## Today's need

My girlfriend bought an AirTag and wanted something to carry it in her wallet. I suggested putting it in one of the credit card slots, and she liked the idea. So I modeled a holder the size of a credit card that slides into a card slot, and printed it quickly so she could start carrying it. My first version had the whole bump on one side and would have bulged in the wallet, so in this version the AirTag sits in the middle of the card and sticks out evenly on both faces.

| | |
|---|---|
| Parts | 1. Card body, 2. Locking ring |
| Size | 85.60 × 53.98 mm, plate 2.0 mm, 9.4 mm in total |
| AirTag | Ø31.9 × 8.0 mm, pocket Ø32.3 |
| Printer and material | Creality Ender 3 V3, 0.4 mm nozzle, Hyper PLA |
| Print settings | No supports, 0.2 mm layers, 3 or 4 walls, 20% infill |
| Weight | about 9 g |

## Files

- `G02_AirTag_Card_Body.stl`: print with the card face on the bed
- `G02_AirTag_Card_Locking_Ring.stl`: print with the outer face on the bed
- `G02_AirTag_Card_Technical_Drawing.pdf` and `.png`: A3 technical drawing
- `build.py`: the parametric model, plus checks for assembly and interference (manifold3d)
- `draw.py`: makes the technical drawing (matplotlib)

## Assembly

1. Put the AirTag into the locking ring. Either side can face up.
2. Line up the 3 lugs on the ring with the 3 channels in the card body and push the ring in from the back.
3. Turn it about 40° clockwise (looking at the back) until it wedges tight.
4. To change the battery, turn it back and take the ring out.

## Adjusting the fit

These values are in the `P` dictionary and the constants in `build.py`.

- If the lock is too tight, raise `GRV_END` by 0.05. If it is too loose, lower it by 0.05.
- If the AirTag rattles in the pocket, change `CLR_Z` from 0.10 to 0.05.
- Set `PATTERN=False` for a plain card, or change `SEED` for a different pattern.

## Build

```
pip install manifold3d trimesh scipy matplotlib
python build.py && python draw.py
```
