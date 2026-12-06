"""Put the third-party component pictures on the dark GitHub surface.

Product photos and logos come with a white background, which glows next to GitHub's dark page.
Only white that is CONNECTED TO THE IMAGE BORDER is treated as background, so white parts
inside the object (labels, connectors) stay. The background gets an alpha ramp from its
whiteness (soft edges, no white halo) and is composited onto #0d1117. Logos whose ink is black
get that ink lightened, otherwise it would vanish on the dark surface.

Idempotent: an image whose corners are already dark is skipped.
    python3 tools/figures/dark_components.py
"""
import cv2
import numpy as np
from PIL import Image

from style import REPO, SURFACE

DIR = REPO / "docs" / "assets" / "components"
FILES = {  # file -> lighten near-black ink? (or (lighten, white threshold))
    "dynamixel_xl330.jpg": False,
    "raspberry_pi_5.jpg": False,
    "sense_hat.jpg": False,
    "raspberry_pi_pico.jpg": (False, 214, (515, 110, 645, 230)),   # box protects the silver USB socket
    "u2d2.jpg": (False, 240),           # clear case: only near-white counts as background
    "donkeycar_logo.png": True,
    "tensorflow_logo.png": False,
}
WHITE_MIN = 222        # min(R, G, B) above this counts as "background-white"
INK = np.array([230, 237, 243], float)   # #e6edf3


def darken(path, lighten_ink, white_min=WHITE_MIN, keep=None):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(float)
    rgb, alpha_in = a[..., :3], a[..., 3] / 255.0
    rgb = rgb * alpha_in[..., None] + 255 * (1 - alpha_in[..., None])   # flatten onto white first
    corners = rgb[[0, 0, -1, -1], [0, -1, 0, -1]].min(axis=1)
    if corners.max() < 100:
        print("  already dark:", path.name)
        return
    lo = rgb.min(axis=2)
    mask = (lo >= white_min).astype(np.uint8)
    if keep:                       # x0, y0, x1, y1: bright object part that touches the background
        x0, y0, x1, y1 = keep
        mask[y0:y1, x0:x1] = lo[y0:y1, x0:x1] >= 250   # only near-pure white counts there
    n, lab = cv2.connectedComponents(mask, connectivity=8)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    # grow the background by 2 px so the anti-aliased rim also gets the ramp
    grown = cv2.dilate(bg.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    ramp = np.clip((255 - lo) / (255 - white_min + 8), 0, 1)       # 0 = pure white -> transparent
    obj_alpha = np.where(grown, ramp, 1.0)
    obj_alpha[bg] = 0.0
    if lighten_ink:
        dark = rgb.max(axis=2) < 90      # near-black ink only, keep the orange
        rgb[dark] = INK
    surf = np.array([int(SURFACE[i:i + 2], 16) for i in (1, 3, 5)], float)
    out = rgb * obj_alpha[..., None] + surf * (1 - obj_alpha[..., None])
    img = Image.fromarray(out.round().astype(np.uint8))
    if path.suffix == ".jpg":
        img.save(path, quality=90, optimize=True)
    else:
        img.save(path, optimize=True)
    print("  darkened", path.relative_to(REPO))


def main():
    for name, opt in FILES.items():
        darken(DIR / name, *(opt if isinstance(opt, tuple) else (opt,)))


if __name__ == "__main__":
    main()
