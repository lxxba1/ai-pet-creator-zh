#!/usr/bin/env python3
"""Basic compliance checks for a Douyin co-raised sprite texture.

Checks the rules that can be verified from the image alone:
  * exactly 1024 x 1024 pixels
  * PNG format
  * pure-black corners and a mostly black background outside the UV islands
  * no fully transparent pixels (the template expects an opaque black base)
  * prints the dominant non-black colours, handy for expression-colour notes

UV-region placement and front/back seam continuity still need the template
mesh, so this script deliberately does not claim to verify those.

Usage:
    python texture_check.py path/to/texture_1024.png [--json]
Exit code 0 = all checks passed, 1 = at least one check failed.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

EXPECTED_SIZE = (1024, 1024)
BLACK = (0, 0, 0)
CORNER_PATCH = 16  # pixels sampled at each corner


def corner_is_black(img: Image.Image) -> bool:
    w, h = img.size
    boxes = [
        (0, 0),
        (w - CORNER_PATCH, 0),
        (0, h - CORNER_PATCH),
        (w - CORNER_PATCH, h - CORNER_PATCH),
    ]
    for x0, y0 in boxes:
        patch = img.crop((x0, y0, x0 + CORNER_PATCH, y0 + CORNER_PATCH))
        if any(px != BLACK for px in patch.getdata()):
            return False
    return True


def check(path: Path) -> dict:
    with Image.open(path) as im:
        fmt = im.format
        size = im.size
        rgba = im.convert("RGBA")
    rgb = rgba.convert("RGB")

    pixels = list(rgb.getdata())
    total = len(pixels)
    black_count = sum(1 for px in pixels if px == BLACK)
    transparent = sum(1 for px in rgba.getdata() if px[3] == 0)

    # Dominant colours among painted (non-black) pixels, bucketed to 32 steps
    # so near-identical shades group together.
    buckets = Counter(
        (r // 32 * 32, g // 32 * 32, b // 32 * 32)
        for r, g, b in pixels
        if (r, g, b) != BLACK
    )
    palette = [
        {"rgb": list(colour), "share_of_painted": round(n / max(total - black_count, 1), 4)}
        for colour, n in buckets.most_common(5)
    ]

    checks = {
        "is_png": fmt == "PNG",
        "is_1024x1024": size == EXPECTED_SIZE,
        "corners_pure_black": corner_is_black(rgb),
        "no_transparent_pixels": transparent == 0,
        "background_present": black_count / total > 0.05,
    }
    return {
        "file": str(path),
        "format": fmt,
        "size": list(size),
        "black_background_ratio": round(black_count / total, 4),
        "checks": checks,
        "passed": all(checks.values()),
        "dominant_colours": palette,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("texture", type=Path, help="path to the texture PNG")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args()

    if not args.texture.is_file():
        print(f"error: no such file: {args.texture}", file=sys.stderr)
        return 2

    result = check(args.texture)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{result['file']}  {result['format']}  {result['size'][0]}x{result['size'][1]}")
        for name, ok in result["checks"].items():
            print(f"  {'PASS' if ok else 'FAIL'}  {name}")
        print(f"  black background: {result['black_background_ratio']:.1%}")
        print("  dominant colours:", ", ".join(str(c["rgb"]) for c in result["dominant_colours"]))
        print("RESULT:", "PASS" if result["passed"] else "FAIL")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
