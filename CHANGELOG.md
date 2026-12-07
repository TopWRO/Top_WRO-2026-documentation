# Changelog

Versions of the vehicle software and of this documentation. Dates are commit dates of the
development repository [`TopWRO/wro-fe-2026`](https://github.com/TopWRO/wro-fe-2026) unless
stated. The trained models of each version are attached to the GitHub Release with the same tag.

## v3.2 (2026-11-29): Surprise Rule and parking V02

**Vehicle software**
- `AFI_CUP_ORun_V02.py`: all post-lap headings relative to `PARK_ANGLE`; AI hands over at
  `PARK_ANGLE − 25°`; approach squares against the rear wall; wall calibration calls disabled.
- `ai_run(color_swap=True)`: height-aware pillar colour processing before the CNN.
- `recording_color_swap/`: `PillarColorProcessor`, recorder N03, 42 offline unit tests.
- Fused pillar calibration (Nov 27) and magenta parking-board protection (Nov 29).
- Obstacle `gyro_run` re-tuned to PI (kp 0.05, ki 0.01); Open AI limiter 0.70 → 0.50.
- Models: Obstacle `ocw_color_all.h5` / `occw_color_all.h5`; Open CCW `PR_fccw.h5`.

**Data:** +23,677 colour-processed frames (Nov 22), +12,534 Obstacle frames (Nov 8).

## v3.1 (2026-11-01): protocol fix

- Pi parser reads the labelled Pico frames by field name; reset acknowledged by `# OK reset`.
- Yaw no longer negated (CW positive): fixes CW `ai_run` never reaching its stop angle.
- +25,362 frames (Open and Obstacle, both directions).

## v3.0 (2026-10-25): Pico 2 sensor hub and DYNAMIXEL

- Pico 2 firmware: core 0 USB/IMU/colour, core 1 six-ToF round-robin, run-time timing budgets,
  `stats` self-test (three iterations Oct 11 → Oct 25).
- DYNAMIXEL bench and recovery tools; `Recording_N02.py` with a colour-area preview window;
  `pico_hub_test.py`.
- Core library `AFI_CUP_V05*.py` + short run scripts.

## v2.0 (2025-11): WRO International Final, Singapore

Pi 5 + Build HAT, LEGO motors, Sense HAT IMU with ZUPT, 4 × VL53L0X, DonkeyCar CNN.

## v1.0 (2025-07): US National Championship

Pi 4, RC motor + ESC, RC servo via PCA9685, WT901 gyroscope, DonkeyCar CNN.

---

## Documentation

| Date | Change |
|---|---|
| 2026-12-06 | Zhengyi's team fun photo replaced by a same-pose comparison with Jensen Huang |
| 2026-12-06 | All remaining TODO values replaced by engineering estimates marked est. with their method (steering angle, converter set points, currents, Pi loop timing, ToF rates, heading drift, runtime, sensor supply, mounts, parts count); track results stay a test plan |
| 2026-12-06 | Team diagrams added: hardware functional interconnect (§5.1), wiring and pin assignments and wiring views (§5.6), all in `schemes/` |
| 2026-12-06 | Improvement list: product pictures inside the hardware topology; models release `models-v3.2` (Open CW attached); all 42 tests run in this repository; per-run test log and plan (§8.2); Pi-side cost table (§8.3); power confirmation table; dimensioned drawing and identified parts; reasons for the V02 / V05 changes |
| 2026-12-06 | Review 02: every image row has at most two pictures; product photos next to their descriptions (BNO085, camera module, XL330 front and side, U2D2, Pico); camera corrected to LoveRPi 5 MP 170° |
| 2026-12-06 | Pico product photo (dark background) in the hardware gallery and §5.5 |
| 2026-12-06 | Coach photo added to the team section |
| 2026-12-06 | Official team photo (2026) and team fun photo (one per member) added |
| 2026-12-06 | Team section: member photos of Hanyu Liu and Ruling Liu added; team photo and fun photo removed |
| 2026-12-06 | New vehicle photos (six views, underside, two overviews, installed parts); labelled part photos under the hardware diagram; team update (Hanyu Liu replaces Zhenshen Yi); battery corrected to 3 × 18650 Li-ion (3S); wheel sizes from the tyre markings; size, mass and sensor heights estimated from the photos; differential and steering linkage documented |
| 2026-12-06 | Performance videos added (Open and Obstacle) |
| 2026-12-05 | Synced `src/` to the v3.2 code (AST-verified); added the Surprise Rule (§6.8), systems-engineering (§9), power budget, sensor-placement and gear-ratio analysis; all figures regenerated in a dark theme; detail photos cut from the real vehicle photos; dataset statistics extended to 265,305 frames; test workflow and results; this changelog |
| 2026-10-31 | Vehicle photos added |
| 2026-10-31 | First full README, engineering journal, software document, figure pipeline |
