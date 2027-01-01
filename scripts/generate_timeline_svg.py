#!/usr/bin/env python3
"""The experience card: three stops, newest first."""
from card import THEMES, enter, save, text, window

W, H = 860, 318
STOPS = [
    ("JUL - SEP 2026", "AI Engineer Intern", "Rtifact, Bengaluru (remote)", "70 ms", "stack trace to file:function:line",
     ["Code search engine over 37 languages,", "11,600+ nodes and 23,700+ edges.", "AWS asset graph in Neo4j, updated", "in under 50 ms per event."]),
    ("MAY 2026", "MESA, research", "Scaler Rethesis, co-authored", "2nd prize", "AI Research Blitz",
     ["Adds learnable higher-order moments", "to a transformer's queries and keys.", "Extra cost grows only linearly with", "sequence length."]),
    ("AUG - SEP 2025", "Project Trainee", "Tata Communications, Pune", "5 to 1", "projected NOC triage engineers",
     ["REST endpoints linking New Relic", "alerts to ServiceNow: ingestion,", "deduplication and status sync."]),
]
CSS = ("@keyframes draw{from{stroke-dasharray:0 1}to{stroke-dasharray:1 0}}.draw{animation:draw 1.2s ease-out both}"
       "@keyframes pulse{50%{stroke-opacity:.35}}circle[stroke]{animation:pulse 2.8s ease-in-out infinite}")

for mode, t in THEMES.items():
    body = [f'<path class="draw" d="M34 64H826" pathLength="1" stroke="{t["border"]}" stroke-width="2"/>']
    for i, (when, role, place, figure, label, lines) in enumerate(STOPS):
        x = 28 + i * 274
        stop = [f'<circle cx="{x + 6}" cy="64" r="6" fill="{t["bg"]}" stroke="{t["gold"]}" stroke-width="2.5"/>',
                 text(x, 96, when, t["muted"], 11), text(x, 119, role, t["text"], 16, 700), text(x, 138, place, t["blue"], 12),
                 text(x, 176, figure, t["gold"], 24, 700), text(x, 195, label, t["muted"], 11.5)]
        stop += [text(x, 226 + n * 18, line, t["text"], 11.5) for n, line in enumerate(lines)]
        body.append(enter("".join(stop), 0.3 + i * 0.35))
    save(f"experience-{mode}.svg", window(W, H, t, "ashmit@portfolio: cat experience.log", "\n".join(body), CSS))
