"""The prototype fonts in tests/visual/light-hinting-switch switch the hinting off near wght 300."""

from pathlib import Path

import pytest
from fontTools.ttLib import TTFont
from fontTools.varLib.models import normalizeValue, piecewiseLinearMap, supportScalar

FOLDER = Path(__file__).parent / "visual" / "light-hinting-switch"
PATHS = sorted(FOLDER.glob("*.ttf"))


def hinting_is_off(font: TTFont, weight: int) -> bool:
    """Apply 'cvar' to the last two cvt values, and compare them as 'prep' does."""
    axis = font["fvar"].axes[0]
    place = normalizeValue(weight, (axis.minValue, axis.defaultValue, axis.maxValue))
    place = piecewiseLinearMap(place, font["avar"].segments["wght"])
    low, high = font["cvt "].values[-2:]
    for variation in font["cvar"].variations:
        scalar = supportScalar({"wght": place}, variation.axes)
        low += scalar * variation.coordinates[-2]
        high += scalar * variation.coordinates[-1]
    return high < 0 <= low


def test_all_prototypes_are_present():
    assert len(PATHS) == 4


@pytest.mark.parametrize("path", PATHS, ids=lambda path: path.stem)
@pytest.mark.parametrize(
    ("weight", "off"),
    [(100, False), (200, False), (240, False), (260, True), (300, True), (340, True)]
    + [(360, False), (400, False), (700, False), (900, False)],
)
def test_hinting_is_off_only_near_300(path, weight, off):
    assert hinting_is_off(TTFont(path), weight) is off
