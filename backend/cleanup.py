"""
Image cleanup for VeriDoc.

A scanned certificate can be tilted, grainy, faded or have a shadow on it.
We fix that here so the OCR step (coming next) can read the text properly.

Steps:  photo -> grayscale -> denoise -> deskew -> threshold

Run on one image:   python backend/cleanup.py samples/messy/some_file.jpg
Run on all samples: python backend/cleanup.py
"""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).parent.parent
MESSY = ROOT / "samples" / "messy"
RESULTS = ROOT / "samples" / "cleaned"


def to_grayscale(image):
    """Drop the colours. Each pixel becomes one number, 0 (black) to 255 (white)."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def remove_noise(gray):
    """Median blur removes the stray black and white dots: each pixel takes the middle
    value of its 3x3 neighbourhood, and a single dot is almost never the middle value.
    A light Gaussian blur then smooths the fine grain that is left."""
    no_dots = cv2.medianBlur(gray, 3)
    return cv2.GaussianBlur(no_dots, (5, 5), 0)


def rotate(image, degrees):
    """Turn the page. The empty corners are filled with the usual paper shade."""
    h, w = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), degrees, 1.0)
    return cv2.warpAffine(image, matrix, (w, h), flags=cv2.INTER_CUBIC,
                          borderValue=float(np.median(image)))


def find_tilt(gray):
    """Find how many degrees we must rotate the page to make it straight.

    When the page is straight, a row of pixels is either full of text or empty.
    When it is tilted, text spills over many rows and they all look similar.
    So we try many angles and keep the one where rows differ the most.
    """
    small = cv2.resize(gray, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA)
    ink = to_black_and_white(small, block=25)
    ink = 255 - ink                             # text white, paper black

    def score(angle):
        rows = rotate(ink, angle).sum(axis=1, dtype=np.float64)
        return ((rows[1:] - rows[:-1]) ** 2).sum()

    rough = max(np.arange(-10, 10.5, 0.5), key=score)               # quick search
    exact = max(np.arange(rough - 0.5, rough + 0.55, 0.1), key=score)  # finer search
    return round(float(exact), 1) + 0.0          # + 0.0 avoids printing "-0.0"


def to_black_and_white(gray, block=51):
    """Adaptive threshold: compare each pixel with the average of the area around it.
    Clearly darker than its surroundings means ink, otherwise it is paper."""
    return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY, block, 15)


def clean_image(image):
    """Run all four steps. Returns the picture after each step, and the angle used."""
    gray = to_grayscale(image)
    denoised = remove_noise(gray)
    angle = find_tilt(denoised)
    straight = rotate(denoised, angle)
    final = to_black_and_white(straight)
    steps = {"1 Original": image, "2 Grayscale": gray, "3 Denoised": denoised,
             "4 Deskewed": straight, "5 Threshold": final}
    return steps, angle


def side_by_side(pictures, height=700):
    """Join pictures in one row with a title above each, for showing in class."""
    panels = []
    for title, picture in pictures.items():
        if picture.ndim == 2:
            picture = cv2.cvtColor(picture, cv2.COLOR_GRAY2BGR)
        width = int(picture.shape[1] * height / picture.shape[0])
        picture = cv2.resize(picture, (width, height), interpolation=cv2.INTER_AREA)
        panel = cv2.copyMakeBorder(picture, 60, 15, 15, 15, cv2.BORDER_CONSTANT,
                                   value=(255, 255, 255))
        cv2.putText(panel, title, (15, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (40, 40, 40), 2)
        panels.append(panel)
    return cv2.hconcat(panels)


def main():
    files = [Path(p) for p in sys.argv[1:]] or sorted(MESSY.glob("*.jpg"))
    RESULTS.mkdir(exist_ok=True)
    for path in files:
        image = cv2.imread(str(path))
        if image is None:
            print("could not open", path)
            continue
        steps, angle = clean_image(image)
        before_after = {"Before": image, "After": steps["5 Threshold"]}
        cv2.imwrite(str(RESULTS / f"{path.stem}_cleaned.png"), steps["5 Threshold"])
        cv2.imwrite(str(RESULTS / f"{path.stem}_before_after.jpg"), side_by_side(before_after))
        cv2.imwrite(str(RESULTS / f"{path.stem}_steps.jpg"), side_by_side(steps, 500))
        print(f"{path.name}: rotated by {angle} degrees")


if __name__ == "__main__":
    main()
