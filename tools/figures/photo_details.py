"""Photo-based figures, all on the dark GitHub surface (no white frames).

1. detail_crops()  - engineering detail views cut from the six real vehicle photos in
                     v-photos/ (taken 2026-12-06). Each crop gets a dark caption bar
                     and labels that point at the real parts.
2. camera_views()  - real 160 x 120 frames that the CNN was trained on.        (*)
3. swap_examples() - original vs. colour-processed pillar frames (Surprise Rule). (*)

(*) need the development repository (raw tubs and experiment folders are not
    committed here). Pass its path:  python3 tools/figures/photo_details.py ../wro-fe-2026
    Without it, the committed JPEGs in docs/assets/figures/ are kept.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from placeholders import _font
from style import FIG_DIR, REPO

BG, PANEL, INK, INK2, BLUE, ORANGE, AQUA = "#0d1117", "#161b22", "#e6edf3", "#9da7b3", "#4c9bff", "#ff8a4c", "#2fd39a"
PHOTO_DIR = REPO / "docs" / "assets" / "photos"


def _caption(img, title, note=""):
    """Add a dark caption bar under an image."""
    w, h = img.size
    bar = 92 if note else 60
    out = Image.new("RGB", (w, h + bar), BG)
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    d.text((22, h + 14), title, font=_font(30, True), fill=INK)
    if note:
        d.text((22, h + 54), note, font=_font(22), fill=INK2)
    return out


def _label(d, xy, text, colour=BLUE, size=26, left=False):
    """Rounded label with a dot marker at xy (label above-right, or above-left)."""
    x, y = xy
    f = _font(size, True)
    tw = d.textlength(text, font=f)
    d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=colour, width=4)
    bx, by = (x - 16 - tw - 24 if left else x + 16), y - 52
    d.rounded_rectangle([bx, by, bx + tw + 24, by + size + 16], radius=8, fill=BG, outline=colour, width=3)
    d.text((bx + 12, by + 7), text, font=f, fill=INK)


def _crop(src, box, scale_to=1200):
    im = Image.open(REPO / src).convert("RGB").crop(box)
    k = scale_to / im.width
    return im.resize((scale_to, round(im.height * k)), Image.LANCZOS), k


def _save(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, quality=88, optimize=True)
    print("  wrote", path.relative_to(REPO))


def detail_crops():
    """Detail views cut from the 2026-12-06 vehicle photos in v-photos/ (front of the car:
    left in left.jpg, right in top.jpg, top of the image in bottom.jpg)."""
    # side ToF pair (left side; the car's front is on the left of this photo)
    box = (300, 690, 1370, 900)
    im, k = _crop("v-photos/left.jpg", box)
    d = ImageDraw.Draw(im)
    for name, (x, y), left in (("L1  left-front", (418, 805), False), ("L2  left-rear", (1240, 800), True)):
        _label(d, ((x - box[0]) * k, (y - box[1]) * k), name, left=left)
    _save(_caption(im, "Side ToF pair L1 / L2 (VL53L4CD), left side",
                   "front of the car is on the left · spacing in code: d = 14.8 cm · from v-photos/left.jpg"),
          PHOTO_DIR / "tof_side_pair.jpg")

    # front + rear ToF side by side
    f, _ = _crop("v-photos/front.jpg", (300, 820, 660, 1060), 600)
    b, _ = _crop("v-photos/back.jpg", (370, 760, 730, 1000), 600)
    h = max(f.height, b.height)
    pair = Image.new("RGB", (1220, h), BG)
    pair.paste(f, (0, 0))
    pair.paste(b, (620, 0))
    d = ImageDraw.Draw(pair)
    for x, t in ((14, "F · VL53L4CX · 0x2A"), (634, "B · VL53L4CD · 0x2D")):
        d.rounded_rectangle([x, 14, x + 300, 56], radius=8, fill=BG, outline=BLUE, width=3)
        d.text((x + 12, 22), t, font=_font(22, True), fill=INK)
    _save(_caption(pair, "Front and rear ToF sensors", "centred on the vehicle axis · from v-photos/front.jpg and back.jpg"),
          PHOTO_DIR / "tof_front_back.jpg")

    # steering: car standing on its rear bumper, front wheels at the top of bottom.jpg
    box = (60, 200, 920, 640)
    im, k = _crop("v-photos/bottom.jpg", box)
    d = ImageDraw.Draw(im)
    for name, (x, y), left, c in (("XL330 ID 2 (steering)", (470, 500), False, ORANGE),
                                  ("servo horn + drop link", (430, 345), True, BLUE),
                                  ("tie rod", (300, 385), True, BLUE)):
        _label(d, ((x - box[0]) * k, (y - box[1]) * k), name, colour=c, left=left)
    _save(_caption(im, "Steering (underside, front axle at the top)",
                   "XL330 ID 2 turns a horn; one transverse tie rod moves both wheel hubs · from v-photos/bottom.jpg"),
          PHOTO_DIR / "steering.jpg")

    # drive: rear axle with the LEGO differential
    box = (40, 780, 860, 1340)
    im, k = _crop("v-photos/bottom.jpg", box)
    d = ImageDraw.Draw(im)
    for name, (x, y), left, c in (("differential", (420, 1030), False, AQUA),
                                  ("drive shaft from ID 1", (420, 860), False, ORANGE),
                                  ("LEGO tyre 62.4 × 20", (160, 900), False, BLUE)):
        _label(d, ((x - box[0]) * k, (y - box[1]) * k), name, colour=c, left=left)
    _save(_caption(im, "Rear drive axle (underside)",
                   "DYNAMIXEL ID 1 → 1 : 3 gear-up → open differential → both rear wheels · from v-photos/bottom.jpg"),
          PHOTO_DIR / "drivetrain.jpg")

    im, _ = _crop("v-photos/top.jpg", (40, 130, 470, 600), 800)
    _save(_caption(im, "Power stage: 2 × adjustable buck converter", "CC/CV, set-voltage and current display · top deck · from v-photos/top.jpg"),
          PHOTO_DIR / "power.jpg")

    im, _ = _crop("v-photos/top.jpg", (690, 370, 960, 625), 600)
    _save(_caption(im, "TCS34725 colour sensor", "module seen from above · from v-photos/top.jpg"),
          PHOTO_DIR / "color_sensor.jpg")


# --------------------------------------------------------------------------
CAMERA_PICKS = [  # (tub, frame index, caption)
    ("data_TSP_Fcw01", 100, "Open · CW"),
    ("data_TSP_Ocw05", 1800, "Obstacle · lines at a corner"),
    ("ocwcolordata02", 700, "Obstacle · red pillar, close"),
    ("occwcolordata01", 100, "Obstacle · pillars + parking lot"),
    ("ocwcolordata02", 400, "Obstacle · green pillar, far"),
    ("occwcolordata01", 400, "Obstacle · red pillar, far"),
    ("occwcolordata01", 1000, "Obstacle · red pillar, near"),
    ("occwcolordata01", 1300, "Obstacle · green pillar, near"),
]


def camera_views(dev):
    tw, th, pad, cap = 400, 300, 16, 40
    cols, rows = 4, 2
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + cap + pad) + pad + 70), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 18), "What the CNN sees: real 160 × 120 training frames (upscaled)", font=_font(30, True), fill=INK)
    for i, (tub, idx, text) in enumerate(CAMERA_PICKS):
        im = Image.open(dev / tub / "images" / f"{idx}_cam_image_array_.jpg").convert("RGB").resize((tw, th), Image.NEAREST)
        x, y = pad + (i % cols) * (tw + pad), 70 + pad + (i // cols) * (th + cap + pad)
        sheet.paste(im, (x, y))
        d.text((x, y + th + 8), f"{text}", font=_font(21, True), fill=INK)
        d.text((x + tw, y + th + 10), f"{tub} #{idx}", font=_font(17), fill=INK2, anchor="ra")
    _save(sheet, FIG_DIR / "camera_views.jpg")


def swap_examples(dev):
    """Rows of comparison_six_cases.png: 6 x (24 px label + 240 px image), two 320 px columns."""
    src = Image.open(dev / "Temp_test_01" / "bidirectional_area_model" / "comparison_six_cases.png").convert("RGB")
    cases = ["red · tall", "red · standard", "red · low", "green · tall", "green · standard", "green · low"]
    action = ["→ painted green", "kept red", "→ painted green", "→ painted red", "kept green", "→ painted red"]
    tw, th, pad = 320, 240, 14
    sheet = Image.new("RGB", (6 * (tw + pad) + pad, 2 * (th + pad) + 150), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 14), "Surprise Rule colour processing on real 320 × 240 frames", font=_font(28, True), fill=INK)
    d.text((pad, 52), "top: camera image · bottom: image passed to the CNN (only non-standard heights are re-coloured)",
           font=_font(20), fill=INK2)
    for i in range(6):
        y0 = i * 264 + 24
        orig = src.crop((0, y0, 320, y0 + 240))
        conv = src.crop((320, y0, 640, y0 + 240))
        x = pad + i * (tw + pad)
        sheet.paste(orig, (x, 90))
        sheet.paste(conv, (x, 90 + th + pad))
        colour = ORANGE if "→" in action[i] else AQUA
        d.text((x, 90 + 2 * th + pad + 10), cases[i], font=_font(21, True), fill=INK)
        d.text((x + tw, 90 + 2 * th + pad + 12), action[i], font=_font(19, True), fill=colour, anchor="ra")
    _save(sheet, FIG_DIR / "pillar_swap_examples.jpg")


def main(dev=None):
    detail_crops()
    if dev and Path(dev).exists():
        camera_views(Path(dev))
        swap_examples(Path(dev))
    else:
        print("  (no development repo given: kept committed camera_views / pillar_swap_examples)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
