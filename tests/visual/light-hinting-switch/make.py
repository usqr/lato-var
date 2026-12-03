"""Make the prototype fonts: no TrueType hinting below wght 350.

Usage (from the repository root):
    uv run tests/visual/light-hinting-switch/make.py OUTPUT_FOLDER
"""

import sys
from pathlib import Path

from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.models import normalizeValue, piecewiseLinearMap

FONTS = Path("build/LatoVar/fonts")
LIMIT = 350  # the hinting is off below this weight
SIZE = 2000  # the cvt value of the default instance, without its sign


def add_switch(font: TTFont) -> None:
    """Add a cvt value that is negative below LIMIT. 'prep' disables the glyph programs then."""
    axis = font["fvar"].axes[0]
    limit = normalizeValue(LIMIT, (axis.minValue, axis.defaultValue, axis.maxValue))
    limit = piecewiseLinearMap(limit, font["avar"].segments["wght"])
    light = axis.defaultValue < LIMIT
    values = font["cvt "].values
    index = len(values)
    values.append(-SIZE if light else SIZE)
    delta = round((SIZE if light else -SIZE) / abs(limit))
    region = (0, 1.0, 1.0) if light else (-1.0, -1.0, 0)
    cvar = font["cvar"] = newTable("cvar")
    cvar.majorVersion, cvar.minorVersion = 1, 0
    cvar.variations = [TupleVariation({"wght": region}, [None] * index + [delta])]
    program = font["prep"].program
    test = ["PUSHB[ ]", str(index), "RCVT[ ]", "PUSHB[ ]", "0", "LT[ ]"]
    switch = ["IF[ ]", "PUSHB[ ]", "1", "1", "INSTCTRL[ ]", "EIF[ ]"]
    program.fromAssembly(program.getAssembly() + test + switch)


if __name__ == "__main__":
    for path in sorted(FONTS.glob("*.ttf")):
        font = TTFont(path)
        add_switch(font)
        font.save(Path(sys.argv[1]) / path.name)
