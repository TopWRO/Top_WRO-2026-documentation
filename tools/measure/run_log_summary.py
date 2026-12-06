#!/usr/bin/env python3
"""Summarise the per-run test log docs/data/run_log.csv (README section 8.3).

One row per run. Fill a row right after the run and change `status` from `planned` to
`done`. Columns:
  run, date, challenge (Open/Obstacle), direction (CW/CCW), layout, program, model,
  color_swap (on/off), surprise_pillar (yes/no), status (planned/done),
  laps (0-3), time_s, parked (yes/no/-), surprise_passed (0-3 or -), failure, notes
A run counts as a success when laps == 3 and, for Obstacle, parked == yes.

    python3 tools/measure/run_log_summary.py
prints a Markdown table for README 8.3 and writes docs/assets/figures/run_log_summary.png/.svg.
Rows with status `planned` are counted as planned and never as results.
"""
import csv
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "figures"))
from style import BLUE, INK2, ORANGE, REPO, save  # noqa: E402

LOG = REPO / "docs" / "data" / "run_log.csv"


def groups(rows):
    out = {}
    for r in rows:
        key = (r["challenge"], r["direction"], r["color_swap"])
        out.setdefault(key, []).append(r)
    return out


def summarise(rows):
    table = []
    for (ch, d, sw), rs in groups(rows).items():
        done = [r for r in rs if r["status"] == "done"]
        ok = [r for r in done if r["laps"] == "3" and (ch == "Open" or r["parked"] == "yes")]
        times = [float(r["time_s"]) for r in ok if r["time_s"]]
        park = [r for r in done if r["parked"] in ("yes", "no")]
        surp = [int(r["surprise_passed"]) for r in done if r["surprise_passed"].isdigit()]
        table.append(dict(challenge=ch, direction=d, swap=sw, planned=len(rs), done=len(done), ok=len(ok),
                          time=f"{st.mean(times):.0f} s (best {min(times):.0f} s)" if times else "-",
                          park=f"{sum(r['parked'] == 'yes' for r in park)}/{len(park)}" if park else "-",
                          surprise=f"{sum(surp)}/{3 * len(surp)}" if surp else "-",
                          failures="; ".join(sorted({r['failure'] for r in done if r['failure']})) or "-"))
    return table


def markdown(table):
    lines = ["| Challenge | Dir. | Colour swap | Runs done / planned | Success | Mean time | Parked | Surprise passes | Failure causes |",
             "|---|---|---|---|---|---|---|---|---|"]
    for t in table:
        succ = f"{t['ok']}/{t['done']}" if t["done"] else "-"
        lines.append(f"| {t['challenge']} | {t['direction']} | {t['swap']} | {t['done']} / {t['planned']} | {succ} | "
                     f"{t['time']} | {t['park']} | {t['surprise']} | {t['failures']} |")
    return "\n".join(lines)


def figure(table):
    import matplotlib.pyplot as plt
    labels = [f"{t['challenge']}\n{t['direction']}" + ("\nswap" if t["swap"] == "on" else "") for t in table]
    fig, ax = plt.subplots(figsize=(9, 3.4))
    x = range(len(table))
    ax.bar(x, [t["planned"] for t in table], color=INK2, alpha=0.25, label="planned")
    ax.bar(x, [t["done"] for t in table], color=BLUE, label="done")
    ax.bar(x, [t["ok"] for t in table], color=ORANGE, width=0.5, label="success")
    ax.set_xticks(list(x), labels, fontsize=8)
    ax.set_ylabel("runs")
    ax.set_title("Track test log: runs per configuration")
    ax.legend(fontsize=8)
    fig.tight_layout()
    save(fig, "run_log_summary")


def main():
    rows = list(csv.DictReader(LOG.open()))
    table = summarise(rows)
    print(markdown(table))
    figure(table)


if __name__ == "__main__":
    main()
