# 3D Daily Models

Every day I design and print one small thing I actually need. I use it to train my industrial design and engineering skills.

Each day starts from a small, real problem in my own life, like a holder, a case, a shelf or a fix. I model it, print it, check the fit and document it with a technical drawing in English, the way I would for a real product. Most days are my own designs. Some are remixes of existing models, and those are credited in that day's README.

## Days

| Day | Model | Type | Folder |
|---|---|---|---|
| 00 | A3 paper carrying tube with screw cap | Original (trial day) | [`day00_a3_paper_tube`](day00_a3_paper_tube) |
| 02 | AirTag card v2 with bayonet lock | Original | [`day02_airtag_card`](day02_airtag_card) |
| 03 | SKÅDIS manga pocket for one book | Original | [`day03_skadis_manga_pocket`](day03_skadis_manga_pocket) |
| 04 | Hello Kitty shelf with lowered shelves | Remix | [`day04_hello_kitty_shelf_remix`](day04_hello_kitty_shelf_remix) |
| 05 | Tolerance test card for fit and fastener checks | Original | [`day05_tolerance_test_card`](day05_tolerance_test_card) |
| 06 | Weekly dial box with 14 powder and vitamin sets | Original | [`day06_weekly_dial_box`](day06_weekly_dial_box) |

## What each day contains

- STL files ready to print (only for my own designs, see below)
- A technical drawing in English, as a vector PDF and a PNG
- Parametric Python scripts that rebuild the model and the drawing
- A README with dimensions, print settings and assembly notes

File names follow `GNN_Model_Name` (for example `G02_AirTag_Card_Body.stl`) and folders follow `dayNN_model_name/`.

When a model is based on someone else's design, I only publish my own part of the work, which is the script that changes the model and the technical drawing, and I link to the original. I don't include the changed STL or 3MF files, because the original designers' licenses don't allow it.

## Tools

| | |
|---|---|
| Design | SolidWorks, Rhino, Blender, AutoCAD |
| Code | Python with manifold3d for geometry and booleans, trimesh for mesh files and matplotlib for the technical drawings |
| Printer | Creality Ender 3 V3 with a 0.4 mm nozzle |
| Material | Hyper PLA. It is rigid, so my designs use locks and fits that don't depend on the part bending. |
| Slicer | Creality Print |

## About

I'm Hoppnes, an industrial design student at Istanbul Beykent University.
