"""Make the prototype fonts: a minimum stroke thickness that changes with wght.

Usage (from the repository root):
    uv run tests/visual/variable-strokes/make.py OUTPUT_FOLDER
"""

import sys
from pathlib import Path

from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.models import normalizeValue, piecewiseLinearMap

FONTS = Path("build/LatoVar/fonts")
LIMIT = 299  # the strokes are thinner below this weight
LOSS = 16  # at wght 100, the minimum is 64 - LOSS, in 1/64 pixel
SIZE = 2000  # the size of the cvt value at the default instance
ROUND_UP = ["ROUND[01]", "DUP[ ]", "PUSHB[ ]", "0", "EQ[ ]", "IF[ ]", "POP[ ]", "PUSHB[ ]", "64"]
LINKS = ("MDRP[01100]", "MDRP[11100]")  # minimum distance and rounding


def add_marker(font: TTFont) -> tuple[list[str], list[str]]:
    """Add a cvt value that is negative below LIMIT, and a constant to scale it.

    Return the instructions that test it and those that push the minimum.
    """
    axis = font["fvar"].axes[0]
    peak = normalizeValue(LIMIT, (axis.minValue, axis.defaultValue, axis.maxValue))
    peak = piecewiseLinearMap(peak, font["avar"].segments["wght"])
    light = axis.defaultValue < LIMIT
    value = -SIZE if light else SIZE
    values = font["cvt "].values
    index = len(values)
    delta = round(-value / abs(peak))
    lightest = value if light else value + delta
    values.extend((value, -lightest * 64 // LOSS))
    region = (0, 1.0, 1.0) if light else (-1.0, -1.0, 0)
    cvar = font["cvar"] = newTable("cvar")
    cvar.majorVersion, cvar.minorVersion = 1, 0
    deltas = [None] * index + [delta, None]
    cvar.variations = [TupleVariation({"wght": region}, deltas)]
    marker = ["PUSHB[ ]", str(index), "RCVT[ ]"]
    scale = ["PUSHB[ ]", str(index + 1), "RCVT[ ]", "DIV[ ]", "PUSHB[ ]", "64", "ADD[ ]"]
    return [*marker, "PUSHB[ ]", "0", "LT[ ]"], marker + scale


def replace_once(asm: list[str], old: list[str], new: list[str]) -> list[str]:
    found = [i for i in range(len(asm)) if asm[i : i + len(old)] == old]
    if len(found) != 1:
        raise ValueError(f"expected one match, found {len(found)}")
    return asm[: found[0]] + new + asm[found[0] + len(old) :]


def choose(test: list[str], light: list[str], other: list[str]) -> list[str]:
    return [*test, "IF[ ]", *light, "ELSE[ ]", *other, "EIF[ ]"]


def change_function(font: TTFont, test: list[str], push: list[str]) -> None:
    """FontLab function 3 rounds the stroke thickness to a minimum of one pixel."""
    program = font["fpgm"].program
    asm = [line.split("\t")[0].strip() for line in program.getAssembly()]
    # Round the strokes of one pixel or more as FontLab does.
    thin = ["DUP[ ]", "ABS[ ]", "PUSHB[ ]", "64", "LT[ ]", *test, "AND[ ]"]
    down = [*ROUND_UP, "NEG[ ]", "EIF[ ]"]
    up = [*ROUND_UP, "EIF[ ]"]
    asm = replace_once(asm, down, choose(thin, [*push, "NEG[ ]", "MIN[ ]"], down))
    asm = replace_once(asm, up, choose(thin, [*push, "MAX[ ]"], up))
    program.fromAssembly(asm)


def change_links(font: TTFont, test: list[str], push: list[str]) -> None:
    prep = font["prep"].program
    smd = [*test, "IF[ ]", *push, "SMD[ ]", "EIF[ ]"]
    prep.fromAssembly(prep.getAssembly() + smd)
    longest = font["maxp"].maxSizeOfInstructions
    for name in font.getGlyphOrder():
        program = getattr(font["glyf"][name], "program", None)
        if program is None or not program.getBytecode():
            continue
        asm = []
        for line in program.getAssembly():
            link = line[:11]
            soft = [link.replace("100]", "000]")]
            asm += choose(test, soft, [link]) if link in LINKS else [line]
        program.fromAssembly(asm)
        longest = max(longest, len(program.getBytecode()))
    font["maxp"].maxSizeOfInstructions = longest


if __name__ == "__main__":
    for path in sorted(FONTS.glob("*.ttf")):
        font = TTFont(path)
        below, minimum = add_marker(font)
        change_function(font, below, minimum)
        change_links(font, below, minimum)
        font.save(Path(sys.argv[1]) / path.name)
