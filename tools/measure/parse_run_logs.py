#!/usr/bin/env python3
"""Turn console logs recorded on the car into the measured numbers the README still lacks.

Open items covered (docs/open-items.md):
  M2  ToF refresh rate per sensor      <- '# STATS <label> avg_ms=.. update_hz=.. valid_hz=..' lines
                                          (pico_hub_test.py, or any log that contains them)
  M3  AI loop rate and work time       <- '[ai_run PERF] target=..Hz, actual=..Hz, avg_work=..ms, max_work=..ms'
      with / without colour processing    grouped by the preceding '[ai_run] start ... color_swap=ON|OFF'
  M5  heading correction per wall cal  <- '[gyro_wall_cal] OK using <side>: samples=.., spread=..°, offset a° -> b°'

How to record (on the Pi; the log files stay on your computer, they are git-ignored):
    mkdir -p ~/logs
    python3 AFI_CUP_ORun_V02.py 2>&1 | tee ~/logs/orun_$(date +%m%d_%H%M).log
    python3 ../tools/pico_hub_test.py   2>&1 | tee ~/logs/stats_$(date +%m%d_%H%M).log   # then type: stats

Then, on any computer:
    python3 tools/measure/parse_run_logs.py ~/logs/*.log
It writes docs/data/run_measurements.json and docs/assets/figures/run_measurements.png/.svg
(dark theme), and prints a Markdown table you can paste into README §8.
"""
import json
import re
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "figures"))
from style import AQUA, BLUE, INK, INK2, ORANGE, REPO, save  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402

RE_STATS = re.compile(r"# STATS (\w+) avg_ms=([\d.]+|NA) update_hz=([\d.]+|NA) valid_hz=([\d.]+|NA) "
                      r"samples=(\d+) valid=(\d+)")
RE_START = re.compile(r"\[ai_run\] start.*color_swap=(ON|OFF)")
RE_PERF = re.compile(r"\[ai_run PERF\] target=([\d.]+)Hz, actual=([\d.]+)Hz, avg_work=([\d.]+)ms, max_work=([\d.]+)ms")
RE_CAL = re.compile(r"\[gyro_wall_cal\] OK using (\w+): samples=(\d+), spread=([\d.]+)°, offset (-?[\d.]+)° -> (-?[\d.]+)°")


def num(x):
    return None if x == "NA" else float(x)


def parse(paths):
    tof, perf, cal = {}, {"ON": [], "OFF": [], "unknown": []}, []
    for p in paths:
        mode = "unknown"
        for line in Path(p).read_text(errors="ignore").splitlines():
            if m := RE_STATS.search(line):
                tof.setdefault(m[1], []).append({"avg_ms": num(m[2]), "update_hz": num(m[3]),
                                                 "valid_hz": num(m[4]), "samples": int(m[5]), "valid": int(m[6])})
            elif m := RE_START.search(line):
                mode = m[1]
            elif m := RE_PERF.search(line):
                perf[mode].append({"target_hz": float(m[1]), "actual_hz": float(m[2]),
                                   "avg_work_ms": float(m[3]), "max_work_ms": float(m[4]), "log": Path(p).name})
            elif m := RE_CAL.search(line):
                cal.append({"side": m[1], "samples": int(m[2]), "spread_deg": float(m[3]),
                            "correction_deg": float(m[5]) - float(m[4]), "log": Path(p).name})
    return tof, perf, cal


def summarise(tof, perf, cal):
    out = {"tof": {}, "ai_run": {}, "wall_cal": {}}
    for k, rows in sorted(tof.items()):
        hz = [r["update_hz"] for r in rows if r["update_hz"] is not None]
        vz = [r["valid_hz"] for r in rows if r["valid_hz"] is not None]
        out["tof"][k] = {"windows": len(rows), "update_hz_mean": round(st.mean(hz), 3) if hz else None,
                         "valid_hz_mean": round(st.mean(vz), 3) if vz else None,
                         "valid_ratio": round(sum(r["valid"] for r in rows) / max(1, sum(r["samples"] for r in rows)), 3)}
    for mode, rows in perf.items():
        if rows:
            out["ai_run"][mode] = {"reports": len(rows),
                                   "actual_hz_mean": round(st.mean(r["actual_hz"] for r in rows), 2),
                                   "actual_hz_min": round(min(r["actual_hz"] for r in rows), 2),
                                   "avg_work_ms_mean": round(st.mean(r["avg_work_ms"] for r in rows), 1),
                                   "max_work_ms_max": round(max(r["max_work_ms"] for r in rows), 1)}
    if cal:
        c = [abs(r["correction_deg"]) for r in cal]
        out["wall_cal"] = {"calibrations": len(cal), "abs_correction_deg_mean": round(st.mean(c), 2),
                           "abs_correction_deg_max": round(max(c), 2),
                           "spread_deg_mean": round(st.mean(r["spread_deg"] for r in cal), 2)}
    return out


def figure(tof, perf, cal):
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.8))
    a = axes[0]
    labels = [k for k in ("F", "R1", "R2", "B", "L2", "L1") if k in tof]
    vals = [st.mean([r["update_hz"] for r in tof[k] if r["update_hz"] is not None] or [0]) for k in labels]
    a.bar(labels, vals, color=BLUE)
    a.axhline(1000 / (6 * 45), color=INK2, ls=":", lw=1)
    a.text(len(labels) - 0.5 if labels else 0.5, 1000 / 270 + 0.1, "model 3.7 Hz", ha="right", fontsize=8, color=INK2)
    a.set_title("M2 · ToF refresh rate [Hz]")
    a.grid(axis="x", visible=False)
    b = axes[1]
    for i, (mode, c) in enumerate((("OFF", BLUE), ("ON", ORANGE))):
        rows = perf.get(mode, [])
        if rows:
            b.scatter([i] * len(rows), [r["avg_work_ms"] for r in rows], color=c, s=18, label=f"color_swap {mode}")
            b.scatter([i] * len(rows), [r["max_work_ms"] for r in rows], color=c, s=18, marker="^", alpha=0.6)
    b.axhline(1000 / 15, color=INK2, ls=":", lw=1)
    b.text(1.4, 1000 / 15 + 1, "15 Hz budget 66.7 ms", ha="right", fontsize=8, color=INK2)
    b.set_xticks([0, 1], ["swap OFF", "swap ON"])
    b.set_xlim(-0.6, 1.6)
    b.set_title("M3 · ai_run work per frame [ms]")
    b.legend(fontsize=7.5, loc="upper left")
    c = axes[2]
    if cal:
        c.bar(range(len(cal)), [r["correction_deg"] for r in cal], color=AQUA)
    c.axhline(0, color=INK2, lw=0.8)
    c.set_title("M5 · wall-cal correction [°]")
    c.set_xlabel("calibration #")
    c.grid(axis="x", visible=False)
    fig.suptitle("Measured on the car (parsed from run logs)", x=0.06, ha="left", fontsize=12,
                 fontweight="bold", color=INK)
    fig.tight_layout()
    save(fig, "run_measurements")


def markdown(s):
    lines = ["| Measurement | Value |", "|---|---|"]
    for k, v in s["tof"].items():
        lines.append(f"| ToF {k} refresh / valid rate | {v['update_hz_mean'] or 'n/a'} Hz / {v['valid_hz_mean'] or 'n/a'} Hz "
                     f"({v['windows']} × 10 s windows) |")
    for mode, v in s["ai_run"].items():
        lines.append(f"| ai_run color_swap {mode} | {v['actual_hz_mean']} Hz mean (min {v['actual_hz_min']}), "
                     f"work {v['avg_work_ms_mean']} ms avg / {v['max_work_ms_max']} ms max |")
    if s["wall_cal"]:
        w = s["wall_cal"]
        lines.append(f"| wall calibration | {w['calibrations']} runs, abs. correction {w['abs_correction_deg_mean']}° "
                     f"mean / {w['abs_correction_deg_max']}° max |")
    return "\n".join(lines)


def main():
    paths = [p for p in sys.argv[1:] if Path(p).is_file()]
    if not paths:
        sys.exit(__doc__)
    tof, perf, cal = parse(paths)
    s = summarise(tof, perf, cal)
    s["source_logs"] = [Path(p).name for p in paths]
    out = REPO / "docs" / "data" / "run_measurements.json"
    out.write_text(json.dumps(s, indent=1))
    print("wrote", out.relative_to(REPO))
    figure(tof, perf, cal)
    print()
    print(markdown(s))


if __name__ == "__main__":
    main()
