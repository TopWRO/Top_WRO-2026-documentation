# Sensor and camera mounts

[← back to models](README.md)

How each sensor is fixed to the LEGO Technic frame, as seen in the vehicle photos of 2026-12-06
([`v-photos/`](../v-photos), [`docs/assets/photos/`](../docs/assets/photos)). Heights are estimates
from the photo scale (README §5.4), ±10 mm.

| Sensor | Position | Fixing | Height above floor (est.) | Photo |
|---|---|---|---|---|
| F, VL53L4CX | front bumper, centred | breakout on the black open frame of the front bumper, facing forward | ≈ 50 mm | `v-photos/front.jpg` |
| R1, R2 | right side, 148 mm apart | breakout flat on the outer face of the lowest side beam, facing sideways; cable along the beam | ≈ 68 mm | `v-photos/right.jpg` |
| L1, L2 | left side, 148 mm apart | as R1 / R2, mirrored | ≈ 68 mm | `tof_side_pair.jpg`, `tof_installed.jpg` |
| B, VL53L4CD | rear, centred below the deck | breakout on the rear cross beam, facing backwards | ≈ 60 mm | `v-photos/back.jpg` |
| TCS34725 | centre of the car | module held by two screws on a black Technic beam | not measured | `color_sensor.jpg` |
| Camera | front mast | module in a grey Technic frame on a white mast; friction pins plus a rubber band hold the tilt | lens ≈ 160 mm, ≈ 30° down | `camera_mount.jpg` |
| BNO085 | inside the frame near the Pico 2 | soldered harness to the Pico | n/a | not visible |

All ToF breakouts sit below the 100 mm wall top, so the 18° cone stays on the wall (README §5.4).
