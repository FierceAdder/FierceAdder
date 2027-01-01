#!/usr/bin/env python3
"""The neofetch card: the ASCII head (data/bust.json) beside live facts."""
from datetime import datetime, timezone

from card import THEMES, USER, data, enter, github, save, text, window
from calendar import monthrange

W, H = 860, 452
CHAR_W, CHAR_H, ART_X, ART_Y = 4.15, 7.45, 16, 44


def uptime(now):
    born = datetime(2006, 10, 15, tzinfo=timezone.utc)
    months, days = (now.year - born.year) * 12 + now.month - born.month, now.day - born.day
    if days < 0:
        months -= 1
        last = (now.year, now.month - 1) if now.month > 1 else (now.year - 1, 12)
        days += monthrange(*last)[1]
    return f"{months // 12} years, {months % 12} months, {days} days"


def row(chars, y, fill):
    lead = len(chars) - len(chars.lstrip())
    chars = chars.strip()
    if not chars:
        return ""
    return (f'<text x="{ART_X + lead * CHAR_W:.1f}" y="{y:.1f}" fill="{fill}" '
            f'textLength="{len(chars) * CHAR_W:.1f}" xml:space="preserve">{chars}</text>')


def head(t):
    rows = []
    for n, line in enumerate(data("bust.json")["art"]):
        layers = ((".:-", "blue"), ("=+*#%", "text"))   # shadow, light
        rows.append(enter("".join(row("".join(c if c in chars else " " for c in line), ART_Y + (n + 1) * CHAR_H, t[color]) for chars, color in layers), n * 0.03))
    return f'<g font-size="7" font-weight="600">{"".join(rows)}</g>'


def main():
    user = github("""query($login: String!) { user(login: $login) {
        contributionsCollection { contributionCalendar { totalContributions } }
        repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount } } }""")
    now = datetime.now(timezone.utc)
    lc = data("leetcode.json")
    facts = [
        ("Role", "AI / ML systems engineer", "text"),
        ("Recent", "AI Engineer Intern @ Rtifact", "gold"),
        ("Before", "Project Trainee @ Tata Communications", "text"),
        ("Research", "MESA, 2nd prize at Scaler Rethesis", "gold"),
        ("LeetCode", f"{lc['badge']}, peak {lc['peak']}, top {lc['top']}%", "gold"),
        ("Education", "B.E. CSE (AI/ML), MSRIT Bengaluru", "text"),
        ("Focus", "Agentic AI, knowledge graphs, code intel", "text"),
        ("Stack", "PyTorch, FastAPI, Neo4j, Docker", "text"),
        ("Uptime", uptime(now), "text"),
        ("Repos", f"{user['repositories']['totalCount']} public", "text"),
        ("Activity", f"{user['contributionsCollection']['contributionCalendar']['totalContributions']:,} contributions in a year", "green"),
    ]
    x = 384
    for mode, t in THEMES.items():
        body = [head(t), text(x, 76, "Ashmit Kumar Verma", t["text"], 21, 700),
                text(x, 98, f"{USER}@github", t["blue"], 13), f'<path d="M{x} 112H834" stroke="{t["border"]}"/>']
        for i, (key, value, color) in enumerate(facts):
            y = 138 + i * 24
            body.append(enter(text(x, y, key, t["blue"], 13, 600) + text(x + 92, y, value, t[color], 13, 400 if color == "text" else 600), 0.3 + i * 0.12))
        body += [f'<rect x="{x + i * 20}" y="412" width="14" height="14" rx="3" fill="{c}"/>' for i, c in enumerate(t["heat"])]
        body.append(f'<rect class="blink" x="{x + 104}" y="412" width="8" height="14" fill="{t["blue"]}"/>')
        body.append(text(834, 424, f"updated {now:%Y-%m-%d}", t["muted"], 11, extra='text-anchor="end"'))
        save(f"{mode}_mode.svg", window(W, H, t, "ashmit@portfolio: neofetch", "\n".join(body), "@keyframes blink{50%{opacity:0}}.blink{animation:blink 1.1s step-end infinite}"))


if __name__ == "__main__":
    main()
