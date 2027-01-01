#!/usr/bin/env python3
"""One card per project, so each can link to its own repository from the README."""
from card import THEMES, enter, save, text, window

W, H = 420, 208
PROJECTS = [
    ("finsocial", "FinSocial", "Guess what a real share did next",
     ["See 90 days of a real chart with the name", "hidden, then call the next five. Live chat", "rooms, polls and a forum around it."],
     "React, Node.js, FastAPI, Redis"),
    ("sentinel", "SENTINEL", "Sorts WhatsApp messages, privately",
     ["Media stays on the device and PII is masked", "before any LLM call. 96.7% accuracy in", "5-fold cross-validation (n=30)."],
     "Python, Gemini, Claude, Whisper"),
    ("revback", "RevBack", "An agent that recovers unpaid invoices",
     ["Negotiates instalments and sends Razorpay", "payment links, with policy guardrails and", "human approval."],
     "LangGraph, FastAPI, Next.js, Redis"),
    ("syncspace", "SyncSpace", "Links, files and notes for groups",
     ["Live threads with typing indicators,", "role-based access, and direct uploads to S3", "through presigned URLs."],
     "React, Express, MongoDB, AWS S3"),
]

CSS = "@keyframes nudge{0%,80%,to{transform:none}90%{transform:translateX(5px)}}.nudge{animation:nudge 3.5s ease-in-out infinite}"

for n, (slug, name, tagline, lines, stack) in enumerate(PROJECTS):
    for mode, t in THEMES.items():
        body = [text(22, 66, name, t["text"], 18, 700), text(22, 87, tagline, t["blue"], 12.5),
                text(398, 66, "open ->", t["muted"], 11, extra='text-anchor="end" class="nudge"')]
        body += [text(22, 116 + i * 18, line, t["text"], 12) for i, line in enumerate(lines)]
        body.append(text(22, 186, stack, t["muted"], 11))
        save(f"project-{slug}-{mode}.svg", window(W, H, t, f"~/projects/{slug}", "\n".join(enter(line, n * 0.15 + i * 0.07) for i, line in enumerate(body)), CSS))
