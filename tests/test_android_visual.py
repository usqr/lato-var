"""Visual tests in the Android text stack. They need the local Android SDK and a JDK.

A missing baseline skips the test: a person must examine the images in
build/LatoVar/proof/android, and then approve them:
    LATOVAR_UPDATE_BASELINE=1 uv run pytest tests/test_android_visual.py
"""

import os
from functools import cache

import numpy as np
import pytest
from PIL import Image, ImageChops

import android
from config import ITALIC, PROOF, UPRIGHT
from test_font_visual import BASELINE, DIFF_DIR, SNAPSHOT_TOLERANCE, pixel_change

MISSING = android.find_sdk().missing()
pytestmark = [
    pytest.mark.font,
    pytest.mark.visual,
    pytest.mark.android,
    pytest.mark.skipif(bool(MISSING), reason=f"Android SDK parts missing: {MISSING}"),
]

SIZES = (12, 16, 28)


@pytest.fixture(scope="module")
def waterfall():
    """Cached waterfall renders. One emulator starts for all the tests."""
    with android.emulator(android.find_sdk()) as device:
        # "attempt" is a part of the cache key. A second attempt renders again.
        yield cache(lambda ttf, px, hinted, attempt=1: device.waterfall(ttf, px, hinted))


@pytest.mark.parametrize("hinted", (True, False), ids=("hinted", "unhinted"))
@pytest.mark.parametrize("px", SIZES)
def test_android_matches_baseline(style, waterfall, px, hinted):
    image = waterfall(style.ttf, px, hinted)
    name = f"{style.id}-waterfall-{'hinted' if hinted else 'unhinted'}-{px}px.png"
    proof = PROOF / "android" / name
    proof.parent.mkdir(parents=True, exist_ok=True)
    image.save(proof, optimize=True)
    target = BASELINE / "android" / name
    if os.environ.get("LATOVAR_UPDATE_BASELINE"):
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target, optimize=True)
        pytest.skip(f"baseline written: {name} (review it, then commit it)")
    if not target.exists():
        pytest.skip(f"no approved baseline, see {proof}")
    approved = Image.open(target).convert("L")
    change = pixel_change(image, approved)
    if change > SNAPSHOT_TOLERANCE:
        (DIFF_DIR / "android").mkdir(parents=True, exist_ok=True)
        ImageChops.difference(image, approved).save(DIFF_DIR / "android" / name)
    assert change <= SNAPSHOT_TOLERANCE, f"{change:.4%} of pixels changed, see {DIFF_DIR}"


def test_android_render_is_repeatable(style, waterfall):
    first, second = (waterfall(style.ttf, 12, True, attempt=n) for n in (1, 2))
    assert first.tobytes() == second.tobytes()


def test_android_applies_the_weight_axis(style, waterfall):
    """Each weight must have more ink than the lighter weight (unhinted)."""
    pixels = 255 - np.asarray(waterfall(style.ttf, 28, False), dtype=int)
    ink = [int(row.sum()) for row in np.split(pixels, len(android.WEIGHTS))]
    assert ink == sorted(set(ink)), ink


def test_android_hinting_is_active(style, waterfall):
    hinted, plain = (waterfall(style.ttf, 12, h) for h in (True, False))
    assert pixel_change(hinted, plain) > 0.01


@pytest.mark.skipif(not (UPRIGHT.ttf.exists() and ITALIC.ttf.exists()), reason="not built")
def test_android_check_finds_a_wrong_font(waterfall):
    """Negative control: the italic font must not pass as the upright font."""
    upright, italic = (waterfall(s.ttf, 28, True) for s in (UPRIGHT, ITALIC))
    assert pixel_change(upright, italic) > SNAPSHOT_TOLERANCE * 10
