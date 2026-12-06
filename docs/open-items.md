# Open Items

[← back to README](../README.md)

Information that cannot be derived from the source code and must come from the team or from
measurements on the car. Each item shows where the value is used. Until it is filled in, the
documentation shows **TODO**; derived values are marked **est.** with their method.

Status legend: **done** · **partly** known · **open**

## Hardware facts (team)

| # | Item | Status | Used in |
|---|---|:---:|---|
| H1 | Chassis: LEGO Technic. Parts identified from the photos in `models/parts-identified.csv`, dimensioned drawing in README §4.4. Still needed: full parts list or Studio file | partly | README §4.4, `models/` |
| H2 | Rear wheel D = 62.4 mm and front 30.4 mm (sizes moulded on the LEGO tyres). Estimated from photos: ≈ 230 × 120 × 200 mm, wheelbase ≈ 110 mm, track ≈ 95 / 90 mm, mass ≈ 0.9 kg (sum of parts). Still needed: ruler and scale values | partly | README §4.1–4.4, gear-ratio figure (`D_WHEEL` in `tools/figures/engineering.py`) |
| H3 | Rear differential: **yes** (underside photo). Still needed: gear teeth of the 1 : 3 stage | partly | README §4.2, drivetrain photo |
| H4 | Linkage: horn, drop link and one transverse tie rod, parallel steering (underside photo). Still needed: real wheel angle at ±1 | partly | README §4.3 |
| H5 | Battery: 3 × Molicel INR18650-P30B (3.6 V, 2.85 Ah) in a 3-cell holder, series assumed (3S, ≈ 31 Wh). Still needed: confirm series wiring, switch, fuse; which buck converter feeds which load, set voltage, current limit | partly | README §5.2, `power_tree` figure |
| H6 | Camera: LoveRPi 5 MP, 170° wide-angle (team review 2026-12-06). Still needed: image sensor model, measured mounting height and tilt | partly | README §5.3, BOM |
| H7 | Heights estimated from photos: side ToF ≈ 68 mm, front ≈ 50 mm, rear ≈ 60 mm, camera lens ≈ 160 mm, tilt ≈ 30°. Still needed: ruler values | partly | README §5.4 |
| H8 | Sensor supply wiring (3V3 / 5 V / GND) on the Pico | open | `pico_wiring_pinout` diagram |
| H9 | Colour sensor TCS34725: firmware checks chip ID 0x44 | done | README §5.3 |

## Measurements (car)

| # | Measurement | How |
|---|---|---|
| M1 | Current draw: Pi 5 rail, each XL330 (typical / peak) | converter display; XL330 `Present Current` register (1 mA/unit) during a full run |
| M2 | ToF refresh rate per sensor | `stats` command via `pico_hub_test.py` |
| M3 | AI loop rate, inference time and colour-processing time **on the Pi** | `[ai_run PERF]` log lines with `color_swap=True` and `False` |
| M4 | Success rate over N runs, Open and Obstacle; parking success; Surprise-pillar passes | test log sheet (see the template below) |
| M5 | Heading error before / after `gyro_run` PI re-tune; wall-calibration corrections | `[gyro_wall_cal]` log lines |
| M6 | Minimum turning radius | drive a full circle at steering ±1 |

**Shortcut for M2, M3 and M5.** Save the console output of a run and of a `stats` session, then
let [`tools/measure/parse_run_logs.py`](../tools/measure/parse_run_logs.py) extract the numbers:

```bash
# on the Pi (logs are git-ignored and stay local)
python3 AFI_CUP_ORun_V02.py 2>&1 | tee ~/logs/orun_$(date +%m%d_%H%M).log
python3 ../tools/pico_hub_test.py 2>&1 | tee ~/logs/stats_$(date +%m%d_%H%M).log    # type: stats
# afterwards, from the repository root
python3 tools/measure/parse_run_logs.py ~/logs/*.log
```

It writes `docs/data/run_measurements.json` and a dark `run_measurements` figure, and prints a
Markdown table for README §8. Run the Obstacle script once with `color_swap=True` and once with
`False` to measure the cost of the colour stage on the Pi.

**Test log template** (copy into `other/test-log.md` and add one row per run):

| Date | Script / version | Challenge | Dir. | Layout | Laps | Parking | Surprise pillar | Time | Notes |
|---|---|---|---|---|---|---|---|---|---|

## Team and media

| # | Item | Status |
|---|---|:---:|
| T1 | Team members and coach (taken from the team page of Aug 2026): confirm for the 2026 event; add roles | partly |
| T2 | Competitions 2026: Chicago Affiliate Cup (Aug, result?) → qualified for the International Final, San Juan, Dec 8–10 | partly |
| T3 | Performance video links, Open + Obstacle → `video/video.md` | done 2026-12-06 |
| T4 | Photos → [`photo-checklist.md`](photo-checklist.md): vehicle views, bottom view, official team photo and team fun photo done | done |

## Software

| # | Item | Status |
|---|---|:---:|
| S1 | Pi-side serial adapter for the labelled Pico frames | done 2026-11-01 |
| S2 | TensorFlow 2.15 pinned from the model metadata; test environment pinned (NumPy 2.0.2, OpenCV 5.1.0). Still needed: `pip freeze` on the Pi | partly |
| S3 | Release `models-v3.2` created with `TransferFcwmypilot.h5`. Still needed: upload `PR_fccw`, `ocw_color_all`, `occw_color_all` from the car | partly |
| S4 | Reasons reconstructed from the code (README §6.5, §6.6): heading gate blocked by the ±22° wall correction; wall calibration replaced by squaring against the rear wall. Team to confirm | partly |
| S5 | Live test of `ai_run(color_swap=True)` on the mat; decide participation in the Surprise task | open |
