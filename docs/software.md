# Software Architecture

[← back to README](../README.md)

This document describes how the code in [`src/`](../src) is organised at run time: which
thread owns which resource, how the Raspberry Pi 5 and the Pico 2 talk to each other, and
what the motion primitives guarantee. The algorithms themselves are derived in the main
[README § Obstacle Management](../README.md#6-obstacle-management).

<p align="center"><img src="assets/figures/software_architecture.png" width="900" alt="Software architecture and threads"></p>

## 1. Execution model

| Context | Rate | Owns | Talks to others via |
|---|---|---|---|
| Pi 5 main thread: run script + `CarController` | 20 Hz control loops, 15 Hz `ai_run` | camera, CNN | `UnifiedRobotIO.set_*()` / `get_*()` under locks |
| Pi 5 `UnifiedRobotIO` thread | 20 Hz, absolute-time ticks | Pico USB serial (`/dev/ttyACM0`), U2D2 bus (`/dev/ttyUSB0`) | latest-value mailboxes, sensor snapshot with `frame_seq` |
| Pico 2 core 0 (`main.py`) | 20 Hz output | USB CDC, UART0 (BNO085), I2C0 (TCS34725) | `HubShared` lock |
| Pico 2 core 1 (`sensor_hub_tof.py`) | ~3.7 Hz per ToF (round-robin) | I2C1 + 6 XSHUT lines | `HubShared` lock |

**Design rules that came out of the 2025 season:**

1. **One owner per port.** Earlier versions gave steering and throttle their own threads,
   both sharing one U2D2 `PortHandler`. In 2026, only `UnifiedRobotIO` touches the Pico and
   the U2D2, so two threads can never interleave packets on the same bus. On the Pico, only
   core 0 touches USB.
2. **Latest value, no queue.** Steering and throttle targets are single variables, never
   queues. When the main loop is late, the robot executes the newest command instead of
   replaying stale ones.
3. **Absolute-time scheduling.** Every loop computes `next_tick += dt`. An overrun does not try
   to catch up; the schedule restarts from "now".
4. **Fail safe.** Every primitive ends with throttle 0. `main()` always calls
   `car.shutdown()` in a `finally:` block. DYNAMIXEL faults are recovered (reboot +
   reconfigure) only at start-up, never while the car is moving.

<p align="center"><img src="assets/figures/pico_tof_timing.png" width="820" alt="Pico 2 timing"></p>

The six ToF sensors range strictly one at a time. All six share one I2C bus, and ranging
them one by one also avoids optical cross-talk. The cost is a refresh rate of about 3.7 Hz
per sensor, while the USB output runs at 20 Hz and repeats the latest value. The motion
code allows for this by low-pass filtering (EMA, α = 0.5) and by holding the last valid
correction for up to 0.5 s.

## 2. Serial protocol

### 2.1 Pico 2 → Pi 5 (current firmware, `src/pico2/main.py`)

One line every 50 ms, 115200 baud nominal (USB CDC):

```text
degree=-12.3,F=45.0,R1=26.1,R2=25.8,B=-1.0,L2=80.2,L1=79.9,C1R=812,C1G=903,C1B=640,C1C=2410
```

| Field | Unit | Meaning |
|---|---|---|
| `degree` | ° | continuous (unwrapped) BNO085 yaw since the last `reset`; `nan` = no IMU frame for 2 s |
| `F`, `R1`, `R2`, `B`, `L2`, `L1` | cm | ToF distance; `-1` = no valid reading, `-2` = sensor disabled |
| `C1R`, `C1G`, `C1B`, `C1C` | counts | TCS34725 red, green, blue, clear (24 ms integration, 4× gain) |

Lines that start with `#` are status messages (`# INIT`, `# OK`, `# ERR`, `# STATS`).

### 2.2 Pi 5 → Pico 2 commands

| Command | Effect |
|---|---|
| `reset` | zero the heading (applied at the next fresh IMU frame; replies `# OK reset: degree=0.0`) |
| `F:40`, `Front:40`, `R1:0`, … | set one ToF's timing budget in ms (`0` disables it, otherwise 10 to 200) |
| `stats` | print a 10-second refresh-rate report for every ToF |

### 2.3 How the Pi parses the stream (since 2026-11-01)

`UnifiedRobotIO._read_latest_serial_frame()` in `AFI_CUP_V05*.py` reads every buffered byte, splits
complete lines and keeps only the **last valid** frame of a burst:

| Input | Handling |
|---|---|
| `# …` status line | printed as `[Pico] …`; `# OK reset` ends the reset wait |
| data line before `# OK reset` (≤ 1 s after a reset) | dropped: it may still carry the old heading |
| `degree=…,F=…,…` | parsed **by field name** (`PICO_TOF_KEYS`, `PICO_COLOR_KEYS`), so field order or extra fields cannot shift values |
| missing / non-numeric field | whole line dropped (no partial frames) |
| ToF `-1` or `-2` | both stored as `-1`; downstream code only checks `!= -1` |
| `degree=nan` | previous angle kept, `angle_valid = False` |

The firmware reports clockwise as positive, which matches the heading targets of the run scripts,
so the Pi no longer negates the yaw. Before this fix the negation meant that in CW runs `ai_run`
never reached its stop angle. The reset is sent as `b"\nreset\n"`: the leading newline ends any
half-received command in the Pico's line buffer, and the Pico ignores empty lines.

**History.** Until 2026-10-31 the Pi expected a 7-field unlabelled CSV and sent `reset gyro`.
With the restructured firmware this silently rejected every frame. We found it during the
documentation review (2026-10-31) and fixed it in commit `fbfffd9` / `ef4831b` of the development
repository. This is why the protocol now uses labelled fields and an acknowledged reset: a
mismatch shows up as an error message instead of a car that never receives data.

## 3. Motion primitives (`CarController`)

All primitives run at 20 Hz on top of the I/O snapshots, use the continuous heading
(clockwise positive, so three CCW laps = −1080°) and stop the drive motor when they finish.
"Distance" is measured in **wheel-equivalent degrees**: drive-motor encoder × 3 (the 1:3
gear-up).

| Primitive | Steering law | Stops on | Used in |
|---|---|---|---|
| `gyro_run` | PI: $u = 0.05\,e + 0.01\!\int e\,dt$ (Obstacle build), $u = 0.01\,e$ (Open build), $e = \psi^{\ast} - \psi$ | time, distance | lap finish, parking approach |
| `gyro_turn` | constant command | heading crosses target, timeout | unpark, parking turns |
| `gyro_run_tof` | PID (0.015, 0, 0.005) + near-wall target shift | ToF < threshold, time, distance | parking-section approach |
| `gyro_single_tof_wall_run` | cascade (see README §6.4) | parking wall detected, time, distance | final wall run before parking |
| `calibrate_gyro_from_side_wall` | none (car stationary) | samples collected or 2 s | heading re-zero (calls commented out in ORun_V02) |
| `motor_run` | constant command, open loop | ToF threshold, time, distance | final parking wiggle |
| `ai_run(color_swap=…)` | CNN output × 0.85; optional pillar colour processing before the resize | heading ≥ ±1060° (Open) / ±1055° (Obstacle V02) | the three laps |

## 4. Start-up sequence

1. Open `/dev/ttyACM0` (Pico) and `/dev/ttyUSB0` (U2D2). Each DYNAMIXEL goes through
   *check error → reboot if needed → torque off → set mode → profile → torque on*.
2. Start the `UnifiedRobotIO` thread and command steering to centre and velocity to 0.
3. Open the camera with locked exposure and white balance (DonkeyCar `PiCamera` part).
4. `detect_run_clockwise()`: reset the gyro and compare L1 and R1 → suggest CW or CCW on the
   Sense HAT LEDs. A long press on the joystick toggles the choice; releasing it confirms.
5. Load the CW or CCW model for the challenge, build `CarController` and run the sequence.
6. If `ai_run(color_swap=True)` is used, the `PillarColorProcessor` is imported and created only
   then, with fresh tracking state for each call. With `color_swap=False` the module is never
   imported, so the Open build has no extra dependency or cost.

## 5. The Surprise Rule image stage at run time

`ai_run` loop (15 Hz target, 66 ms budget per iteration):

```text
camera.run()            RGB 320×240
→ processor.run(raw)    detect → classify → repaint   (only with color_swap=True)
→ center_crop(raw)      resize to 160×120
→ ai_pilot.run(img)     KerasLinear → steering, throttle
→ steering × 0.85, throttle × max_speed → UnifiedRobotIO mailboxes
```

The processor is pure NumPy + OpenCV. The SVM is exported as plain arrays (support vectors, dual
coefficients, scaler), so the Pi needs no scikit-learn. Its decision function is a 15-line NumPy
copy of libsvm's one-vs-one vote (`infer_exported()`). The figure script
`tools/figures/engineering.py` uses the same arithmetic to draw the decision regions.

## 6. Dependencies

See [`src/pi5/requirements.txt`](../src/pi5/requirements.txt). The Pico runs stock
MicroPython for RP2350 and needs only the files in [`src/pico2/`](../src/pico2), copied flat
to the board's root.
