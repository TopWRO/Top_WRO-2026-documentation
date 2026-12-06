# Photo Checklist

[← back to README](../README.md)

Files marked **open** are **generated dark placeholders** at their final path. Replace a file with a
real photo **under the same name** and the README picks it up automatically.
`tools/figures/placeholders.py` never overwrites a real photo: it only rewrites files that carry
its placeholder marker. Files marked **crop** are crops of the real vehicle photos, made by
`tools/figures/photo_details.py`. A dedicated close-up can replace them at any time.

**General rules:** 4:3 landscape, ≥ 2000 px wide, good diffuse light, wheels straight unless
stated, cables tidy. Use a **plain dark or neutral grey background** (a dark table, a grey
card). A white wall or sheet glows next to GitHub's dark page and hides the white LEGO parts.
Export as JPEG and keep each file under 1 MB.

## Required by WRO

| | File | Shot |
|:---:|---|---|
| done | `v-photos/front.jpg` | camera at chassis height, lens centred on the front ToF (F) |
| done | `v-photos/back.jpg` | camera at chassis height; rear ToF (B) visible |
| done | `v-photos/left.jpg` | full side profile; L1 / L2 visible |
| done | `v-photos/right.jpg` | full side profile; R1 / R2 visible |
| done | `v-photos/top.jpg` | straight down; whole car in frame (front points right) |
| done | `v-photos/bottom.jpg` | **required:** underside; car standing on its rear bumper, steering and differential visible |
| partly | `t-photos/official.jpg` | team photo (current: WRO 2025 International Final, includes a former member). **Needed for 2026:** Zhengyi, Hanyu, Ruling + coach **with the vehicle** |
| open | `t-photos/funny.jpg` | **required:** one informal team photo |

## Engineering details (used in the README)

| | File | Shot |
|:---:|---|---|
| crop | `docs/assets/photos/drivetrain.jpg` | from bottom.jpg (differential visible). Better: the 1:3 gear stage, gears visible |
| crop | `docs/assets/photos/steering.jpg` | from bottom.jpg (servo, drop link, tie rod). Better: wheels at full lock |
| crop | `docs/assets/photos/tof_side_pair.jpg` | from left.jpg. Better: L1 / L2 mounts **with a ruler** showing 14.8 cm |
| crop | `docs/assets/photos/tof_front_back.jpg` | better: F and B mounts, height above the floor visible |
| done | `docs/assets/photos/camera_mount.jpg` | camera on the front mast (2026-12-06). Better still: side view **with a ruler** for height and tilt |
| done | `docs/assets/photos/battery.jpg` | 3 × 18650 holder installed |
| done | `docs/assets/photos/tof_installed.jpg` | side ToF close-up |
| done | `docs/assets/photos/sense_hat_installed.jpg` | Pi 5 + Sense HAT installed |
| crop | `docs/assets/photos/power.jpg` | from top.jpg. Better: switch, fuse and both converters with their wiring |
| open | `docs/assets/photos/sensor_hub.jpg` | Pico 2 + BNO085 + wiring, pin labels readable |
| crop | `docs/assets/photos/color_sensor.jpg` | from top.jpg. Better: sensor side with the LED on |
| open | `docs/assets/photos/u2d2.jpg` | U2D2 and the daisy-chained DYNAMIXEL cables |
| open | `docs/assets/photos/wiring_overview.jpg` | top deck removed, all cables visible |
| open | `docs/assets/photos/start_ui.jpg` | Sense HAT showing the CW / CCW choice |

## Action shots

| | File | Shot |
|:---:|---|---|
| open | `docs/assets/photos/on_track_open.jpg` | car mid-corner in the Open Challenge |
| open | `docs/assets/photos/on_track_obstacle.jpg` | car passing a red or green pillar |
| open | `docs/assets/photos/parking.jpg` | car parked inside the magenta parking lot |

## Measurements to take during the photo session

While the car is out, also measure: length × width × height, wheelbase, track width, **rear-wheel
diameter (calipers)**, mass, camera height and tilt, the height and position of every ToF, and the
real front-wheel angle at steering command ±1. These values complete the dimension tables, the
gear-ratio figure and the FoV diagram (see [`open-items.md`](open-items.md)).
