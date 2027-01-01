#!/usr/bin/env python3
"""The tech stack as a small 3D keyboard; the gold keys are what I know best. Run by hand when the stack changes."""
import re
import urllib.request
from math import cos, hypot, pi, radians, sin

from card import THEMES, save, text, window

W, H = 860, 388
# Label, icon name in simple-icons (None: letters instead), width in key units, colour.
ROWS = [
    [("esc", None, 1, "mod"), ("Python", "python", 1, "gold"), ("PyTorch", "pytorch", 1, "gold"), ("sklearn", "scikitlearn", 1, "gold"),
     ("XGBoost", None, 1, "gold"), ("pgvector", None, 1, "gold"), ("Docker", "docker", 1, "key"), ("AWS", "aws", 1, "key"), ("Git", "git", 1, "key"), ("React", "react", 1, "key")],
    [("tab", None, 1.5, "mod"), ("FastAPI", "fastapi", 1, "key"), ("Node.js", "nodedotjs", 1, "key"), ("Express", "express", 1, "key"), ("Postgres", "postgresql", 1, "key"),
     ("MongoDB", "mongodb", 1, "key"), ("Redis", "redis", 1, "key"), ("Neo4j", "neo4j", 1, "key"), ("enter", None, 1.5, "mod")],
    [("ctrl", None, 1.25, "mod"), ("alt", None, 1.25, "mod"), ("", None, 5, "key"), ("fn", None, 1.25, "mod"), ("ctrl", None, 1.25, "mod")],
]
SPACEBAR = ("Java · C · JavaScript · SQL", "Nginx · Postman · Tree-sitter · MCP")
LEGENDS = {"XGBoost": "XGB", "pgvector": "[v]"}
COLORS = {   # cap, legend; then the case, its inside, the shadow under it and how bright unlit sides are
    "dark": {"gold": ((240, 186, 98), "#2A1C05"), "key": ((38, 56, 76), "#A9D3EF"), "mod": ((25, 37, 51), "#6F93AE"),
             "case": (62, 98, 128), "well": "#060B11", "shadow": 0.75, "ambient": 0.55},
    "light": {"gold": ((246, 196, 110), "#2A1C05"), "key": ((246, 250, 253), "#0A5C94"), "mod": ((198, 216, 230), "#3A6685"),
              "case": (141, 182, 211), "well": "#3F5F78", "shadow": 0.3, "ambient": 0.82},
}
# Millimetres, as on a real board: x to the right, y towards the viewer, z up.
UNIT, CAP, TALL = 19.05, 18.2, 7.6
TILT, FAR, ZOOM, CX, CY = radians(31), 680, 3.84, W / 2, 200
LIGHT = (-0.42, -0.38, 0.82)


def icon(slug):
    """Path data and the size of the square it is drawn in."""
    aws = slug == "aws"
    url = ("https://raw.githubusercontent.com/devicons/devicon/master/icons/amazonwebservices/amazonwebservices-original.svg" if aws
           else f"https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{slug}.svg")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "profile-cards"}), timeout=10) as r:
        paths = re.findall(r'\sd="([^"]+)"', r.read().decode())
    if not paths:
        raise RuntimeError(f"no icon in {url}")
    return paths, 128 if aws else 24

CSS = ("@keyframes drop{from{opacity:0;transform:translateY(-16px)}}@keyframes press{0%,3%,to{transform:none}1.3%{transform:translateY(5px)}}"
       ".key{animation:drop .4s cubic-bezier(.3,1.3,.6,1) both,press 12s ease-out infinite}")


def project(x, y, z):
    depth = y * sin(TILT) + z * cos(TILT)
    k = ZOOM * FAR / (FAR - depth)
    return CX + x * k, CY + (y * cos(TILT) - z * sin(TILT)) * k


def ring(cx, cy, w, h, r, z, n=7):
    """A rounded rectangle at height z, clockwise from the right."""
    pts = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n):
            a = (q + i / (n - 1)) * pi / 2
            pts.append((cx + sx * (w / 2 - r) + r * cos(a), cy + sy * (h / 2 - r) + r * sin(a), z))
    return pts


def path(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (project(*p) for p in pts)) + "Z"


def shade(rgb, k):
    return "#" + "".join(f"{max(0, min(255, round(c * k))):02x}" for c in rgb)


def walls(low, high, rgb, floor):
    """The sides between two rings, each strip lit by the way it faces; strips facing away are left out."""
    out = []
    for i in range(len(low)):
        a, b, c, d = low[i], low[(i + 1) % len(low)], high[(i + 1) % len(low)], high[i]
        (ax, ay), (bx, by), (cx, cy) = project(*a), project(*b), project(*c)
        if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) <= 0:
            continue
        u, v = [b[k] - a[k] for k in range(3)], [d[k] - a[k] for k in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        lit = sum(p * q for p, q in zip(n, LIGHT)) / (hypot(*n) or 1)
        color = shade(rgb, floor + 0.42 * max(-0.4, lit))
        out.append(f'<path d="{path([a, b, c, d])}" fill="{color}" stroke="{color}" stroke-width=".5"/>')
    return "".join(out)


def key(x, y, units, label, art, floor, rgb, ink):
    w = CAP + (units - 1) * UNIT
    low, high = ring(x, y, w, CAP, 1.6, 0.8), ring(x, y - 0.9, w - 3.8, CAP - 3.6, 2.8, TALL)
    dish = ring(x, y - 0.9, w - 5.2, CAP - 5, 2.4, TALL)
    out = [walls(low, high, rgb, floor),
           f'<path d="{path(high)}" fill="{shade(rgb, 1.0)}" stroke="{shade(rgb, 1.28)}" stroke-width=".9"/>',
           f'<path d="{path(dish)}" fill="url(#dish)"/>']
    # Legends lie on the cap: one matrix takes millimetres on the key to the picture.
    (ox, oy), (ux, uy), (vx, vy) = project(x, y - 0.9, TALL), project(x + 1, y - 0.9, TALL), project(x, y + 0.1, TALL)
    lie = f'matrix({ux - ox:.3f} {uy - oy:.3f} {vx - ox:.3f} {vy - oy:.3f} {ox:.1f} {oy:.1f})'
    mid = 'text-anchor="middle"'
    if label in ("esc", "tab", "ctrl", "alt", "fn", "enter"):
        legend = text(0, 1, label, ink, 3, 500, mid)
    elif art:
        paths, box = art
        size = 9.2 if box == 128 else 6.8
        legend = f'<g transform="translate({-size / 2} {-2.2 - size / 2}) scale({size / box:.4f})" fill="{ink}">' + "".join(f'<path d="{p}"/>' for p in paths) + "</g>"
        legend += text(0, 5.3, label, ink, 2.7, 600, mid)
    elif not label:
        legend = text(0, -1.2, SPACEBAR[0], ink, 3.3, 600, mid) + text(0, 4, SPACEBAR[1], ink, 3.3, 600, mid)
    else:
        legend = text(0, -0.5, LEGENDS[label], ink, 5.2, 700, mid) + text(0, 5.3, label, ink, 2.7, 600, mid)
    return "".join(out) + f'<g transform="{lie}">{legend}</g>'


def board(colors, art):
    w, h = 10 * UNIT, 3 * UNIT
    foot, rim = ring(0, 0, w + 15, h + 15, 7, -11), ring(0, 0, w + 13, h + 13, 6, 3.5)
    well, floor = ring(0, 0, w + 2, h + 2, 2.5, 3.5), ring(0, 0, w + 2, h + 2, 2.5, 0)
    out = [f'<path d="{path(ring(0, 7, w + 14, h + 12, 9, -13))}" fill="#000" opacity="{colors["shadow"]}" filter="url(#soft)"/>',
           walls(foot, rim, colors["case"], colors["ambient"]),
           f'<path d="{path(rim)}" fill="url(#case)" stroke="{shade(colors["case"], 1.35)}" stroke-width="1"/>',
           f'<path d="{path(well)}" fill="{colors["well"]}"/>']
    typed = 0
    for r, row in enumerate(ROWS):
        x, y, placed = -w / 2, (r - 1) * UNIT, []
        for label, slug, units, kind in row:
            placed.append((x + units * UNIT / 2, units, label, slug, kind))
            x += units * UNIT
        for x, units, label, slug, kind in sorted(placed, key=lambda k: -abs(k[0])):   # nearer the middle covers
            # Keys drop in from the left, then one after another is pressed, in an order that looks like typing.
            drop, press = 0.2 + (x + w / 2) / w * 0.9 + r * 0.12, 2.5 + typed * 11 % 24 * 0.5
            typed += 1
            out.append(f'<g class="key" style="animation-delay:{drop:.2f}s,{press:.2f}s">{key(x, y, units, label, art.get(slug), colors["ambient"], *colors[kind])}</g>')
    return "".join(out)


def main():
    art = {slug: icon(slug) for row in ROWS for _, slug, _, _ in row if slug}
    for mode, t in THEMES.items():
        c = COLORS[mode]
        defs = f"""<defs><filter id="soft" x="-20%" y="-50%" width="140%" height="220%"><feGaussianBlur stdDeviation="13"/></filter>
<linearGradient id="case" x1="0" y1="0" x2=".3" y2="1"><stop stop-color="{shade(c['case'], 1.12)}"/><stop offset="1" stop-color="{shade(c['case'], .82)}"/></linearGradient>
<linearGradient id="dish" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#000" stop-opacity=".16"/><stop offset=".55" stop-color="#000" stop-opacity=".02"/><stop offset="1" stop-color="#fff" stop-opacity=".16"/></linearGradient></defs>"""
        body = [defs, board(c, art)]
        save(f"techstack-3d-{mode}.svg", window(W, H, t, "ashmit@portfolio: cat stack.conf", "\n".join(body), CSS))


if __name__ == "__main__":
    main()
