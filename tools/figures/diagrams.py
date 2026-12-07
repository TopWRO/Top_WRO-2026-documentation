"""Block diagrams: hardware topology, Pico pinout, software architecture,
control loop and vehicle layout / ToF field of view.

Every number drawn here is taken from src/ (pins, addresses, rates, gains).
Things the code cannot tell us (power system, exact sensor positions,
chassis dimensions) are drawn dashed and labelled est. (estimate).
"""
import math

from matplotlib.patches import Circle, FancyBboxPatch, Rectangle, Wedge

from style import (AQUA, BLUE, INK, INK2, MUTED, ORANGE, PANEL, RULE, SURFACE, VIOLET, YELLOW, arrow, box,
                   canvas, legend_roles, save)


# --------------------------------------------------------------------------
THUMBS = {  # block -> (image, optional crop box in pixels); photos with a caption bar are cropped above it
    "bno": ("docs/assets/components/bno085.jpg", None),
    "tof": ("docs/assets/photos/tof_installed.jpg", (60, 560, 980, 1180)),
    "tcs": ("docs/assets/photos/color_sensor.jpg", None),
    "pico": ("docs/assets/components/raspberry_pi_pico.jpg", None),
    "power": ("docs/assets/photos/battery.jpg", (330, 520, 1060, 1250)),
    "pi5": ("docs/assets/components/raspberry_pi_5.jpg", None),
    "cam": ("docs/assets/components/camera_module.jpg", None),
    "hat": ("docs/assets/photos/sense_hat_installed.jpg", (300, 520, 1000, 1080)),
    "u2d2": ("docs/assets/components/u2d2.jpg", None),
    "id1": ("docs/assets/components/dynamixel_xl330.jpg", (125, 160, 675, 710)),
    "id2": ("docs/assets/components/dynamixel_xl330_side.jpg", None),
}


def _thumb(key, px=360):
    """Square thumbnail (numpy array) of a component picture; caption bars are cut off."""
    import numpy as np
    from PIL import Image
    from style import REPO
    path, crop = THUMBS[key]
    im = Image.open(REPO / path).convert("RGB")
    if crop is None and path.startswith("docs/assets/photos/"):
        crop = (0, 0, im.width, im.height - 92)            # drop the dark caption bar
    if crop:
        im = im.crop(crop)
    side = min(im.size)
    l, t = (im.width - side) // 2, (im.height - side) // 2
    im = im.crop((l, t, l + side, t + side)).resize((px, px), Image.LANCZOS)
    return np.asarray(im)


def photo_box(ax, x, y, w, h, title, lines, role, key, dashed=False):
    """Block with the part's picture on the left and its title and details on the right."""
    from matplotlib.patches import FancyBboxPatch as FB
    from style import ROLE
    edge, fill = ROLE[role]
    ax.add_patch(FB((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", linewidth=1.6,
                    edgecolor=edge, facecolor=fill, linestyle="--" if dashed else "-", zorder=2))
    s = min(h - 2.4, 0.46 * w)
    ix, iy = x + 1.2, y + (h - s) / 2
    ax.imshow(_thumb(key), extent=(ix, ix + s, iy, iy + s), zorder=3, interpolation="lanczos")
    ax.add_patch(Rectangle((ix, iy), s, s, fill=False, edgecolor=edge, linewidth=0.8, zorder=4))
    tx = ix + s + 1.6
    n = len(lines)
    top = y + h / 2 + (n * 1.6) / 2 + 0.9
    ax.text(tx, top, title, ha="left", va="top", fontsize=9.4, fontweight="bold", color=INK, zorder=4)
    for i, ln in enumerate(lines):
        ax.text(tx, top - 2.3 - i * 1.65, ln, ha="left", va="top", fontsize=7.4, color=INK2, zorder=4)


def system_topology():
    W = 4 * 46 + 3 * 10
    fig, ax = canvas(W, 92, "System hardware topology",
                     "Signal paths of the 2026 vehicle with a picture of each part. "
                     "Interfaces, addresses and rates come from src/.")
    c1, c2, c3, c4, w = 0, 56, 112, 168, 46
    photo_box(ax, c1, 68, w, 18, "BNO085 IMU", ["UART-RVC, 115200 baud", "Pico GP0 / GP1", "continuous yaw"], "sensor", "bno")
    photo_box(ax, c1, 40, w, 24, "6 × ToF distance", ["F: VL53L4CX", "R1 R2 B L2 L1:", "VL53L4CD", "I2C1 400 kHz", "0x2A–0x2F",
                                                     "XSHUT GP16–21"], "sensor", "tof")
    photo_box(ax, c1, 16, w, 18, "TCS34725 colour", ["I2C0 100 kHz @ 0x29", "Pico GP4 / GP5", "LED on GP6"], "sensor", "tcs")
    photo_box(ax, c2, 40, w, 26, "Pi Pico 2", ["RP2350 · MicroPython", "core 0: USB, IMU,", "colour", "core 1: ToF", "round-robin",
                                              "20 Hz frames"], "compute", "pico")
    photo_box(ax, c2, 6, w, 24, "Power distribution", ["3 × 18650 (3S)", "→ 2 × buck converter", "→ 5 V: Pi 5 · DXL bus",
                                                       "(A → Pi 5, B → motors: est.)"], "power", "power", dashed=True)
    photo_box(ax, c3, 70, w, 18, "Camera (CSI)", ["LoveRPi 5 MP · 170°", "320 × 240 → 160 × 120", "exposure / AWB locked"], "sensor", "cam")
    photo_box(ax, c3, 36, w, 28, "Raspberry Pi 5", ["DonkeyCar CNN", "@ 15 Hz", "UnifiedRobotIO", "@ 20 Hz", "motion primitives",
                                                   "@ 20 Hz", "Python 3 · venv"], "compute", "pi5")
    photo_box(ax, c3, 6, w, 20, "Sense HAT", ["joystick:", "CW/CCW confirm", "8 × 8 LED: status"], "ui", "hat")
    photo_box(ax, c4, 68, w, 20, "XL330 ID 1", ["drive · velocity", "1 : 3 to the wheels", "odometry 4096 /rev"], "actuator", "id1")
    photo_box(ax, c4, 41, w, 18, "ROBOTIS U2D2", ["USB ↔ TTL", "57600 bps", "Protocol 2.0"], "actuator", "u2d2")
    photo_box(ax, c4, 12, w, 20, "XL330 ID 2", ["steering · position", "centre 2016, ±40°"], "actuator", "id2")
    arrow(ax, (c1 + w, 77), (c2, 60), color=AQUA)
    arrow(ax, (c1 + w, 52), (c2, 53), color=AQUA)
    arrow(ax, (c1 + w, 25), (c2, 45), color=AQUA)
    arrow(ax, (c2 + w, 53), (c3, 53), "USB CDC", both=True, color=BLUE)
    arrow(ax, (c3 + w / 2, 70), (c3 + w / 2, 64), "CSI", color=AQUA, label_offset=(4, -1.6))
    arrow(ax, (c2 + w, 22), (c3, 38), "5 V", color=YELLOW, label_offset=(-3, 0.2))
    arrow(ax, (c3 + w / 2, 26), (c3 + w / 2, 36), "40-pin header", both=True, color=VIOLET, label_offset=(8.5, -1.2))
    arrow(ax, (c3 + w, 50), (c4, 50), "USB", color=ORANGE)
    arrow(ax, (c4 + w / 2, 59), (c4 + w / 2, 68), "TTL bus", both=True, color=ORANGE, label_offset=(6, -1.2))
    arrow(ax, (c4 + w / 2, 41), (c4 + w / 2, 32), "Protocol 2.0", both=True, color=ORANGE, label_offset=(7.5, -1.2))
    legend_roles(ax, 0, -1, ["compute", "sensor", "actuator", "ui", "power"],
                 ["compute", "sensing", "actuation", "user interface", "power"])
    ax.set_ylim(-2, 92)
    save(fig, "system_topology")


# --------------------------------------------------------------------------
PICO_LEFT = ["GP0", "GP1", "GND", "GP2", "GP3", "GP4", "GP5", "GND", "GP6", "GP7",
             "GP8", "GP9", "GND", "GP10", "GP11", "GP12", "GP13", "GND", "GP14", "GP15"]
PICO_RIGHT = ["VBUS", "VSYS", "GND", "3V3_EN", "3V3(OUT)", "ADC_VREF", "GP28", "GND", "GP27", "GP26",
              "RUN", "GP22", "GND", "GP21", "GP20", "GP19", "GP18", "GND", "GP17", "GP16"]

LEFT_USE = {
    "GP0": ("UART0 TX (configured, unused by RVC)", MUTED),
    "GP1": ("UART0 RX  ←  BNO085 TX · 115200 RVC", AQUA),
    "GP2": ("I2C1 SDA  ↔  ToF bus (6 sensors)", BLUE),
    "GP3": ("I2C1 SCL  ↔  ToF bus · 400 kHz", BLUE),
    "GP4": ("I2C0 SDA  ↔  TCS34725 @ 0x29", ORANGE),
    "GP5": ("I2C0 SCL  ↔  TCS34725 · 100 kHz", ORANGE),
    "GP6": ("Colour-sensor LED enable (high)", ORANGE),
}
RIGHT_USE = {
    "GP21": ("XSHUT R1 · VL53L4CD · 0x2B", BLUE),
    "GP20": ("XSHUT F  · VL53L4CX · 0x2A", BLUE),
    "GP19": ("XSHUT B  · VL53L4CD · 0x2D", BLUE),
    "GP18": ("XSHUT R2 · VL53L4CD · 0x2C", BLUE),
    "GP17": ("XSHUT L1 · VL53L4CD · 0x2F", BLUE),
    "GP16": ("XSHUT L2 · VL53L4CD · 0x2E", BLUE),
}


def pico_pinout():
    fig, ax = canvas(132, 64, "Pico 2 sensor-hub wiring",
                     "Signal pins used by src/pico2 (main.py, sensor_hub_tof.py). Sensor supply: Pico 3V3(OUT) pin 36 / GND pin 38 (est.).")
    bx, bw, top, step = 56, 20, 56, 2.55
    ax.add_patch(FancyBboxPatch((bx, top - 20 * step - 1.2), bw, 20 * step + 3.4,
                                boxstyle="round,pad=0,rounding_size=1.2", fc="#2f6b3a", ec="#1e4a27", lw=1.5))
    ax.add_patch(Rectangle((bx + bw / 2 - 3, top + 1.0), 6, 2.6, fc="#c9c9c4", ec=INK2, lw=1))
    ax.text(bx + bw / 2, top + 4.5, "USB  →  Raspberry Pi 5  (/dev/ttyACM0)", ha="center", va="bottom",
            fontsize=8.5, color=INK, fontweight="bold")
    ax.text(bx + bw / 2, top - 10 * step, "Raspberry Pi\nPico 2\n(RP2350)", ha="center", va="center",
            fontsize=9.5, color="white", fontweight="bold")
    for i in range(20):
        y = top - i * step
        for side, names, use in ((0, PICO_LEFT, LEFT_USE), (1, PICO_RIGHT, RIGHT_USE)):
            name = names[i]
            px = bx if side == 0 else bx + bw
            used = name in use
            colour = use[name][1] if used else "#9fb8a3"
            ax.add_patch(Circle((px, y), 0.62, fc=colour if used else "#5b7a60", ec="#1e4a27", lw=0.8, zorder=3))
            pin_no = i + 1 if side == 0 else 40 - i
            ax.text(px + (1.3 if side == 0 else -1.3), y, f"{name}", ha="left" if side == 0 else "right",
                    va="center", fontsize=6.6, color="white" if used else "#d8e2d9", zorder=4,
                    fontweight="bold" if used else "normal")
            ax.text(px + (-1.4 if side == 0 else 1.4), y, str(pin_no), ha="right" if side == 0 else "left",
                    va="center", fontsize=6, color=MUTED)
            if used:
                label, c = use[name]
                x_end = bx - 7 if side == 0 else bx + bw + 7
                ax.plot([px - 3.4 if side == 0 else px + 3.4, x_end], [y, y], color=c, lw=1.6, zorder=2)
                ax.text(x_end + (-0.8 if side == 0 else 0.8), y, label, ha="right" if side == 0 else "left",
                        va="center", fontsize=7.8, color=INK, bbox=dict(boxstyle="round,pad=0.25", fc=SURFACE, ec=c, lw=1))
    # device boxes
    box(ax, 0, 14, 30, 10, "ToF bus (I2C1)", ["F, R1, R2, B, L2, L1 share SDA/SCL;", "one XSHUT line each"], "sensor", line_size=7.5)
    box(ax, 0, 2, 30, 10, "Start-up addressing", ["all XSHUT low → wake one sensor at", "0x29 → move to 0x2A … 0x2F"], "neutral", line_size=7.5)
    box(ax, 100, 38, 32, 12, "Output frame (20 Hz)", ["degree, F, R1, R2, B, L2, L1,", "C1R, C1G, C1B, C1C"], "compute", line_size=7.5)
    save(fig, "pico_wiring_pinout")


# --------------------------------------------------------------------------
def software_architecture():
    fig, ax = canvas(132, 80, "Software architecture and threads",
                     "Who owns which resource. Arrows are data flow; the main thread never touches a serial port.")
    # (x, y, w, h, name, label position) - labels sit where no arrow crosses
    lanes = [(0, 58, 132, 18, "Raspberry Pi 5 · main thread", (130.8, 75.4, "right", "top")),
             (0, 34, 132, 21, "Raspberry Pi 5 · UnifiedRobotIO thread (20 Hz)", (68, 54.4, "left", "top")),
             (0, 2, 93, 28, "Raspberry Pi Pico 2 (MicroPython, dual-core)", (25, 29.4, "left", "top")),
             (95, 2, 37, 28, "USB peripheral of the Pi 5", (96.2, 2.8, "left", "bottom"))]
    for x, y, w, h, name, (lx, ly, ha, va) in lanes:
        ax.add_patch(Rectangle((x, y), w, h, fc=PANEL, ec=RULE, lw=1))
        ax.text(lx, ly, name, fontsize=8.5, color=INK2, va=va, ha=ha, fontweight="bold")
    box(ax, 4, 62, 30, 10, "Run script", ["AFI_CUP_ORun_V02 / FRun", "challenge sequence"], "software")
    box(ax, 40, 62, 50, 10, "CarController primitives (20 Hz loops)",
        ["gyro_run · gyro_turn · gyro_run_tof · motor_run", "gyro_single_tof_wall_run · calibrate_gyro_from_side_wall"], "software")
    box(ax, 96, 61, 32, 12, "ai_run (15 Hz)", ["camera 320×240 → pillar colour", "processor (optional) → 160×120", "→ KerasLinear → steer, throttle"], "software", line_size=7.4)
    box(ax, 4, 38, 34, 13, "Pico frame parser", ["latest complete line only", "+ heading offset / scale",
                                                  "+ gyro reset request"], "actuator", line_size=7.6)
    box(ax, 44, 38, 40, 13, "Target mailbox → DXL writes", ["steering goal position (ID 2)", "drive goal velocity (ID 1)",
                                                             "latest value, no queue"], "actuator", line_size=7.6)
    box(ax, 90, 38, 38, 13, "Odometry", ["Present Position (ID 1)", "→ wheel-equivalent degrees"], "actuator", line_size=7.6)
    box(ax, 4, 6, 40, 18, "Core 0 (main.py)", ["USB serial owner + command parser", "BNO085 RVC decode, yaw unwrap",
                                               "TCS34725 read", "print frame every 50 ms"], "sensor", line_size=7.6)
    box(ax, 52, 6, 38, 18, "Core 1 (sensor_hub_tof.py)", ["owns I2C1 + XSHUT", "6 ToF strict round-robin",
                                                          "40 ms budget each (~3.5 Hz)", "publishes via lock"], "sensor", line_size=7.6)
    box(ax, 99, 6, 29, 18, "U2D2 → DYNAMIXEL", ["ID 1 drive", "ID 2 steering", "TTL, Protocol 2.0"], "neutral", line_size=7.6)
    arrow(ax, (34, 67), (40, 67), color=BLUE)
    arrow(ax, (90, 67), (96, 67), color=BLUE)
    arrow(ax, (21, 51), (21, 62), "get_sensor_data()", color=ORANGE, label_offset=(0, 1.0))
    arrow(ax, (64, 62), (64, 51), "set_steering / set_throttle", color=BLUE, label_offset=(0, 1.0))
    arrow(ax, (109, 51), (109, 62), "get_wheel_degrees()", color=ORANGE, label_offset=(0, 1.0))
    arrow(ax, (21, 24), (21, 38), "USB CDC frames 20 Hz", color=AQUA, label_offset=(0, 2.0))
    arrow(ax, (44, 15), (52, 15), color=AQUA, both=True)
    ax.text(48, 17.2, "lock", ha="center", fontsize=7.4, color=INK2)
    arrow(ax, (64, 38), (104, 24), "TTL bus", color=ORANGE, rad=0.15, label_offset=(10, -0.5))
    arrow(ax, (110, 24), (110, 38), color=ORANGE)
    save(fig, "software_architecture")


# --------------------------------------------------------------------------
def control_loop():
    fig, ax = canvas(132, 44, "Cascade controller of gyro_single_tof_wall_run",
                     "Outer loop: side-ToF wall distance shifts the heading target. Inner loop: heading P-control drives the steering motor.")

    def summer(x, y, second="−", from_top=False):
        """Summing junction: '+' for the left input, `second` beside the top/bottom input."""
        ax.add_patch(Circle((x, y), 2.0, fc=SURFACE, ec=INK, lw=1.4, zorder=3))
        ax.text(x - 3.4, y + 0.7, "+", fontsize=9, color=INK2)
        ax.text(x + 1.0, y + 2.4 if from_top else y - 4.4, second, fontsize=9, color=INK2)

    y = 24
    ax.text(0, y + 1.4, "d*", fontsize=10, fontweight="bold", va="bottom")
    ax.text(0, y - 1.8, "wall target", fontsize=7.4, color=INK2, va="top")
    arrow(ax, (5, y), (12, y))
    summer(14, y, "−", from_top=True)
    arrow(ax, (16, y), (22, y), "e_d", label_offset=(0, 0.6))
    box(ax, 22, y - 6, 22, 12, "Wall gain g(|e|)", ["deadband 0.7 cm", "1.5 / 2.5 / 4.0 °/cm", "clamp ±22°"], "software", line_size=7.2)
    arrow(ax, (44, y), (50, y), "Δψ", label_offset=(0, 0.6))
    summer(52, y, "+", from_top=True)
    ax.text(52, y + 9.5, "ψ_ref (lap heading, e.g. −1080°)", ha="center", fontsize=7.4, color=INK2)
    arrow(ax, (52, y + 9), (52, y + 2))
    arrow(ax, (54, y), (59, y), "ψ*", label_offset=(0, 0.6))
    summer(61, y, "−")
    arrow(ax, (63, y), (68, y), "e_ψ", label_offset=(0, 0.6))
    box(ax, 68, y - 6, 18, 12, "Heading P", ["u = k_p · e_ψ", "k_p = 0.03", "clamp ±1, × sign(v)"], "software", line_size=7.2)
    arrow(ax, (86, y), (91, y), "u", label_offset=(0, 0.6))
    box(ax, 91, y - 6, 18, 12, "Steering motor", ["× 1.1, ±40°", "DXL ID 2", "position mode"], "actuator", line_size=7.2)
    arrow(ax, (109, y), (114, y))
    box(ax, 114, y - 6, 18, 12, "Vehicle", ["kinematics", "(bicycle model)"], "neutral", line_size=7.2)
    # feedback paths
    ax.plot([123, 123, 61, 61], [y - 6, 6, 6, y - 2], color=AQUA, lw=1.4)
    ax.text(92, 6.6, "ψ  ←  BNO085 → Pico (unwrap) → Pi (sign, scale, wall offset)", ha="center", fontsize=7.6, color=INK2,
            bbox=dict(boxstyle="round,pad=0.15", fc=SURFACE, ec="none"))
    ax.plot([127, 127, 14, 14], [y + 6, y + 14, y + 14, y + 2], color=AQUA, lw=1.4)
    ax.text(86, y + 14.6, "d  ←  trailing side ToF (R2 / L2 forward) → EMA α = 0.5, hold 0.5 s on dropout",
            ha="center", fontsize=7.6, color=INK2, bbox=dict(boxstyle="round,pad=0.15", fc=SURFACE, ec="none"))
    arrow(ax, (61, 7), (61, y - 2), color=AQUA)
    arrow(ax, (14, y + 13), (14, y + 2), color=AQUA)
    save(fig, "control_cascade")


# --------------------------------------------------------------------------
def vehicle_layout():
    """Top view: module placement and ToF fields of view (schematic)."""
    fig, ax = canvas(132, 112, "Sensor layout and ToF field of view (top view, schematic)",
                     "Sensor names, roles and the 14.8 cm side-pair spacing are from src/. Body ≈ 230 × 120 mm (est.). Not to scale.")
    cx, cy = 66, 58
    L, W = 34, 20   # schematic body (no real dimensions yet)
    ax.add_patch(FancyBboxPatch((cx - W / 2, cy - L / 2), W, L, boxstyle="round,pad=0,rounding_size=3",
                                fc=PANEL, ec=INK2, lw=1.6, zorder=2))
    for sx in (-1, 1):
        for sy, c in ((1, ORANGE), (-1, ORANGE)):
            ax.add_patch(Rectangle((cx + sx * (W / 2) - (1.6 if sx > 0 else 2.4) + (0.8 if sx > 0 else 0),
                                    cy + sy * (L / 2 - 6) - 3), 2.4, 6, fc="#484f58", ec="none", zorder=1))
    ax.text(cx, cy + L / 2 - 4.2, "steering\n(DXL ID 2)", ha="center", va="center", fontsize=6.8, color=INK2, zorder=3)
    ax.text(cx, cy - L / 2 + 4.2, "drive (DXL ID 1)\n1 : 3 gear-up", ha="center", va="center", fontsize=6.8, color=INK2, zorder=3)
    ax.text(cx, cy + 3, "Pi 5 + Pico 2", ha="center", va="center", fontsize=7.6, color=INK, fontweight="bold", zorder=3)
    ax.text(cx, cy - 1.4, "BNO085 · camera", ha="center", va="center", fontsize=6.8, color=INK2, zorder=3)
    ax.text(cx - W / 2 - 13, cy + L / 2 + 1, "▲ forward", ha="center", va="center", fontsize=8.5,
            color=INK, fontweight="bold")

    half = 9.0          # VL53L4CD / VL53L4CX: 18° full field of view (datasheet)
    rng = 24.0          # drawn cone length (schematic; firmware gate is 2..120 cm)
    pair = 14.8 / 34 * L  # side pair spacing drawn in proportion to the body
    sensors = [("F", cx, cy + L / 2, 90, "VL53L4CX"), ("B", cx, cy - L / 2, 270, "VL53L4CD"),
               ("R1", cx + W / 2, cy + pair / 2, 0, "right-front"), ("R2", cx + W / 2, cy - pair / 2, 0, "right-rear"),
               ("L1", cx - W / 2, cy + pair / 2, 180, "left-front"), ("L2", cx - W / 2, cy - pair / 2, 180, "left-rear")]
    for name, x, y, ang, sub in sensors:
        ax.add_patch(Wedge((x, y), rng, ang - half, ang + half, fc=BLUE, alpha=0.30, ec=BLUE, lw=0.9, zorder=1))
        ax.add_patch(Circle((x, y), 1.1, fc=BLUE, ec=SURFACE, lw=1.0, zorder=4))
        tx = x + (rng + 3.5) * math.cos(math.radians(ang))
        ty = y + (rng + 3.5) * math.sin(math.radians(ang))
        ax.text(tx, ty, f"{name}\n{sub}", ha="center", va="center", fontsize=7.6, color=INK, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc=SURFACE, ec=RULE))
    # spacing dimension on the right side
    xd = cx + W / 2 + 3.2
    ax.annotate("", xy=(xd, cy + pair / 2), xytext=(xd, cy - pair / 2),
                arrowprops=dict(arrowstyle="<->", color=INK2, lw=1))
    ax.text(xd + 0.8, cy, "d = 14.8 cm", fontsize=7.4, color=INK2, va="center", rotation=90)
    ax.text(0, 4, "Roles in gyro_single_tof_wall_run: the trailing side sensor holds the wall distance,\n"
                  "the leading one watches for the parking-lot wall; R1/R2 or L1/L2 together give the wall angle.",
            fontsize=7.8, color=INK2, va="bottom")
    ax.text(132, 4, "Cones: 18° FoV (datasheet), length schematic.\nValid range used in code: 2–120 cm.",
            fontsize=7.8, color=INK2, va="bottom", ha="right")
    save(fig, "sensor_layout_fov")


ALL = [system_topology, pico_pinout, software_architecture, control_loop, vehicle_layout]
