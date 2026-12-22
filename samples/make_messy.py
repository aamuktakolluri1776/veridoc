"""
Takes the clean certificates and makes them look like bad scans or phone photos.
This gives the cleanup code something real to fix.

Run:  python samples/make_messy.py      (after generate_certificates.py)
"""
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
CLEAN = HERE / "clean"
MESSY = HERE / "messy"


def tilt(image, degrees):
    """Rotate the page, as if it was placed crooked on the scanner."""
    h, w = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), degrees, 1.0)
    return cv2.warpAffine(image, matrix, (w, h), flags=cv2.INTER_CUBIC,
                          borderValue=(215, 215, 215))


def fade(image, strength):
    """Pull every colour towards light grey, like an old photocopy."""
    return cv2.addWeighted(image, 1 - strength, np.full_like(image, 225), strength, 0)


def shadow(image, darkness):
    """Make the page darker from left to right, like a hand blocking the light."""
    h, w = image.shape[:2]
    light = np.linspace(1.0, 1.0 - darkness, w).reshape(1, w, 1)
    return (image * light).astype(np.uint8)


def noise(image, amount, dots, rng):
    """Add grain all over, plus some pure black and white dots."""
    grainy = image + rng.normal(0, amount, image.shape)
    grainy = np.clip(grainy, 0, 255).astype(np.uint8)
    chance = rng.random(image.shape[:2])
    grainy[chance < dots / 2] = 0
    grainy[chance > 1 - dots / 2] = 255
    return grainy


def main():
    MESSY.mkdir(exist_ok=True)
    rng = np.random.default_rng(42)      # fixed seed, so we get the same images every time

    # which problems each certificate gets
    recipes = {
        "21MU1A0512": ("tilted", lambda im: tilt(im, 4)),
        "21MU1A0447": ("noisy", lambda im: noise(im, 25, 0.03, rng)),
        "20MU1A1236": ("faded", lambda im: fade(im, 0.75)),
        "20MU1A0318": ("shadow", lambda im: shadow(im, 0.75)),
        "22MU2B0109": ("tilted_noisy", lambda im: noise(tilt(im, -6), 25, 0.03, rng)),
        "19MU1A0221": ("tilted_shadow", lambda im: shadow(tilt(im, 3), 0.7)),
        "22MU3C0254": ("faded_noisy", lambda im: noise(fade(im, 0.6), 12, 0.02, rng)),
        "19MU1A0148": ("everything",
                       lambda im: noise(shadow(fade(tilt(im, -3.5), 0.4), 0.6), 12, 0.02, rng)),
    }
    for reg_no, (problem, make) in recipes.items():
        clean = cv2.imread(str(CLEAN / f"{reg_no}.png"))
        path = MESSY / f"{reg_no}_{problem}.jpg"
        cv2.imwrite(str(path), make(clean), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print("made", path.name)


if __name__ == "__main__":
    main()
