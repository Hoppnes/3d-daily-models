# Day 02 · AirTag Card (v2)

A credit-card-sized (ISO/IEC 7810 ID-1, 85.60 × 53.98 mm) AirTag holder that slips into a wallet card slot. The AirTag passes through the middle of the card, so the protrusion is split evenly across both faces (+3.7 / −3.7 mm, 9.4 mm overall).

Designed for **rigid Hyper PLA**, so nothing has to flex: the AirTag sits in a locking ring that is pushed into the card from the back and twisted ~40°. A ramped bayonet groove wedges the ring tight at the end of the twist. Includes a Voronoi cut-out pattern and a Ø4 key ring hole.

| | |
|---|---|
| Parts | ① Card body · ② Locking ring |
| Dimensions | 85.60 × 53.98 mm, plate 2.0 mm, 9.4 mm overall |
| AirTag | Ø31.9 × 8.0 mm, pocket Ø32.3 |
| Printer / Material | Creality Ender 3 V3 · 0.4 mm nozzle · Hyper PLA |
| Print settings | No supports · 0.2 mm layers · 3–4 walls · 20% infill |
| Mass | ≈ 9 g |

## Files
- `G02_AirTag_Card_Body.stl`: print with the card face on the bed
- `G02_AirTag_Card_Locking_Ring.stl`: print with the outer face on the bed
- `G02_AirTag_Card_Technical_Drawing.pdf / .png`: A3 technical drawing
- `build.py`: parametric model plus assembly/interference checks (manifold3d)
- `draw.py`: technical drawing generator (matplotlib)

## Assembly
1. Place the AirTag into the locking ring (either face up).
2. Align the ring's 3 lugs with the 3 channels in the card body and push in from the back.
3. Twist ~40° clockwise (viewed from the back) until it wedges tight.
4. To change the battery, twist back and remove the ring.

## Tuning (`build.py` → `P` dict and constants)
- Lock too tight: `GRV_END` +0.05 · too loose: −0.05
- AirTag rattles in the pocket: `CLR_Z` 0.10 → 0.05
- Pattern: `PATTERN=False` for a plain card; change `SEED` for a different pattern

## Build
```
pip install manifold3d trimesh scipy matplotlib
python build.py && python draw.py
```
