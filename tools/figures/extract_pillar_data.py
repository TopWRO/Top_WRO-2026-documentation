#!/usr/bin/env python3
"""Copy the Surprise-Rule pillar-classifier data into docs/data/ (small, path-free).

Reads the experiment folder of the development repo
(wro-fe-2026/Temp_test_01/bidirectional_area_model) and writes:
  * docs/data/pillar_features.json   - per-photo features of the 238 baseline photos
                                       (colour, height class, area, aspect ratios);
                                       local file paths are dropped on purpose
  * docs/data/pillar_models.json     - the deployed RBF-SVM models (same numbers that are
                                       embedded in src/pi5/competition/recording_color_swap/
                                       pillar_color_processor.py)
  * docs/data/pillar_evaluation.json - replay results of the 2026-11-27 calibration and the
                                       2026-11-29 parking-board protection

Usage:
    python3 tools/figures/extract_pillar_data.py <path to wro-fe-2026>
"""
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "docs" / "data"
KEEP = ("color", "label", "model_area_pixels", "log_area", "box_ratio", "full_box_ratio",
        "avg_ratio", "partial_view")


def main():
    src = Path(sys.argv[1]).expanduser() / "Temp_test_01" / "bidirectional_area_model"
    feats = [{k: m[k] for k in KEEP} for m in json.loads((src / "measurements.json").read_text())]
    models = json.loads((src / "models.json").read_text())
    fusion = json.loads((src / "fusion_calibration_20261127.json").read_text())
    board = json.loads((src / "parking_board_evaluation_20261129.json").read_text())
    evaluation = {
        "pillar_calibration_2026_11_27": {
            "capture_date": fusion["capture_date"],
            "raw_captures_reviewed": fusion["raw_captures_reviewed"],
            "training_eligible": fusion["training_eligible"],
            "heldout_method": fusion["heldout_method"],
            "target_action_image_replay": fusion["target_action_image_replay"],
            "palette_median_hsv": {c: fusion["palette"][c]["median_hsv"] for c in ("red", "green")},
            "deployed_features": fusion["deployed_features"],
            "selection": {c: models[c]["selection"] for c in ("red", "green")},
        },
        "parking_board_2026_11_29": {k: board[k] for k in
                                     ("calibration_date", "split", "parking_replay", "pillar_replay",
                                      "mixed_scenes", "limitations")},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pillar_features.json").write_text(json.dumps(feats, indent=0))
    (OUT / "pillar_models.json").write_text(json.dumps(models))
    (OUT / "pillar_evaluation.json").write_text(json.dumps(evaluation, indent=1))
    print(f"{len(feats)} feature rows, models {list(models)}, evaluation -> {OUT}")


if __name__ == "__main__":
    main()
