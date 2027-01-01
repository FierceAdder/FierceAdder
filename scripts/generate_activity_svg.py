#!/usr/bin/env python3
"""The year as a skyline of dots: one stack per day, taller and hotter the more contributions it had."""
from datetime import date
from math import log

from card import THEMES, github, save, text, window

W, H, TALLEST = 860, 392, 17


def longest_streak(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    return best


def skyline(weeks, peak, t):
    """Dots are zero-length strokes with round caps, so a whole week fits in a few paths."""
    out, month = [], None
    for w, week in enumerate(weeks):
        paths = {}
        for d in week["contributionDays"]:
            day = date.fromisoformat(d["date"])
            row = (day.weekday() + 1) % 7      # Sunday first, as on GitHub
            x, y, n = 80 - row * 8 + w * 14, 176 + row * 10, d["contributionCount"]
            if not n:
                paths.setdefault(t["dot"], []).append(f"M{x} {y}h0")
            tall = 1 + round((TALLEST - 1) * log(1 + n) / log(1 + peak)) if n else 0
            for k in range(tall):
                color = t["heat"][min(4, k * 5 // TALLEST)]
                paths.setdefault(color, []).append(f"M{x} {y - k * 6}h0")
        out.append(f'<g style="animation-delay:{w * 0.018:.2f}s">' + "".join(f'<path d="{"".join(p)}" stroke="{c}"/>' for c, p in paths.items()) + "</g>")
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != month and w < len(weeks) - 2 and first.day <= 7:
            month = first.month
            out.append(text(28 + w * 14, 262, f"{first:%b}", t["muted"], 11, extra='stroke="none"'))
    return f'<g class="sky" stroke-width="4.6" stroke-linecap="round">{"".join(out)}</g>'


def main():
    user = github("""query($login: String!) { user(login: $login) {
        contributionsCollection { contributionCalendar { totalContributions
          weeks { contributionDays { date contributionCount } } } }
        repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) { nodes { primaryLanguage { name } } } } }""")
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    best = max(days, key=lambda d: d["contributionCount"])
    peak = max(1, best["contributionCount"])

    langs = {}
    for r in user["repositories"]["nodes"]:
        if r["primaryLanguage"]:
            langs[r["primaryLanguage"]["name"]] = langs.get(r["primaryLanguage"]["name"], 0) + 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:4]
    rest = sum(langs.values()) - sum(n for _, n in top)
    if rest:
        top.append(("Other", rest))

    figures = [(f"{cal['totalContributions']:,}", "contributions in the last year"),
               (str(longest_streak([d["contributionCount"] for d in days])), "days, longest streak"),
               (str(best["contributionCount"]), f"on the best day, {date.fromisoformat(best['date']):%d %b}")]
    css = "@keyframes rise{from{opacity:0;transform:translateY(8px)}}.sky g{animation:rise .5s ease-out both}"
    for mode, t in THEMES.items():
        body = [skyline(cal["weeks"], peak, t), f'<path d="M28 280H832" stroke="{t["line"]}"/>']
        for i, (n, label) in enumerate(figures):
            body += [text(28 + [0, 330, 570][i], 316, n, t["gold"], 24, 700), text(28 + [0, 330, 570][i] + len(n) * 14.6 + 9, 316, label, t["muted"], 12)]
        x, total, label_x = 28, sum(n for _, n in top), 28
        for i, (name, n) in enumerate(top):
            color, width = t["muted"] if name == "Other" else t["heat"][i], 804 * n / total
            body.append(f'<rect x="{x:.1f}" y="338" width="{max(1, width - 2):.1f}" height="7" rx="2" fill="{color}"/>')
            label = f"{name} {n}"
            body += [f'<circle cx="{label_x + 4}" cy="364" r="4" fill="{color}"/>', text(label_x + 14, 368, label, t["text"], 11.5)]
            x, label_x = x + width, label_x + len(label) * 7 + 34
        body.append(text(832, 368, "repos by main language", t["muted"], 11, extra='text-anchor="end"'))
        save(f"activity-{mode}.svg", window(W, H, t, "ashmit@portfolio: ./contributions.sh", "\n".join(body), css))


if __name__ == "__main__":
    main()
