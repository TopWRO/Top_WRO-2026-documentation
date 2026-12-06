# Source Code

Everything that runs on the vehicle. There are two targets:

| Target | Language | Runs | Folder |
|---|---|---|---|
| **Raspberry Pi 5** | Python 3 | Camera, CNN inference, motion control, DYNAMIXEL bus | [`pi5/`](pi5) |
| **Raspberry Pi Pico 2** | MicroPython | BNO085 IMU, 6 × ToF, TCS34725 colour sensor, USB serial stream | [`pico2/`](pico2) |

> **Provenance.** These files were copied verbatim from our development repository
> [`TopWRO/wro-fe-2026`](https://github.com/TopWRO/wro-fe-2026) (state of 2026-11-29, commit
> `d44eae5`). The only changes are added `#` comment lines: an English header in each file and
> an English API note above each important class and function. We checked this with Python's
> `ast` module: every migrated file has exactly the same syntax tree as its original, so the code
> here is the code that runs on the car. The team's original Chinese inline comments are kept.

## Layout

```text
src/
├── pi5/
│   ├── competition/                  # competition entry points + core library
│   │   ├── AFI_CUP_V05.py            # core library, Obstacle build (speed limit 0.35, ai_run color_swap)
│   │   ├── AFI_CUP_V05f.py           # core library, Open build (free-run models, speed limit 0.50)
│   │   ├── AFI_CUP_ORun_V02.py       # entry point: Obstacle Challenge: unpark → 3 AI laps (colour-processed) → park
│   │   ├── AFI_CUP_FRun.py           # entry point: Open Challenge: 3 AI laps → gyro-held stop in start section
│   │   ├── AFI_CUP_ORun.py           # Obstacle V01, now a parking test (laps replaced by a 30 s wait)
│   │   ├── AFI_CUP_ORun_main_CW_CCW_V01.py   # older parking-only tuning script
│   │   └── recording_color_swap/     # Surprise Rule image stage, recorder N03, 42 offline tests
│   ├── data_collection/
│   │   └── Recording_N02.py          # PS4 driving → DonkeyCar tub (training data) / model bench drive
│   ├── manual_control/
│   │   └── rc_with_dxl_error_check_recover.py  # RC driving with DYNAMIXEL fault monitoring
│   ├── tools/                        # bench tools (see the table below)
│   └── requirements.txt
└── pico2/                            # copy ALL files to the Pico root (flat layout is required)
    ├── main.py                       # entry file: core 0 = USB / IMU / colour, 20 Hz output
    ├── sensor_hub_tof.py             # core 1 = six-ToF round-robin worker
    ├── vl53l4cd.py · vl53l4cx.py · i2c_device.py   # third-party drivers (Adafruit, MIT)
    └── vl53l4cd_patch.py · vl53l4cx_patch.py       # our driver extensions (thresholds, full measurement)
```

The core library and the run scripts must stay in the **same folder**, because the run
scripts use `import AFI_CUP_V05 as R` (or `AFI_CUP_V05f`).

## Mapping to the development repository

| Here | `wro-fe-2026` | Notes |
|---|---|---|
| `pi5/competition/*` | `AFI_CUP_*.py` (repo root) | unchanged names |
| `pi5/competition/recording_color_swap/` | `recording_color_swap/` | placed next to `AFI_CUP_V05.py` because `ai_run` imports it as a package; `README.txt` (Chinese) replaced by an English `README.md` |
| `pi5/data_collection/Recording_N02.py` | `Recording_N02.py` | supersedes `Recording_N01.py` (same tub format) |
| `pi5/manual_control/…` | `rc_with_dxl_error_check_recover.py` | supersedes `rc_with_dxl_error_check.py`, `ControlRCcarwithPSControler.py` |
| `pi5/tools/analyze_orange_image.py` | `analyze_orange_image.py` (root) | the root copy is newer than `Models/analyze_orange_image.py` |
| `pico2/*` | `Pi Pico Scripts/*` | `vl53l4cd_patch (1).py` renamed to `vl53l4cd_patch.py`, the name `sensor_hub_tof.py` imports. `pico_sensor_hub_20hz.py` is a byte-identical duplicate of `main.py` and was not copied |

These were not copied: `face_detect.py` (camera demo), `usb3.0_serial04.py` (reader for the
legacy 7-field protocol), the experiment folder
`Temp_test_01/` (prototypes, raw calibration photos; its results are summarised in
[`docs/data/pillar_*.json`](../docs/data/)), trained models (see [Releases](#trained-models)) and
tub data.

## Tools

| Script | Moves motors? | Purpose |
|---|:---:|---|
| `tools/camera_view.py` | no | Live preview with the exact competition camera settings |
| `tools/line_color_detect.py` | no | Floor-line HSV detection and calibration |
| `tools/analyze_orange_image.py` | no | Interactive HSV colour sampler (drag a box) |
| `tools/pico_hub_test.py` | no | Pico hub monitor: sets ToF timing budgets, `stats`, `--test`, `--soft-reset` |
| `tools/dxl_recover_test.py` | **steering** (centres) | Print DYNAMIXEL status, reboot faulted motors, drive velocity 0, steering to centre (2047) |
| `tools/steer_45_test.py` | **steering** | Swing steering ±45° three times |
| `tools/spin_motor2.py` | **drive** | Spin drive motor at ~50 rpm for 3 s (lift the wheels first) |

## Running

```bash
# Raspberry Pi 5 (inside the venv)
cd src/pi5/competition
python3 AFI_CUP_FRun.py        # Open Challenge      (motors move)
python3 AFI_CUP_ORun_V02.py    # Obstacle Challenge  (motors move)
python -B -m unittest recording_color_swap/tests/test_ai_run_color_swap.py   # offline, no hardware

# Pico 2: copy every file in src/pico2/ to the Pico root, e.g. with mpremote
mpremote cp src/pico2/*.py :
mpremote reset
```

Model paths are set at the top of the core library (`MODEL_PATH_CW` / `MODEL_PATH_CCW`).
On our car the Obstacle models live in `~/PR_Models/` and the Open CW model in
`~/Top WRO FE 2026/Models/`; edit the two lines if you store them elsewhere.

## Trained models

The four competition networks (≈ 9.9 MB each, Keras 2.15 / TensorFlow 2.15) are not committed to
git. They belong to the release
[`models-v3.2`](https://github.com/TopWRO/TopScholarEngineers_WRO-2026-documentation/releases/tag/models-v3.2):

| Challenge | Direction | File | Loaded by | Download | Path on the car |
|---|---|---|---|---|---|
| Open | CW | `TransferFcwmypilot.h5` | `AFI_CUP_V05f.py` | [release asset](https://github.com/TopWRO/TopScholarEngineers_WRO-2026-documentation/releases/download/models-v3.2/TransferFcwmypilot.h5), SHA-256 `30f6a592d04206314aaf6a3ce61b1074e5f769706ef6ad056715216510a3e1c3` | `~/Top WRO FE 2026/Models/` |
| Open | CCW | `PR_fccw.h5` | `AFI_CUP_V05f.py` | upload pending | `~/Top WRO FE 2026/Models/` |
| Obstacle | CW | `ocw_color_all.h5` | `AFI_CUP_V05.py` | upload pending | `~/PR_Models/` |
| Obstacle | CCW | `occw_color_all.h5` | `AFI_CUP_V05.py` | upload pending | `~/PR_Models/` |

The three pending files are stored only on the car's Pi. To publish them:
`gh release upload models-v3.2 PR_fccw.h5 ocw_color_all.h5 occw_color_all.h5 -R TopWRO/TopScholarEngineers_WRO-2026-documentation`.
Check a download with `shasum -a 256 <file>`.

Earlier models (`ocw11mypilot.h5`, `occw10mypilot.h5`, `TransferFccwmypilot.h5`) were used
until November 2026.

## Serial protocol

Since 2026-11-01 the Pi parser reads the labelled 11-field frames of the current Pico firmware
and waits for `# OK reset`. Details: [`docs/software.md` §2](../docs/software.md#2-serial-protocol).
