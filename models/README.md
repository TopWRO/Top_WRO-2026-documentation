# Chassis models

WRO convention: `models/` holds the files needed to build the mechanical parts (not neural
networks; those are GitHub Release assets, see [`src/README.md`](../src/README.md#trained-models)).

Our 2026 chassis is built entirely from **LEGO Technic** beams, pins, axles, gears and wheels
(see [`v-photos/`](../v-photos)). There are no 3D-printed or laser-cut parts, so there are no
STL/STEP files. The reproducible description of a LEGO build is a **parts list plus a
digital model**.

| File | Content | Status |
|---|---|---|
| `chassis.io` | BrickLink Studio model of the full chassis (open with Studio 2.0) | **TODO** |
| [`parts-identified.csv`](parts-identified.csv) | parts we can identify in the photos (tyres, hubs, differential, frames) | partial |
| `parts-list.csv` | element ID, colour, quantity (exported from Studio) | **TODO** |
| `sensor-mounts.md` | how each ToF breakout and the camera are fixed to the beams (M2.5 screws / pins) | **TODO** |

Until these files are added, the layout is documented by the dimensioned drawing
[`vehicle_dimensions`](../schemes/vehicle_dimensions.png), the six vehicle photos, the labelled
detail crops in [`docs/assets/photos/`](../docs/assets/photos) and the schematic
[`sensor_layout_fov`](../schemes/sensor_layout_fov.png) diagram.
