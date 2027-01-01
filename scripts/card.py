"""What every card shares: colours, the terminal window, text, and the GitHub API."""
import json
import os
import urllib.request

USER = os.environ.get("GH_USERNAME", "FierceAdder")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "ui-monospace, 'JetBrains Mono', SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "bg": "#0D1117", "border": "#30363D", "line": "#21262D", "text": "#E6EDF3", "muted": "#8B949E",
        "blue": "#79B8E0", "gold": "#F2C26E", "green": "#3FB950", "dot": "#30363D",
        "heat": ["#4F8DBB", "#79B8E0", "#C78050", "#F2C26E", "#FFF2D6"],
    },
    "light": {
        "bg": "#FFFFFF", "border": "#D0D7DE", "line": "#EAEEF2", "text": "#1F2328", "muted": "#59636E",
        "blue": "#0A5C94", "gold": "#8F5A00", "green": "#1A7F37", "dot": "#D0D7DE",
        "heat": ["#8DB9D8", "#3E83B5", "#C0703A", "#A85A24", "#6B3410"],
    },
}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, fill, size=13, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{esc(s)}</text>'


# Cards far down the page load long before they are seen, so those also get a slow "wave" that keeps passing.
MOTION = ("@keyframes enter{from{opacity:0;transform:translateY(8px)}}.enter{animation:enter .5s ease-out both}"
          "@keyframes wave{0%,16%,to{opacity:1}8%{opacity:.35}}.wave{animation:enter .5s ease-out both,wave 9s ease-in-out infinite}")


def enter(body, delay):
    return f'<g class="enter" style="animation-delay:{delay:.2f}s">{body}</g>'


def wave(body, delay):
    return f'<g class="wave" style="animation-delay:{delay:.2f}s,{2 + delay * 3:.2f}s">{body}</g>'


def window(w, h, t, title, body, css=""):
    """A terminal window with body inside."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<style>{MOTION}{css}@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}</style>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>
<circle cx="22" cy="19" r="5.5" fill="#FF5F56"/><circle cx="39" cy="19" r="5.5" fill="#FEBC2E"/><circle cx="56" cy="19" r="5.5" fill="#28C840"/>
{text(w / 2, 23, title, t['muted'], 12, extra='text-anchor="middle"')}
<path d="M1 36H{w - 1}" stroke="{t['line']}"/>
{body}
</svg>
"""


def save(name, svg):
    with open(os.path.join(ROOT, "assets", name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote assets/" + name)


def data(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def github(query):
    """Raises on any failure, so the last good card stays instead of made-up numbers."""
    token = os.environ.get("GH_TOKEN") or os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        res = json.load(r)
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    return res["data"]["user"]
