# Engineering Journal

[← back to README](../README.md)

This journal records **what changed, why, and what the evidence was**. Every entry points to
the code where the decision lives. Where the reason for a change was not written down at the
time, the entry says so; we do not reconstruct reasons after the fact.

<p align="center"><img src="assets/figures/dev_timeline.png" width="860" alt="Development timeline"></p>

## 1. Where we started: the 2025 season

| | V1.0, US Nationals (Jul 2025) | V2.0, World Finals Singapore (Nov 2025) |
|---|---|---|
| Computer | Raspberry Pi 4 | Raspberry Pi 5 + Build HAT |
| Drive / steering | RC brushed motor + ESC, RC servo via PCA9685 | LEGO Technic motors on the Build HAT |
| Heading | WT901 gyroscope | Sense HAT IMU with ZUPT drift correction |
| Distance | 1 × ToF | 4 × VL53L0X (front / right / back / left) |
| Driving | DonkeyCar CNN | DonkeyCar CNN + gyro / ToF scripted parking |

Source: our 2025 README, preserved in the history of the submitted repository
([`f9b9023`](https://github.com/TopWRO/TopScholarEngineers_WRO-2026-documentation/tree/f9b9023)).
We won Nationals with V1.0. V2.0 traded speed for stability.

## 2. Decision log, 2026 season

### D1: DYNAMIXEL XL330 servos replace LEGO motors
- **Before.** In 2025 the car drove with LEGO Technic motors on a Raspberry Pi Build HAT.
- **Decision.** Two XL330-M288-T on one TTL bus (U2D2): ID 1 in velocity mode drives, ID 2 in
  position mode steers.
- **What it provides.** Closed-loop speed in the motor, a 4096-count absolute encoder used as odometry
  (`UnifiedRobotIO._update_position`), and hardware-error reporting with automatic
  reboot/reconfigure at start-up (`recover_and_configure_dynamixel`).
- **Cost.** The XL330 is small, so the drive is geared up 1 : 3 (`DXL_WHEEL_REVS_PER_MOTOR_REV`).

### D2: Sensors move to a Pico 2 co-processor
- **Before.** In 2025 the ToF sensors (GPIO XSHUT, I2C) and the Sense HAT IMU were read
  directly by Python code on the Pi, alongside camera capture and CNN inference.
- **Decision.** A Pico 2 runs all sensor timing in MicroPython and streams one frame per
  50 ms over USB. Core 1 owns the ToF bus. Core 0 owns USB, the IMU and the colour sensor.
- **Evolution.** The firmware went through three versions between Oct 11 and Oct 25, 2026.
  The final one (`src/pico2/main.py`, `sensor_hub_tof.py`) is split into an entry file and a
  ToF worker module, uses a lock-protected mailbox, has run-time timing-budget commands and a
  `stats` self-test.

### D3: Six ToF sensors with paired sides
- **Decision.** F (VL53L4CX) and B, plus **two sensors per side** (R1/R2, L1/L2) 14.8 cm apart.
- **Why pairs.** One side sensor measures distance. Two measure the wall angle as well
  ($\theta=\mathrm{atan2}(R_2-R_1,d)$), which makes heading re-calibration possible (D6).
- **Trade-off.** Strict round-robin ranging (one emitter at a time) means about 3.7 Hz per
  sensor. The controllers therefore filter, hold the last value over short dropouts, and use
  the gyro for the fast loop (D5).

### D4: One I/O thread owns every port
- **Problem.** Steering and throttle used to run in separate threads that shared one U2D2
  `PortHandler` (see the note on `DynamixelSteering`: "no longer creates its own thread").
- **Decision.** `UnifiedRobotIO`: a single 20 Hz thread reads the Pico, writes steering,
  writes velocity and reads position. Its inputs are latest-value mailboxes, with no queue.
- **Result.** Two threads can never interleave packets on a bus, and stale commands are
  never replayed.

### D5: ToF moves the heading target, never the steering
- **Decision.** In every wall-following primitive the ToF error becomes a **clamped heading
  offset**. The heading P-controller is the only thing that steers
  (`gyro_single_tof_wall_run`, the "only attitude target is the gyro target" comment).
- **Why.** A ToF spike, for example when the parking-lot wall comes into view, can bend the
  heading target by at most 22°. It can never produce a full-lock steering command.
- **Tuning.** Gain scheduling: 1.5 / 2.5 / 4.0 °/cm forward and 0.8 / 1.0 / 1.5 °/cm reverse
  for errors < 2 / 2–8 / ≥ 8 cm, with a 0.7 cm deadband, tuned on the car.

### D6: Re-zero the heading against a straight wall before parking
- **Problem.** After three laps (±1080°) the integrated heading has drifted, which ruins the
  90° turns of the parking manoeuvre.
- **Decision.** `calibrate_gyro_from_side_wall(wall_angle)` measures the body-to-wall angle
  with a side pair and corrects a global software offset. It uses the median of up to 20
  frames, rejects sides with σ > 6°, and leaves the offset unchanged on failure.
- **Use.** Called twice in `AFI_CUP_ORun.py` V01, at −1170° and −1080° (CCW). In
  `AFI_CUP_ORun_V02.py` (Nov 27) both calls are commented out and the car squares itself against
  the rear wall instead (reverse until B < 15 cm). Reason (reconstructed from the code, README §6.5):
  the rear wall squares the car physically, each call costs up to 2 s, and near the parking element
  the calibration is often rejected anyway.
- **Asymmetric scale.** Separately, the raw heading is scaled by 1.00 (CW) / 1.01 (CCW)
  (`gyro_offset_cw`, `gyro_offset_ccw`).

### D7: Parking-wall detection gate, three iterations
| Version | Function | Gate | Outcome |
|---|---|---|---|
| dual-ToF | `gyro_dual_tof_wall_follow_run` | perpendicular distance from both side ToFs | at large body angles, the cos() correction squeezed real 40–60 cm readings into the target window → false detections (documented in `gyro_wall_distance_run`) |
| V04 | `gyro_wall_distance_run` | reference ToF ±5 cm **and** heading ±5° | heading condition removed in V05: the wall controller shifts the heading target by up to ±22°, so any wall error above 2 cm kept the ±5° gate shut and the car could pass the parking element (reconstructed from the code) |
| V05 | `gyro_single_tof_wall_run` | reference ToF ±5 cm for 3 consecutive frames; stop when trailing − leading ≥ 15 cm | competition version |

### D8: Separate CW / CCW models and a run-time throttle limiter
- **Decision.** Four networks (Open / Obstacle × CW / CCW), selected by the start-line
  direction detection. The model's throttle output is multiplied by `max_speed`
  (0.35 Obstacle; Open 0.70 until Nov 29, now 0.50) instead of re-recording data at a different speed.
- **Evidence.** The steering distributions of the 203,732 recorded frames are mirror images
  between CW and CCW (README §7).

### D9: Competition flow split into library + run scripts
- **Decision.** `AFI_CUP_V05*.py` contain only reusable primitives. `AFI_CUP_ORun.py` and
  `AFI_CUP_FRun.py` contain only the challenge sequence (`run_program`), and CW is a line-by-line
  mirror of CCW.
- **Why.** Tuning between runs touches a ~150-line file instead of a ~2900-line one.

### D10: Fix the Pi ↔ Pico protocol mismatch with labelled fields (Nov 1)
- **Problem.** While writing this documentation (Oct 31) we found that the Pi still parsed the
  old 7-field CSV and sent `reset gyro`, while the restructured firmware sent labelled frames and
  accepted only `reset`. Every frame was rejected, so the gyro was never zeroed.
- **Options.** (a) revert the firmware to CSV; (b) parse labelled fields on the Pi.
- **Decision.** (b): parse by field name, drop frames until `# OK reset` arrives, map `-1`/`-2`
  to `-1`, keep the last angle on `degree=nan`.
- **Second bug found by the same test.** The Pi negated the yaw although the new firmware
  already reports CW as positive, so in CW runs `ai_run` never reached its stop angle. The negation
  was removed (`ef4831b`).
- **Lesson.** A silent format mismatch costs more than a loud one. The protocol now has labels and
  an acknowledged reset.

### D11: Re-record the Open data and lower the Open speed limit (Nov 1 – Nov 29)
- **Evidence.** 12,262 new Open frames on Nov 1 (`data_pr_F*`), plus 25,634 Obstacle frames on
  Nov 1 and Nov 8.
- **Decision.** New CCW Open model `PR_fccw.h5`; Open AI limiter 0.70 → 0.50; start delay after the
  gyro reset 4 s → 0.5 s (a shorter wait is possible now that the reset is acknowledged; the reason was not written down).

### D12: Surprise Rule: repaint, don't retrain (Nov 9 – Nov 22)
- **Problem.** One pillar is swapped to the opposite colour at 50 or 150 mm height and must be
  passed by its original colour. The CNN follows the visible colour.
- **Options.** (a) retrain the CNN with special pillars; (b) detect the pillar and switch to a
  scripted manoeuvre; (c) repaint special pillars in their original colour before the CNN.
- **Decision.** (c). It keeps the CNN unchanged, can be tested offline on photos, and can be turned
  off with one argument (`color_swap=False`) if we decide not to take part.
- **Iterations.**
  1. Nov 12: base-row → top-row look-up table proposed; aspect ratio alone rejected because a
     diagonal view makes a pillar up to 1.41× wider.
  2. Nov 15: 640×480 red-only prototype (area fraction + rotated-box ratio) → re-done at
     320×240 because the model input is derived from 320×240 and the pixel thresholds did not
     transfer.
  3. Nov 15: 238 photos, both colours. Grouped 5-fold CV: aspect ratios only 85.0 / 81.7 %,
     area + core average-edge ratio 93.2 / 92.9 %, **area + rotated ratio 100.0 / 97.4 %** (red /
     green). Chosen: RBF-SVM, margin 0.15 as the "keep original" zone.
  4. Nov 15: edge clipping flipped decisions at the image border → 5-frame confirmation that only
     authorises *edge protection*; per-frame decisions stay immediate.
  5. Nov 22: processor integrated into `ai_run` and into recorder N03; 23,677 frames recorded
     through it.
  6. Nov 27: fused calibration (212 old + 153 new targets); green gets the normalised bottom row
     with ±8 px jitter against camera pitch. Replay 132 → 137 / 153 correct actions.
- **Evidence.** `docs/data/pillar_evaluation.json`, README §6.8 and §8.

### D13: Protect the magenta parking board (Nov 29)
- **Problem.** The magenta parking-lot elements look reddish to the red-pillar detector. In the
  Nov 27 version, 96 of 126 parking frames had the board repainted green, which would tell the
  CNN there is a green pillar.
- **Decision.** Mask the board before detection and again after edge filling, using its blue/red
  ratio. Board components measured 0.43–0.60, red pillars 0.13–0.32.
- **Validation.** First 80 frames for tuning, next 10 excluded, last 39 held out. Board repainted
  0 / 126 (held-out 0 / 39), mixed scenes 0 / 29, pillar decisions changed: 0.
- **Remaining issue.** Off-board false recolouring (orange floor lines) in 59 / 129 frames.

### D14: ORun V02, one constant for the parking geometry (Nov 27)
- **Problem.** Tuning the parking sequence meant editing about 15 heading targets by hand, with
  a sign flip for CW.
- **Decision.** `PARK_ANGLE` (1080); every target after the laps is `±(PARK_ANGLE + k)`. The AI
  hands over 25° early (`stop_delta = PARK_ANGLE − 25`) and the approach squares the car against the
  rear wall (B < 45 cm, then B < 15 cm).
- **Also.** `gyro_run` in the Obstacle build became PI (kp 0.01 → 0.05, ki 0 → 0.01) on Nov 29.

## 3. Open issues

- Live track tests of the colour processing and of ORun V02: 30-run plan and per-run log in README §8.2 (M4).
- Reasons for disabling the wall calibration in V02 and for dropping the heading gate in V05 are
  reconstructed from the code (README §6.5 and §6.6); the team still has to confirm them (S4).
- The TCS34725 floor-colour data is streamed but not yet used.
- Power, ToF rates and the AI loop rate on the Pi are engineering estimates for now (README §5.2, §8.3); see
  [`open-items.md`](open-items.md).
