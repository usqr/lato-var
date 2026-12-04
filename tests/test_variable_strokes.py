"""The prototype fonts in tests/visual/variable-strokes: a minimum stroke thickness below 299."""

from pathlib import Path

import freetype
import numpy as np
import pytest
from fontTools.ttLib import TTFont
from fontTools.varLib.models import normalizeValue, piecewiseLinearMap, supportScalar

FOLDER = Path(__file__).parent / "visual" / "variable-strokes"
PATHS = sorted(FOLDER.glob("*.ttf"))
BUILT = Path(__file__).parents[1] / "build" / "LatoVar" / "fonts"
TEXT = "Hamburgefonstiv AVATAR Zażółć"
FLAGS = freetype.FT_LOAD_DEFAULT | freetype.FT_LOAD_TARGET_NORMAL | freetype.FT_LOAD_RENDER


def minimum(font: TTFont, weight: int) -> float | None:
    """The minimum thickness in pixels, as function 3 calculates it, or None above the limit."""
    axis = font["fvar"].axes[0]
    place = normalizeValue(weight, (axis.minValue, axis.defaultValue, axis.maxValue))
    place = piecewiseLinearMap(place, font["avar"].segments["wght"])
    marker, scale = font["cvt "].values[-2:]
    for variation in font["cvar"].variations:
        marker += supportScalar({"wght": place}, variation.axes) * variation.coordinates[-2]
    if marker >= 0:
        return None
    return 1 + marker / scale  # DIV[ ] multiplies by 64, and ADD[ ] adds 64


def ink(path: Path, ppem: int, weight: int) -> int:
    face = freetype.Face(str(path))
    face.set_char_size(ppem * 64)
    face.set_var_design_coords((weight,))
    total = 0
    for char in TEXT:
        face.load_char(char, FLAGS)
        total += int(np.array(face.glyph.bitmap.buffer, np.uint32).sum())
    return total


def test_all_prototypes_are_present():
    assert len(PATHS) == 4


@pytest.mark.parametrize("path", PATHS, ids=lambda path: path.stem)
def test_minimum_increases_up_to_one_pixel(path):
    font = TTFont(path)
    values = [minimum(font, weight) or 0.0 for weight in range(100, 300)]
    assert values[0] == pytest.approx(0.875, abs=0.002)
    assert values[-1] == pytest.approx(1, abs=0.01)
    assert values == sorted(values)


@pytest.mark.parametrize("path", PATHS, ids=lambda path: path.stem)
@pytest.mark.parametrize("weight", [300, 340, 400, 700, 900])
def test_no_minimum_from_300(path, weight):
    assert minimum(TTFont(path), weight) is None


@pytest.mark.parametrize("path", PATHS, ids=lambda path: path.stem)
@pytest.mark.parametrize("ppem", [9, 12, 16, 20, 28, 40])
def test_ink_increases_with_weight(path, ppem):
    weights = [*range(100, 300, 25), 299, 300, 325, 350, 400]
    inks = [ink(path, ppem, weight) for weight in weights]
    assert inks == sorted(inks)


@pytest.mark.parametrize("path", PATHS, ids=lambda path: path.stem)
@pytest.mark.parametrize("weight", [300, 350, 400, 700])
def test_same_as_built_fonts_from_300(path, weight):
    built = BUILT / path.name
    if not built.exists():
        pytest.skip("built fonts missing")
    for ppem in (9, 12, 20):
        assert ink(path, ppem, weight) == ink(built, ppem, weight)
