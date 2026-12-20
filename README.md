# 3D Daily Models

One model a day that I actually need, designed and 3D printed to train my industrial design and engineering skills.

Each day is a small, real problem from my own life: a holder, a case, a shelf, a fix. I model it, print it, check the fit, and document it with an English technical drawing, like a small product. Some days are fully my own designs; some are remixes of existing models, which are credited in that day's README.

## Days

| Day | Model | Type | Folder |
|---|---|---|---|
| 00 | A3 Paper Carrying Tube (screw cap) | Original · trial day | [`day00_a3_paper_tube`](day00_a3_paper_tube) |
| 02 | AirTag Card v2 (bayonet lock) | Original | [`day02_airtag_card`](day02_airtag_card) |
| 03 | SKÅDIS Manga Pocket (single book) | Original | [`day03_skadis_manga_pocket`](day03_skadis_manga_pocket) |
| 04 | Hello Kitty Shelf: Lowered Shelves | Remix | [`day04_hello_kitty_shelf_remix`](day04_hello_kitty_shelf_remix) |
| 05 | Tolerance Test Card (fit calibration and fastener QC) | Original | [`day05_tolerance_test_card`](day05_tolerance_test_card) |

## What each day contains

- **STL files**, ready to print (original designs only; see below)
- **Technical drawing** in English, as PDF (vector) and PNG
- **Source**: parametric Python scripts that rebuild the model and the drawing
- **README** with dimensions, print settings and assembly notes

File names follow `GNN_Model_Name` (e.g. `G02_AirTag_Card_Body.stl`), and folders follow `dayNN_model_name/`.

**Remixes:** when a model is based on someone else's design, I only publish my own work (the modification script and the technical drawing) and link to the original. Derived STL/3MF files are not included, to respect the original designers' licenses.

## Tools

| | |
|---|---|
| Design | SolidWorks, Rhino, Blender, AutoCAD |
| Code | Python: manifold3d (geometry and booleans), trimesh (mesh I/O), matplotlib (technical drawings) |
| Printer | Creality Ender 3 V3, 0.4 mm nozzle |
| Material | Hyper PLA (rigid, so designs use locks and fits that don't rely on flex) |
| Slicer | Creality Print |

## About

**Hoppnes**, Industrial Design student at Istanbul Beykent University.
