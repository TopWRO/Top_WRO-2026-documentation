# Open Items

[← back to README](../README.md)

Information that cannot be derived from the source code and must come from the team or from
measurements on the car. Each item shows where the value is used. Until it is filled in, the
documentation shows an engineering estimate marked **est.** with its method. Track results are
never estimated. Replacing an estimate means: measure, edit the value, remove "est.".

Status legend: **done** · **est.** (estimated, to be confirmed by a measurement) · **plan** (procedure ready, no data yet)

## Hardware facts (team)

| # | Item | Status | Used in |
|---|---|:---:|---|
| H1 | Chassis: LEGO Technic. Parts identified from the photos in `models/parts-identified.csv`, dimensioned drawing in README §4.4. Full Studio model not made; the photos, the drawing and the identified parts document the build | est. | README §4.4, `models/` |
| H2 | Rear wheel D = 62.4 mm and front 30.4 mm (sizes moulded on the LEGO tyres). Estimated from photos: ≈ 230 × 120 × 200 mm, wheelbase ≈ 110 mm, track ≈ 95 / 90 mm, mass ≈ 0.9 kg (sum of parts). Ruler and scale values replace them | est. | README §4.1–4.4, gear-ratio figure (`D_WHEEL` in `tools/figures/engineering.py`) |
| H3 | Rear differential: **yes** (underside photo). 1 : 3 gear-up from the code (odometry factor 3); gear teeth hidden in the photos | est. | README §4.2, drivetrain photo |
| H4 | Linkage: horn, drop link and one transverse tie rod, parallel steering (underside photo). Wheel angle at ±1 ≈ 30–40°, turning radius ≈ 0.13–0.19 m | est. | README §4.3 |
| H5 | Battery: 3 × Molicel INR18650-P30B (3.6 V, 2.85 Ah) in a 3-cell holder, series (3S, ≈ 31 Wh). Converter A → Pi 5 at 5.1 V / 5 A, B → motors at 5.0 V / 3 A; DC barrel plug as disconnect, no fuse visible | est. | README §5.2, `power_tree` figure |
| H6 | Camera: LoveRPi 5 MP, 170° wide-angle (team review 2026-12-06). Lens ≈ 160 mm above the floor, tilted ≈ 30° down (photo) | est. | README §5.3, BOM |
| H7 | Heights estimated from photos: side ToF ≈ 68 mm, front ≈ 50 mm, rear ≈ 60 mm, camera lens ≈ 160 mm, tilt ≈ 30°. Ruler values replace them | est. | README §5.4 |
| H8 | Sensors on the Pico 3V3(OUT) rail (pin 36) and GND (pin 38), ≈ 60–80 mA (team wiring views) | est. | `pico_wiring_pinout` diagram |
| H9 | Colour sensor TCS34725: firmware checks chip ID 0x44 | done | README §5.3 |

## Measurements (car)

| # | Measurement | Current value | Status | How to measure |
|---|---|---|:---:|---|
| M1 | Current draw | Pi rail 1.4 / 2.0 A, drive 0.3 / 1.0 A, steering 0.1 / 0.6 A (typ. / peak) | est. | converter display; XL330 `Present Current` register (1 mA/unit) during a full run |
| M2 | ToF refresh rate per sensor | ≈ 3.7 Hz (timing model) | est. | `stats` command via `pico_hub_test.py` |
| M3 | AI loop on the Pi, swap off / on | 15 Hz / ≈ 12–13 Hz; colour stage ≈ 55 ms | est. | `[ai_run PERF]` log lines with `color_swap=True` and `False` |
| M4 | Success rate, parking, Surprise passes | not estimated | plan | `docs/data/run_log.csv` + `tools/measure/run_log_summary.py` (README §8.2) |
| M5 | Heading error P vs PI; wall-calibration correction | 2° → 0.4° → 0° (bias model); ≈ 1–2° per round | est. | `[gyro_wall_cal]` log lines |
| M6 | Minimum turning radius | ≈ 0.13–0.19 m | est. | drive a full circle at steering ±1 |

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
| T1 | Team 2026: Zhengyi Jin, Hanyu Liu, Ruling Liu, coach Fei Guo; roles in README §2 | done |
| T2 | Competitions 2026: Chicago Affiliate Cup (Aug) → qualified for the International Final, San Juan, Dec 8–10 | done |
| T3 | Performance video links, Open + Obstacle → `video/video.md` | done 2026-12-06 |
| T4 | Photos → [`photo-checklist.md`](photo-checklist.md): vehicle views, bottom view, official team photo and team fun photo done | done |

## Software

| # | Item | Status |
|---|---|:---:|
| S1 | Pi-side serial adapter for the labelled Pico frames | done 2026-11-01 |
| S2 | TensorFlow 2.15 pinned from the model metadata; test environment pinned (NumPy 2.0.2, OpenCV 5.1.0). Other Pi packages unpinned until a `pip freeze` on the Pi | est. |
| S3 | Release `models-v3.2` created with `TransferFcwmypilot.h5`. `PR_fccw`, `ocw_color_all`, `occw_color_all` are on the car and are uploaded with `gh release upload` | pending upload |
| S4 | Reasons reconstructed from the code (README §6.5, §6.6): heading gate blocked by the ±22° wall correction; wall calibration replaced by squaring against the rear wall. Team to confirm | est. |
| S5 | Live test of `ai_run(color_swap=True)` on the mat: 10 runs in the README §8.2 plan; decision rule ≥ 12 Hz in §8.3 | plan |
