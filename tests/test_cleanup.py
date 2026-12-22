"""Run with:  python -m pytest"""
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

ROOT = Path(__file__).parent.parent
sys.path += [str(ROOT / "backend"), str(ROOT / "samples")]

from cleanup import clean_image, find_tilt, remove_noise, to_grayscale
from make_messy import shadow, tilt

CLEAN = cv2.imread(str(ROOT / "samples" / "clean" / "21MU1A0512.png"))


@pytest.mark.parametrize("degrees", [-8, -2.5, 0, 1, 5, 9])
def test_finds_the_tilt_we_added(degrees):
    gray = to_grayscale(tilt(CLEAN, degrees))
    assert find_tilt(gray) == pytest.approx(-degrees, abs=0.2)


def test_single_dots_are_removed():
    page = np.full((50, 50), 255, np.uint8)
    page[25, 25] = 0
    assert remove_noise(page).min() == 255


def test_shadow_does_not_turn_paper_black():
    steps, _ = clean_image(shadow(CLEAN, 0.75))
    final = steps["5 Threshold"]
    assert set(np.unique(final)) == {0, 255}
    empty_dark_area = final[1330:1390, 1700:2000]     # blank paper on the shadowed side
    assert empty_dark_area.min() == 255
