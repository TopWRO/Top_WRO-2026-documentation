# `recording_color_swap/`: Surprise Rule image processing

This package handles the **2026 Surprise Rule** (extra task, rule version 2026-11-09). The
judges replace one pillar with a pillar of the **opposite colour** that is **50 mm or 150 mm**
tall, instead of the standard 100 mm. The car must pass it as if it had its **original**
colour. The method and its validation are explained in the main
[README §6.8](../../../../README.md#68-surprise-rule-height-aware-pillar-colour-processing).

| File | Role | Hardware? |
|---|---|---|
| `pillar_color_processor.py` | `PillarColorProcessor.run(rgb)`: detect, classify height, repaint non-standard pillars | no (pure NumPy + OpenCV) |
| `recording_n03_color_swap.py` | training-data recorder N03: PS4 driving → optional processing → DonkeyCar tub | **yes, motors move** |
| `tests/test_ai_run_color_swap.py` | 9 tests: `ai_run(color_swap=…)` image path, fake camera, model and motors | no |
| `tests/test_recording_color_swap.py` | 33 tests: recorder graph, tracking, edge protection, tub output (fakes only) | no |

## Image path

```text
camera RGB 320×240 → PillarColorProcessor (optional) → resize 160×120 → CNN / tub
```

The same processor runs during **recording** (`recording_n03_color_swap.py`) and **driving**
(`AFI_CUP_V05.ai_run(color_swap=True)`). Training and racing images therefore go through the
exact same transformation.

## Behaviour

| Detected pillar | Output |
|---|---|
| standard red / standard green | unchanged |
| tall or low red | repainted green, keeps its own shading |
| tall or low green | repainted red, keeps its own shading |
| uncertain (SVM margin < 0.15) | unchanged |
| magenta parking board | masked out before detection, never repainted |

`SWAP_CONFIRM_FRAMES = 5`. Every frame is classified on its own, so the first reliable
`tall`/`low` result repaints immediately. Five consecutive reliable results only authorise
**edge protection**: when a confirmed pillar leaves the image to the left or right and is
clipped, the swap is held so that the clipped (shorter-looking) shape does not flip the
decision.

## Run the tests

```bash
cd src/pi5/competition
python -B -m unittest recording_color_swap/tests/test_ai_run_color_swap.py -v   # 9 tests, standalone
```

`test_recording_color_swap.py` also compares against the experiment reference
implementation in the development repository (`Temp_test_01/bidirectional_area_model/`),
which is not copied here. In the development repository, all 42 tests passed on
2026-12-05 (`python -B -m unittest discover -s recording_color_swap/tests`, Python 3.9,
OpenCV 4, macOS, no hardware).
