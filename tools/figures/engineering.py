"""Engineering-reasoning figures (dark theme):

  gear_ratio_tradeoff   why the drive is geared up 1 : 3 (speed vs. force, rule limits)
  pillar_classifier     Surprise Rule height classifier: data + deployed decision regions
  parking_board_eval    effect of the 2026-11-29 parking-board protection (replay counts)
  parking_geometry      side-ToF placement justified with the field geometry
  power_tree            power distribution as built (confirmed vs estimated)

Inputs: datasheet constants written below with their source, constants copied from
src/, and docs/data/pillar_*.json (real calibration and replay results).
"""
import json
import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle, Wedge

from style import (AQUA, BLUE, GRID, INK, INK2, MAGENTA, MUTED, ORANGE, PANEL, RED, REPO, RULE,
                   SURFACE, VIOLET, YELLOW, GREEN, arrow, box, canvas, save, tint)

DATA = REPO / "docs" / "data"

# ---- DYNAMIXEL XL330-M288-T at 5.0 V (ROBOTIS e-Manual) ----------------------
N0_RPM = 103.0         # no-load speed
T_STALL = 0.52         # N·m stall torque (1.47 A)
CAP_RPM = 100.0        # software velocity cap (UnifiedRobotIO: v_cmd * 100 rpm)
AI_LIMIT = {"Obstacle AI (×0.35)": 0.35, "Open AI (×0.50)": 0.50}
# ---- WRO 2026 rules ----------------------------------------------------------
MASS_MAX = 1.5         # kg, rule 11.2
ROUND_S = 180.0        # s, 3-minute round
# Lap length on the corridor centre line: 4 sides of (3000 - corridor width) mm.
LAP_WIDE, LAP_NARROW = 4 * 2.0, 4 * 2.4          # m (1000 mm / 600 mm corridors)
# ---- our car -------------------------------------------------------------------
D_WHEEL = 0.0624       # m, rear wheel diameter: LEGO tyre 62.4 x 20 (size moulded on the
                       # tyre wall, readable in v-photos/left.jpg)
MASS_EST = 0.9         # kg, ESTIMATE from the component masses (README 4.4); weigh to confirm
C_RR = 0.03            # rolling-resistance coefficient, rubber on printed mat (assumed)
A_DES = 1.0            # m/s², design acceleration we want to be able to reach


def gear_ratio_tradeoff():
    g = np.linspace(1, 5, 401)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 4.3))
    # left: ground speed
    for (lab, k), c in zip(AI_LIMIT.items(), (ORANGE, BLUE)):
        v = math.pi * D_WHEEL * k * CAP_RPM * g / 60
        a1.plot(g, v, color=c, lw=2, label=f"{lab}: {k * CAP_RPM:.0f} rpm motor")
    vmax = math.pi * D_WHEEL * CAP_RPM * g / 60
    a1.plot(g, vmax, color=MUTED, lw=1.4, ls="--", label="software cap: 100 rpm motor")
    worst = 3 * LAP_NARROW / ROUND_S
    a1.axhline(worst, color=RED, lw=1.2, ls=":")
    a1.fill_between(g, 0, worst, color=RED, alpha=0.10, lw=0)
    a1.text(4.95, worst - 0.035, f"3 narrow laps in 180 s need ≥ {worst:.2f} m/s average\n"
                               "(before unparking, parking, slow corners)", fontsize=7.6, color=INK2,
            ha="right", va="top")
    a1.set_xlabel("gear-up G  (wheel rev per motor rev)")
    a1.set_ylabel("ground speed  v  [m/s]")
    a1.set_title("Speed: why we gear UP")
    a1.set_ylim(0, 1.7)
    a1.legend(fontsize=7.8, loc="upper left")
    # right: force at the wheel
    f_stall = (T_STALL / g) / (D_WHEEL / 2)
    a2.plot(g, f_stall, color=AQUA, lw=2, label="stall force at the wheels (5.0 V)")
    a2.plot(g, f_stall * 0.5, color=AQUA, lw=1.4, ls="--", label="50 % stall (continuous-duty guide)")
    need = MASS_MAX * 9.81 * C_RR + MASS_MAX * A_DES
    roll = MASS_MAX * 9.81 * C_RR
    a2.axhline(need, color=YELLOW, lw=1.4, ls=":")
    a2.axhline(roll, color=MUTED, lw=1.0, ls=":")
    a2.text(1.05, need + 0.3, f"need: 1.5 kg (rule max), rolling + {A_DES:.0f} m/s² = {need:.1f} N", ha="left",
            va="bottom", fontsize=7.6, color=YELLOW)
    a2.text(1.05, roll + 0.15, f"rolling only = {roll:.2f} N", ha="left", fontsize=7.6, color=INK2)
    est = MASS_EST * 9.81 * C_RR + MASS_EST * A_DES
    a2.axhline(est, color=GREEN, lw=1.2, ls=":")
    a2.text(4.95, est - 0.25, f"our car ≈ {MASS_EST} kg (est.): {est:.1f} N", ha="right", va="top",
            fontsize=7.6, color=GREEN)
    a2.set_xlabel("gear-up G")
    a2.set_ylabel("tractive force  F  [N]")
    a2.set_title("Force: what the gear-up costs")
    a2.set_ylim(0, 18)
    a2.legend(fontsize=7.8, loc="upper right", bbox_to_anchor=(1, 0.88))
    for ax in (a1, a2):
        ax.axvline(3, color=INK, lw=1.2, alpha=0.7)
        ax.text(3.05, ax.get_ylim()[1] * 0.93, "our G = 3", fontsize=8.5, color=INK, fontweight="bold")
    fig.suptitle("Drive sizing: DYNAMIXEL XL330-M288-T at 5 V, LEGO tyre D = 62.4 mm",
                 x=0.06, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    save(fig, "gear_ratio_tradeoff")


# --------------------------------------------------------------------------
def _svm_classes(model, X):
    """Vectorised copy of infer_exported() in pillar_color_processor.py (OvO RBF-SVM)."""
    z = (X - np.asarray(model["mean"])) / np.asarray(model["scale"])
    sv = np.asarray(model["support_vectors"])
    dual = np.asarray(model["dual_coef"])
    k = np.exp(-model["gamma"] * ((z[:, None, :] - sv[None, :, :]) ** 2).sum(-1))
    st = np.r_[0, np.cumsum(model["n_support"])]
    votes = np.zeros((len(X), 3), int)
    margins = np.full((len(X), 3), np.inf)
    idx = 0
    for i in range(3):
        for j in range(i + 1, 3):
            s = k[:, st[i]:st[i + 1]] @ dual[j - 1, st[i]:st[i + 1]] + k[:, st[j]:st[j + 1]] @ dual[i, st[j]:st[j + 1]]
            s += model["intercept"][idx]
            idx += 1
            win = np.where(s > 0, i, j)
            votes[np.arange(len(X)), win] += 1
            for c in (i, j):
                margins[:, c] = np.minimum(margins[:, c], np.abs(s))
    cls = votes.argmax(1)
    margin = np.where(votes.max(1) == 2, margins[np.arange(len(X)), cls], 0)
    return cls, margin


def pillar_classifier():
    feats = json.loads((DATA / "pillar_features.json").read_text())
    models = json.loads((DATA / "pillar_models.json").read_text())
    names = models["red"]["classes"]                       # ['low', 'stand', 'tall']
    col = {"low": ORANGE, "stand": INK, "tall": BLUE}
    mark = {"low": "s", "stand": "o", "tall": "^"}
    lab = {"low": "low 50 mm → swap", "stand": "standard 100 mm → keep", "tall": "tall 150 mm → swap"}
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.6), sharey=True)
    # red: the deployed model uses exactly these two features -> draw its regions
    m = models["red"]
    la = np.linspace(math.log(80 / 76800), math.log(16000 / 76800), 260)
    br = np.linspace(0.15, 1.6, 220)
    LA, BR = np.meshgrid(la, br)
    cls, margin = _svm_classes(m, np.c_[LA.ravel(), BR.ravel()])
    cls = np.where(margin < m["default_margin"], 3, cls).reshape(LA.shape)
    cmap = ListedColormap([tint(ORANGE, 0.22), tint(INK, 0.10), tint(BLUE, 0.22), SURFACE])
    axes[0].pcolormesh(np.exp(LA) * 76800, BR, cls, cmap=cmap, vmin=0, vmax=3, shading="auto", rasterized=True)
    for ax, colour, key in ((axes[0], "red", "box_ratio"), (axes[1], "green", "full_box_ratio")):
        for c in names:
            pts = [f for f in feats if f["color"] == colour and f["label"] == c]
            ax.scatter([p["model_area_pixels"] for p in pts], [p[key] for p in pts], s=22, marker=mark[c],
                       color=col[c], edgecolor=SURFACE, linewidth=0.6, label=f"{lab[c]} ({len(pts)})", zorder=3)
        ax.set_xscale("log")
        ax.set_xlim(80, 16000)
        ax.set_xlabel("pillar pixel area A  (320 × 240 image, log)")
        ax.legend(fontsize=7.6, loc="upper left")
    axes[0].set_ylim(0.15, 1.9)
    axes[0].set_ylabel("width / height of the pillar outline")
    axes[0].set_title("Red: deployed RBF-SVM regions (area + aspect)")
    axes[1].set_title("Green: + bottom-row feature (3-D, points only)")
    axes[0].text(90, 0.2, "dark band = margin < 0.15 → keep the original image", fontsize=7.4, color=INK2)
    fig.suptitle("Surprise Rule: one fixed aspect-ratio threshold cannot work at every distance",
                 x=0.06, ha="left", fontsize=12, fontweight="bold")
    fig.text(0.06, -0.02, "Points: 238 baseline photos (2026-11-15). Regions: model deployed 2026-11-27 "
             "(365 red samples). Source: docs/data/pillar_features.json, pillar_models.json.",
             fontsize=7.8, color=INK2)
    fig.tight_layout()
    save(fig, "pillar_classifier")


def parking_board_eval():
    e = json.loads((DATA / "pillar_evaluation.json").read_text())["parking_board_2026_11_29"]
    p, h, mx = e["parking_replay"], e["parking_replay"]["final_39_holdout"], e["mixed_scenes"]
    groups = [("parking frames\n(all 126 with board)", p["baseline_frames_with_board_recolored"],
               p["updated_frames_with_board_recolored"], p["visible_board_frames"]),
              ("held-out last 39\n(not used for tuning)", h["baseline_frames_with_board_recolored"],
               h["updated_frames_with_board_recolored"], h["visible_board_frames"]),
              ("mixed scenes\n(pillars + board)", mx["baseline_frames_with_board_recolored"],
               mx["updated_frames_with_board_recolored"], mx["frames"])]
    pr = e["pillar_replay"]["before_and_after"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 4.0), gridspec_kw={"width_ratios": [1.35, 1]})
    x = np.arange(len(groups))
    a1.bar(x - 0.19, [100 * g[1] / g[3] for g in groups], 0.36, color=RED, label="before (2026-11-27)")
    a1.bar(x + 0.19, [100 * g[2] / g[3] for g in groups], 0.36, color=AQUA, label="with board protection")
    for i, g in enumerate(groups):
        a1.text(i - 0.19, 100 * g[1] / g[3] + 2, f"{g[1]}/{g[3]}", ha="center", fontsize=8.5, color=INK)
        a1.text(i + 0.19, 100 * g[2] / g[3] + 2, f"{g[2]}/{g[3]}", ha="center", fontsize=8.5, color=INK)
    a1.set_xticks(x, [g[0] for g in groups], fontsize=8.2)
    a1.set_ylim(0, 128)
    a1.set_ylabel("% frames where the magenta board was repainted")
    a1.set_title("Parking board wrongly treated as a red pillar")
    a1.legend(fontsize=8, loc="upper center", ncol=2)
    a1.grid(axis="x", visible=False)
    cats = [("red special\nswapped", pr["red_swapped"], pr["red_should_swap"]),
            ("green special\nswapped", pr["green_swapped"], pr["green_should_swap"]),
            ("standard\nkept", pr["standard_unchanged"], pr["standard_total"])]
    a2.bar(range(3), [100 * c[1] / c[2] for c in cats], 0.55, color=BLUE)
    for i, c in enumerate(cats):
        a2.text(i, 100 * c[1] / c[2] + 2, f"{c[1]}/{c[2]}", ha="center", fontsize=8.5, color=INK)
    a2.set_xticks(range(3), [c[0] for c in cats], fontsize=8.2)
    a2.set_ylim(0, 128)
    a2.set_ylabel("% correct action")
    a2.set_title(f"Pillar decisions: {e['pillar_replay']['decisions_changed']} changed by the fix")
    a2.grid(axis="x", visible=False)
    fig.suptitle("Replay of real 320 × 240 frames on a workstation (no live run yet)", x=0.06, ha="left",
                 fontsize=12, fontweight="bold")
    fig.tight_layout()
    save(fig, "parking_board_eval")


# --------------------------------------------------------------------------
def parking_geometry():
    """Top view of the parking wall run (CCW: outer wall on the right). Units: cm."""
    fig, ax = canvas(132, 64, "Why the side ToFs sit where they are: the parking wall run (CCW, top view)",
                     "Distances in cm from the rules (track, parking element) and from src/ (targets, thresholds). Car body schematic.")
    s = 1.0                                     # 1 data unit = 1 cm
    wall_y = 8
    ax.add_patch(Rectangle((0, wall_y - 2), 132, 2, fc="#8b949e", ec="none"))
    ax.text(1, wall_y - 4.6, "outer wall (100 mm high)", fontsize=8, color=INK2)
    # parking-lot element 20 x 2 cm standing out of the wall, magenta
    px = 96
    ax.add_patch(Rectangle((px, wall_y), 2, 20, fc=MAGENTA, ec="none"))
    ax.add_patch(Rectangle((px + 2, wall_y), 30, 20, fc=tint(MAGENTA, 0.10), ec=MAGENTA, lw=0.8, ls="--"))
    ax.text(px + 17, wall_y + 10, "parking lot\n20 cm wide,\nlength = 1.5 × car", ha="center", va="center",
            fontsize=7.4, color=INK2)
    ax.text(px - 1, wall_y + 21, "magenta element\n20 × 2 × 10 cm", ha="right", fontsize=7.4, color=MAGENTA)
    # car (moving +x), right side facing the wall
    car_y = wall_y + 32                          # d* = 32 cm wall target
    L, W = 26, 16
    cx = 66
    ax.add_patch(FancyBboxPatch((cx - L / 2, car_y), L, W, boxstyle="round,pad=0,rounding_size=2",
                                fc=PANEL, ec=INK2, lw=1.4, zorder=3))
    ax.text(cx, car_y + W / 2, "car  →", ha="center", va="center", fontsize=9, color=INK, fontweight="bold", zorder=4)
    pair = 14.8
    r2 = (cx - pair / 2, car_y)
    r1 = (cx + pair / 2, car_y)
    for (x, y), n in ((r2, "R2 (trailing)"), (r1, "R1 (leading)")):
        ax.add_patch(Wedge((x, y), (car_y - wall_y) / math.cos(math.radians(9)), 270 - 9, 270 + 9, fc=BLUE, alpha=0.16, ec=BLUE, lw=0.6, zorder=1))
        ax.plot(x, y, "o", color=BLUE, ms=6, mec=SURFACE, zorder=5)
        ax.text(x, y + W + 2.5, n, ha="center", fontsize=7.6, color=INK, fontweight="bold")
    # trailing ray to the wall: d* = 32
    ax.annotate("", xy=(r2[0], wall_y), xytext=r2, arrowprops=dict(arrowstyle="<->", color=AQUA, lw=1.4))
    ax.text(r2[0] - 1.2, wall_y + 16, "d_trailing\n= 32 cm\n(target d*)", ha="right", va="center", fontsize=7.6, color=AQUA)
    # leading ray when it reaches the parking element
    lead_x = px + 1
    ax.plot([lead_x], [car_y], "o", color=ORANGE, ms=6, mec=SURFACE, zorder=5)
    ax.add_patch(FancyBboxPatch((lead_x - pair / 2 - L / 2, car_y), L, W, boxstyle="round,pad=0,rounding_size=2",
                                fc="none", ec=ORANGE, lw=1.0, ls="--", zorder=2))
    ax.annotate("", xy=(lead_x, wall_y + 20), xytext=(lead_x, car_y), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax.text(lead_x + 1.5, car_y - 6, "d_leading = 32 − 20\n= 12 cm", fontsize=7.6, color=ORANGE, va="center")
    ax.text(lead_x + 4, car_y + W + 2.5, "a moment later:\nR1 passes the element", fontsize=7.4, color=ORANGE)
    # rule box
    box(ax, 0, 46, 50, 16, "Stop rule in gyro_single_tof_wall_run",
        ["gate: d_trailing within 32 ± 5 cm for 3 frames",
         "stop: d_trailing − d_leading ≥ 15 cm",
         "here: 32 − 12 = 20 cm ≥ 15  ✓ (5 cm margin)",
         "corridor wall (no element): Δ ≈ 0, no stop"], "software", line_size=7.3, align="left")
    ax.text(132, 2, "Pair spacing 14.8 cm: long enough to resolve the wall angle (1 cm difference = 3.9°),\n"
                    "short enough that both rays hit the same 20 cm element edge region.",
            ha="right", fontsize=7.4, color=INK2, va="bottom")
    save(fig, "parking_geometry")


# --------------------------------------------------------------------------
def power_tree():
    fig, ax = canvas(132, 58, "Power distribution (as built)",
                     "Solid = visible on the car / in the code. Dashed = estimated (see docs/open-items.md H5).")
    box(ax, 0, 20, 26, 20, "3 × 18650 Li-ion (3S)", ["Molicel INR18650-P30B", "12.6 V full · 10.8 V nom.",
        "2.85 Ah ≈ 31 Wh", "DC plug as disconnect (est.)"], "power", line_size=7.4)
    box(ax, 34, 33, 30, 15, "Buck converter A", ["adjustable CC/CV", "V/A display", "→ Pi 5 · 5.1 V / 5 A (est.)"],
        "power", line_size=7.4)
    box(ax, 34, 10, 30, 15, "Buck converter B", ["adjustable CC/CV", "V/A display", "→ motors · 5.0 V / 3 A (est.)"],
        "power", line_size=7.4)
    box(ax, 74, 36, 26, 14, "Raspberry Pi 5", ["5 V, sized for 5 A", "(official 27 W supply spec)"], "compute", line_size=7.4)
    box(ax, 106, 44, 26, 10, "Pico 2 + sensors", ["5 V via USB from Pi 5", "3V3 rail → ToF/IMU/colour"], "sensor", line_size=7.0)
    box(ax, 106, 30, 26, 10, "Camera · Sense HAT", ["from Pi 5 CSI / header"], "sensor", line_size=7.0)
    box(ax, 74, 8, 26, 18, "DYNAMIXEL bus power", ["XL330 ID 1 drive", "XL330 ID 2 steering",
                                                "3.7–6.0 V, 5.0 V rec.", "(U2D2 carries data only)"], "actuator", line_size=7.2)
    box(ax, 106, 8, 26, 18, "Worst case on DXL bus", ["2 × 1.47 A stall @ 5 V", "= 2.94 A → 14.7 W",
                                                      "converter limit must exceed it"], "neutral", line_size=7.2)
    arrow(ax, (26, 34), (34, 40), color=YELLOW)
    arrow(ax, (26, 26), (34, 18), color=YELLOW)
    arrow(ax, (64, 41), (74, 43), "5 V", color=YELLOW, label_offset=(0, 0.4))
    arrow(ax, (64, 17), (74, 17), "5 V", color=YELLOW, label_offset=(0, 0.4))
    arrow(ax, (100, 46), (106, 49), color=BLUE)
    arrow(ax, (100, 40), (106, 35), color=BLUE)
    arrow(ax, (100, 17), (106, 17), color=MUTED, dashed=True)
    ax.text(0, 2, "Why two converters: motor current steps (stall, reversing) must not pull the Pi 5 rail down;\n"
                  "a separate rail keeps a brown-out on the motor side from rebooting the computer. "
                  "Set points and A/B assignment are estimates (README 5.2).",
            fontsize=7.6, color=INK2, va="bottom")
    save(fig, "power_tree")


ALL = [gear_ratio_tradeoff, pillar_classifier, parking_board_eval, parking_geometry, power_tree]


# --------------------------------------------------------------------------
def vehicle_dimensions():
    """Dimensioned side and top view. All lengths in mm; values are photo ESTIMATES
    (README 4.4) except the tyre sizes, which are moulded on the LEGO tyres."""
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    L, Wd, H = 230, 120, 200                 # overall (est.)
    xf, xr = 78, 188                         # front / rear axle from the front tip (wheelbase 110)
    Rr, Rf = 62.4 / 2, 30.4 / 2
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.4, 4.9), gridspec_kw=dict(width_ratios=[1.05, 1]))

    def dim(ax, p, q, text, off=(0, 0), color=INK2, rot=0):
        ax.annotate("", p, q, arrowprops=dict(arrowstyle="<|-|>", color=color, lw=1.0, shrinkA=0, shrinkB=0))
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, ha="center", va="center",
                fontsize=8, color=color, rotation=rot, bbox=dict(boxstyle="round,pad=0.15", fc=SURFACE, ec="none"))

    # ---- side view (front on the left) --------------------------------------
    a = a1
    a.add_patch(FancyBboxPatch((30, 18), 195, 112, boxstyle="round,pad=0,rounding_size=4",
                               fc=tint(BLUE, 0.18), ec=BLUE, lw=1.4))
    a.text(150, 108, "electronics deck\nPi 5 · Pico 2 · converters", ha="center", fontsize=7.5, color=INK2)
    a.add_patch(Rectangle((38, 130), 7, 52, fc=tint(MUTED, 0.3), ec=MUTED, lw=1))            # camera mast
    cam = Rectangle((0, 168), 44, 22, angle=-30, rotation_point=(22, 179), fc=tint(AQUA, 0.25), ec=AQUA, lw=1.4)
    a.add_patch(cam)
    a.text(52, 186, "camera, lens ≈ 160 mm\ntilted ≈ 30° down", fontsize=7.4, color=AQUA)
    for x, r in ((xf, Rf), (xr, Rr)):
        a.add_patch(Circle((x, r), r, fc="#1b1f24", ec=INK2, lw=1.4))
        a.add_patch(Circle((x, r), r * 0.45, fc=tint(MUTED, 0.4), ec="none"))
    for x, lab in ((62, "L1"), (210, "L2")):
        a.add_patch(Rectangle((x - 9, 62), 18, 12, fc=tint(YELLOW, 0.3), ec=YELLOW, lw=1.2))
        a.text(x, 80, lab, ha="center", fontsize=8, color=YELLOW, fontweight="bold")
    a.axhline(0, color=RULE, lw=1.2)
    dim(a, (0, -14), (L, -14), f"length ≈ {L}", (0, 0))
    dim(a, (xf, -30), (xr, -30), "wheelbase ≈ 110", (0, 0))
    dim(a, (240, 0), (240, H), f"height ≈ {H}", (0, 0), rot=90)
    dim(a, (62, -2), (62, 62), "", color=YELLOW)
    a.text(66, 38, "≈ 68", fontsize=7.6, color=YELLOW)
    dim(a, (62, 88), (210, 88), "side ToF spacing 148 (code)", (0, 0), color=YELLOW)
    a.text(xr, -48, "rear tyre 62.4 × 20", ha="center", fontsize=7.6, color=INK2)
    a.text(xf, -48, "front tyre 30.4 × 14", ha="center", fontsize=7.6, color=INK2)
    a.set_xlim(-8, 262); a.set_ylim(-58, 215); a.set_aspect("equal"); a.axis("off")
    a.set_title("Side view (front on the left)", loc="left", fontsize=10.5)

    # ---- top view (front on the left) ---------------------------------------
    a = a2
    a.add_patch(FancyBboxPatch((30, -50), 195, 100, boxstyle="round,pad=0,rounding_size=4",
                               fc=tint(BLUE, 0.18), ec=BLUE, lw=1.4))
    a.add_patch(Rectangle((0, -22), 40, 44, fc="none", ec=AQUA, lw=1.2, ls="--"))
    a.text(12, 28, "camera (above)", ha="left", va="bottom", fontsize=7.4, color=AQUA)
    for x, t, w in ((xf, 90, 14), (xr, 95, 20)):
        for s in (-1, 1):
            a.add_patch(Rectangle((x - (Rf if x == xf else Rr), s * t / 2 - w / 2), 2 * (Rf if x == xf else Rr), w,
                                  fc="#1b1f24", ec=INK2, lw=1.2))
    for x, lab, s in ((62, "L1", 1), (210, "L2", 1), (62, "R1", -1), (210, "R2", -1)):
        a.add_patch(Rectangle((x - 9, s * 58 - 3), 18, 6, fc=tint(YELLOW, 0.3), ec=YELLOW, lw=1))
        a.text(x, s * 70, lab, ha="center", va="center", fontsize=7.6, color=YELLOW, fontweight="bold")
    a.add_patch(Rectangle((26, -9), 6, 18, fc=tint(YELLOW, 0.3), ec=YELLOW, lw=1)); a.text(36, -16, "F", fontsize=7.6, color=YELLOW)
    a.add_patch(Rectangle((224, -9), 6, 18, fc=tint(YELLOW, 0.3), ec=YELLOW, lw=1)); a.text(233, -3, "B", fontsize=7.6, color=YELLOW)
    dim(a, (250, -Wd / 2), (250, Wd / 2), f"width ≈ {Wd}", rot=90)
    dim(a, (xr - 45, -47.5), (xr - 45, 47.5), "rear track ≈ 95", rot=90)
    dim(a, (xf + 28, -45), (xf + 28, 45), "front track ≈ 90", rot=90)
    a.set_xlim(-8, 262); a.set_ylim(-85, 85); a.set_aspect("equal"); a.axis("off")
    a.set_title("Top view (front on the left)", loc="left", fontsize=10.5)
    fig.suptitle("Vehicle dimensions [mm]: photo estimates (±10 mm) except tyre sizes; limits 300 × 200 × 300 mm",
                 x=0.02, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    save(fig, "vehicle_dimensions")


ALL.append(vehicle_dimensions)
