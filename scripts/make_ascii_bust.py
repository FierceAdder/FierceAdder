#!/usr/bin/env python3
"""
Turn the portfolio's dot head (bust.bin, 9 bytes per dot) into ASCII art in data/bust.json.
Run by hand only when the model changes; the daily workflow just reads the JSON.

  python3 scripts/make_ascii_bust.py ~/Desktop/Portfolio/public/bust.bin
"""
import json, math, os, struct, sys

COLS, ROWS = 80, 54
RAMP = " .:-=+*#%"
TOP, BOTTOM = 1.72, -1.62          # slice of the model that is drawn, in its own units
CELL_H = (TOP - BOTTOM) / ROWS
CELL_W = CELL_H * 0.54             # characters are about twice as tall as wide


def load(path):
    dots = []
    for x, y, z, u, v, shade in struct.iter_unpack("<hhhbbB", open(path, "rb").read()):
        u, v = u / 127, v / 127
        n = 1 - abs(u) - abs(v)
        if n < 0:
            u, v = (1 - abs(v)) * (-1 if u < 0 else 1), (1 - abs(u)) * (-1 if v < 0 else 1)
        l = math.hypot(u, v, n) or 1
        dots.append((x / 8192, y / 8192, z / 8192, u / l, v / l, n / l, shade / 64))
    return dots


def render(dots):
    cell = lambda x, y: (int(x / CELL_W + COLS / 2), int((TOP - y) / CELL_H))
    front, hits = {}, []
    for x, y, z, nx, ny, nz, shade in dots:
        at = cell(x, y)
        if nz <= 0 or not (0 <= at[0] < COLS and 0 <= at[1] < ROWS):
            continue
        front[at] = max(front.get(at, -9), z)
        hits.append((at, z, nx, ny, nz, shade))
    light = {}
    for at, z, nx, ny, nz, shade in hits:
        if z > front[at] - 0.18:       # dots behind the surface are hidden by it
            key = max(0, -0.50 * nx + 0.60 * ny + 0.62 * nz)
            light.setdefault(at, []).append((0.08 + 0.72 * key ** 1.5 + 0.3 * (1 - nz) ** 2.5, shade))
    grid = [[" "] * COLS for _ in range(ROWS)]
    for (col, row), seen in light.items():
        v = sum(b for b, _ in seen) / len(seen)
        v *= 0.8 + 0.25 * max(0, sum(s for _, s in seen) / len(seen) - 1.7)
        v *= min(1, (ROWS - row) / 9)  # the chest fades out
        grid[row][col] = RAMP[max(1, min(8, round(v * 9)))]
    return ["".join(r).rstrip() for r in grid]


if __name__ == "__main__":
    dots = load(sys.argv[1])
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "bust.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"cols": COLS, "rows": ROWS, "art": render(dots)}, f, indent=0)
