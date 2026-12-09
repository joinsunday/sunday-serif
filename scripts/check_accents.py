"""Check that accented letters are built from their base letter, in every master.

usage: python scripts/check_accents.py

A precomposed letter (e.g. U+00E0 a with grave) drawn as its own outline drifts from its
base letter as soon as the base is redrawn: the accented letter keeps the old shape. So every
glyph whose Unicode character has a canonical decomposition, and whose base letter is in the
font, must be a composite whose first component is that base letter (or its dotless form for
i and j). Exits with status 1 and lists the offending glyphs otherwise.
"""
import sys
import unicodedata
from pathlib import Path

import ufoLib2

ROOT = Path(__file__).resolve().parent.parent
DOTLESS = {"i": "dotlessi", "j": "dotlessj"}


def problems(path):
    font = ufoLib2.Font.open(path)
    cmap = {u: g.name for g in font for u in g.unicodes}
    for glyph in font:
        for u in glyph.unicodes:
            decomposition = unicodedata.decomposition(chr(u))
            if not decomposition or decomposition.startswith("<"):
                continue
            base = cmap.get(int(decomposition.split()[0], 16))
            if base is None:
                continue
            allowed = {base, DOTLESS.get(base)}
            drawn = [c for c in glyph.contours if len({(p.x, p.y) for p in c.points}) > 1]
            first = glyph.components[0].baseGlyph if glyph.components else None
            if drawn or first not in allowed:
                yield f"{glyph.name}: expected a composite of '{base}', found " + (
                    f"{len(drawn)} drawn contours" if drawn else f"first component {first!r}")


def main():
    failed = 0
    for path in sorted((ROOT / "sources").glob("*/*.ufo")):
        for message in problems(path):
            print(f"{path.relative_to(ROOT)}: {message}")
            failed += 1
    if failed:
        sys.exit(f"{failed} accented glyphs are not built from their base letter")
    print("accented letters: all built from their base letter")


if __name__ == "__main__":
    main()
