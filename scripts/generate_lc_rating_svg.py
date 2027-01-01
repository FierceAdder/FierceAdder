#!/usr/bin/env python3
"""Two LeetCode cards in dots: problems solved and contest rating. Also saves the figures the neofetch card shows."""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from math import log

from card import ROOT, THEMES, save, text, window

USERNAME = "Trying_out"
QUERY = """query($username: String!) {
  userContestRanking(username: $username) { rating badge { name } topPercentage }
  matchedUser(username: $username) { profile { ranking } submitStatsGlobal { acSubmissionNum { difficulty count } }
    userCalendar { submissionCalendar } }
  userContestRankingHistory(username: $username) { attended rating contest { startTime } } }"""
W, H = 500, 320
LEFT, RIGHT, TOP, BASE, STEP = 52, 472, 128, 272, 8


def fetch():
    req = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"username": USERNAME}}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0", "Referer": "https://leetcode.com"},
    )
    with urllib.request.urlopen(req, timeout=12) as r:
        return json.load(r)["data"]


def solved_card(user, today):
    solved = {d["difficulty"]: d["count"] for d in user["submitStatsGlobal"]["acSubmissionNum"]}
    sent = {datetime.fromtimestamp(int(k), timezone.utc).date(): n for k, n in json.loads(user["userCalendar"]["submissionCalendar"]).items()}
    first = today - timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)      # 53 weeks, Sunday first
    days = [first + timedelta(days=i) for i in range((today - first).days + 1)]
    per_dot = max(10, -(-max(solved[k] for k in ("Easy", "Medium", "Hard")) // 480) * 10)   # a row holds 48 dots
    css = "@keyframes show{from{opacity:0}}.show{animation:show .6s ease-out both}"
    for mode, t in THEMES.items():
        total = str(solved["All"])
        body = [text(24, 74, total, t["text"], 30, 700), text(24 + len(total) * 18.1 + 10, 74, "problems solved", t["muted"], 12.5),
                text(476, 64, f"rank {user['profile']['ranking']:,}", t["text"], 13, 600, 'text-anchor="end"'),
                text(476, 82, f"{sum(n > 0 for d, n in sent.items() if d >= first)} active days", t["muted"], 12, extra='text-anchor="end"')]
        for i, (name, color) in enumerate((("Easy", t["heat"][0]), ("Medium", t["heat"][2]), ("Hard", t["heat"][3]))):
            y = 114 + i * 24
            dots = "".join(f"M{92 + k * 7.2:.1f} {y - 4}h0" for k in range(max(1, round(solved[name] / per_dot))))
            body += [text(24, y, name, t["text"], 12.5), text(476, y, solved[name], t["text"], 12.5, 600, 'text-anchor="end"'),
                     f'<path class="show" d="{dots}" stroke="{color}" stroke-width="5.4" stroke-linecap="round"/>']
        body += [f'<path d="M24 182H476" stroke="{t["line"]}"/>', text(24, 204, "submissions in the last year", t["muted"], 11)]
        grid, most = {}, max([sent.get(d, 0) for d in days] + [1])
        for i, d in enumerate(days):
            n = sent.get(d, 0)
            color = t["heat"][min(3, int(4 * log(1 + n) / log(1 + most)))] if n else t["dot"]
            grid.setdefault(color, []).append(f"M{27 + i // 7 * 8.58:.1f} {220 + i % 7 * 9}h0")
        body.append('<g class="show" stroke-width="5.4" stroke-linecap="round">' + "".join(f'<path d="{"".join(p)}" stroke="{c}"/>' for c, p in grid.items()) + "</g>")
        body += [text(24, 298, f"{first:%b %Y}", t["muted"], 11), text(476, 298, f"{today:%b %Y}", t["muted"], 11, extra='text-anchor="end"')]
        save(f"lc-solved-{mode}.svg", window(W, H, t, "ashmit@portfolio: leetcode --solved", "\n".join(body), css))


def main():
    data = fetch()
    solved_card(data["matchedUser"], datetime.now(timezone.utc).date())
    info = data["userContestRanking"]
    history = sorted((h for h in data["userContestRankingHistory"] if h["attended"]), key=lambda h: h["contest"]["startTime"])
    ratings = [h["rating"] for h in history]
    now, peak, top = round(info["rating"]), round(max(ratings)), round(info["topPercentage"], 1)
    badge = (info["badge"] or {"name": "Unrated"})["name"]

    low, high = min(ratings) // 100 * 100 - 100, max(ratings)
    gx = lambda i: LEFT + i / max(1, len(ratings) - 1) * (RIGHT - LEFT)
    gy = lambda r: BASE - (r - low) / (high - low) * (BASE - TOP)

    def between(x):
        """The rating at any x, in a straight line from one contest to the next."""
        at = (x - LEFT) / (RIGHT - LEFT) * (len(ratings) - 1)
        i = min(int(at), len(ratings) - 2) if len(ratings) > 1 else 0
        return ratings[i] + (ratings[min(i + 1, len(ratings) - 1)] - ratings[i]) * (at - i)

    best = ratings.index(max(ratings))
    when = lambda h: f"{datetime.fromtimestamp(h['contest']['startTime'], timezone.utc):%b %Y}"
    css = "@keyframes rise{from{opacity:0;transform:translateY(8px)}}.sky g{animation:rise .5s ease-out both}"
    for mode, t in THEMES.items():
        body = [text(24, 74, now, t["text"], 30, 700), text(106, 74, "contest rating", t["muted"], 12.5),
                text(476, 64, f"{badge}, top {top}%", t["text"], 13, 600, 'text-anchor="end"'),
                text(476, 82, f"{len(ratings)} contests", t["muted"], 12, extra='text-anchor="end"')]
        for r in range(int(low // 200 + 1) * 200, int(high) + 1, 200):
            body += [f'<path d="M{LEFT} {gy(r):.1f}H{RIGHT}" stroke="{t["line"]}"/>', text(LEFT - 10, round(gy(r) + 4, 1), r, t["muted"], 11, extra='text-anchor="end"')]
        columns = []
        for c in range((RIGHT - LEFT) // STEP + 1):
            x, dots = LEFT + c * STEP, {}
            for k in range(int((BASE - gy(between(x))) // STEP) + 1):
                color = t["heat"][min(3, k * STEP * 4 // (BASE - TOP))]
                dots.setdefault(color, []).append(f"M{x} {BASE - k * STEP}h0")
            columns.append(f'<g style="animation-delay:{c * 0.015:.2f}s">' + "".join(f'<path d="{"".join(p)}" stroke="{color}"/>' for color, p in dots.items()) + "</g>")
        body.append(f'<g class="sky" stroke-width="4.6" stroke-linecap="round">{"".join(columns)}</g>')
        body += [f'<circle cx="{gx(best):.1f}" cy="{gy(ratings[best]):.1f}" r="5" fill="{t["bg"]}" stroke="{t["text"]}" stroke-width="2"/>',
                 text(round(gx(best), 1), round(gy(ratings[best]) - 12, 1), f"peak {peak}", t["text"], 12, 600, f'text-anchor="{"end" if gx(best) > W * 0.8 else "middle"}"'),
                 text(LEFT, 298, when(history[0]), t["muted"], 11), text(RIGHT, 298, when(history[-1]), t["muted"], 11, extra='text-anchor="end"')]
        save(f"lc-rating-{mode}.svg", window(W, H, t, "ashmit@portfolio: leetcode --rating", "\n".join(body), css))

    with open(os.path.join(ROOT, "data", "leetcode.json"), "w", encoding="utf-8") as f:
        json.dump({"badge": badge, "peak": peak, "top": top}, f)


if __name__ == "__main__":
    main()
