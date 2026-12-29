"""Render the profile's SVG assets: the banner, section headings, link pills
and the footer, each in a dark and a light variant.

Text uses GitHub's own system font stacks (see svgkit.py), so the art reads
as part of the page rather than pasted onto it.

    python tools/build.py      # fontTools, if installed, sharpens measuring

The live activity card is drawn by stats.py, which a daily workflow runs.

Colours are GitHub's own Primer palette (see svgkit.py).
"""

import random
from pathlib import Path

from svgkit import (
    MONO, MONO_MED, MONO_STACK, OUT, PALETTES, SANS, SANS_SEMI, SANS_STACK,
    card, num, ridge, ridge_path, svg, text,
)


def banner(theme):
    p = PALETTES[theme]
    W, H = 1280, 290
    # Text lines up with the page column, like the pills and strip below it.
    pad = 6
    parts = []

    # No panel of its own: the page's background shows through, so the banner
    # reads as part of the profile. The hills fade out towards the text column
    # and towards the bottom edge instead of being cut off by a frame.
    parts.append(
        "<defs>"
        '<linearGradient id="fade-x" x1="0" x2="1" y1="0" y2="0">'
        '<stop offset="0.12" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="0.5" stop-color="#fff" stop-opacity="1"/>'
        '<stop offset="0.88" stop-color="#fff" stop-opacity="1"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="fade-y" x1="0" x2="0" y1="0" y2="1">'
        '<stop offset="0.8" stop-color="#fff" stop-opacity="1"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="hills-x" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
        f'<rect width="{W}" height="{H}" fill="url(#fade-x)"/></mask>'
        f'<mask id="hills-y" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
        f'<rect width="{W}" height="{H}" fill="url(#fade-y)"/></mask>'
        "</defs>"
    )
    parts.append('<g mask="url(#hills-y)"><g mask="url(#hills-x)">')

    # Three ridges, far to near, each lower and denser, the way haze works over
    # real hills. The motes above them take the contribution-graph green.
    layers = [
        (7, H - 84, 84, p["accent"], 0.08 if theme == "dark" else 0.07),
        (3, H - 49, 77, p["accent"], 0.12 if theme == "dark" else 0.10),
        (11, H - 15, 63, p["bone"], 0.06 if theme == "dark" else 0.05),
    ]
    for i, (seed, base, amp, colour, op) in enumerate(layers):
        pts = ridge(seed, 0, W + 40, base, amp)
        drift = ("ridge-far", "ridge-mid", "ridge-near")[i]
        parts.append(
            f'<path class="{drift}" d="{ridge_path(pts, H + 4)}" fill="{colour}" fill-opacity="{op}"/>'
        )
    parts.append("</g></g>")

    # Motes drifting up off the hills.
    rnd = random.Random(42)
    for i in range(14):
        x = rnd.uniform(620, W - 40)
        y = rnd.uniform(H - 110, H - 24)
        r = rnd.uniform(1, 2.1)
        dur = rnd.uniform(9, 16)
        delay = -rnd.uniform(0, dur)
        colour = p["accent2"] if i % 3 else p["accent"]
        parts.append(
            f'<circle class="mote" cx="{num(x)}" cy="{num(y)}" r="{num(r)}" fill="{colour}" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )

    # Top row.
    parts.append(text(MONO, "SOFTWARE ENGINEER · ML / GEN AI", 13, pad, 44, p["muted"], tracking=0.16))
    parts.append(text(MONO, "BOSTON, MA", 13, W - pad, 44, p["muted"], tracking=0.16, anchor="end"))

    # Name: one run of text, so the gap between the words is the font's own
    # and nothing depends on knowing how wide "Samarth" is.
    parts.append(
        f'<text x="{pad - 2}" y="132" font-family="{SANS_STACK}" font-size="66" letter-spacing="-1.5">'
        f'<tspan font-weight="600" fill="{p["bone"]}">Samarth</tspan> '
        f'<tspan font-weight="300" fill="{p["accent"]}">Galchar</tspan></text>'
    )

    # Tagline.
    parts.append(text(SANS, "Full-stack products and applied machine learning, and most of what I build sits between the two.", 20, pad, 178, p["muted"]))

    # Status line with a breathing dot.
    sy = 226
    parts.append(f'<circle cx="{pad + 4}" cy="{sy - 4}" r="7" fill="{p["accent"]}" class="halo"/>')
    parts.append(f'<circle cx="{pad + 4}" cy="{sy - 4}" r="4" fill="{p["accent"]}"/>')
    parts.append(
        f'<text x="{pad + 20}" y="{sy}" font-family="{MONO_STACK}" font-size="12.5" letter-spacing="2">'
        f'<tspan font-weight="600" fill="{p["bone"]}">OPEN TO FULL-TIME ROLES</tspan>'
        f'<tspan fill="{p["muted"]}"> · M.S. CS, NORTHEASTERN &#8217;26</tspan></text>'
    )


    style = (
        ".mote{animation:rise linear infinite;transform-box:fill-box}"
        "@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:.9}"
        "85%{opacity:.6}100%{transform:translateY(-110px);opacity:0}}"
        ".halo{animation:breathe 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes breathe{0%,100%{opacity:.08;transform:scale(.7)}50%{opacity:.3;transform:scale(1.25)}}"
        ".ridge-far{animation:sway 26s ease-in-out infinite alternate}"
        ".ridge-mid{animation:sway 20s ease-in-out infinite alternate-reverse}"
        "@keyframes sway{to{transform:translateX(-18px)}}"
    )
    return svg(W, H, "".join(parts), "Samarth Galchar, software engineer, ML and generative AI", style)


def heading(theme, index, title):
    p = PALETTES[theme]
    # 840 wide is roughly GitHub's README column, so on desktop the heading
    # draws near 1:1, and on a phone it shrinks far less than a 1280 one would.
    W, H = 840, 46
    base = 32
    parts = []
    parts.append(text(MONO_MED, index, 12, 0, base - 1, p["head_accent"], tracking=0.1))
    parts.append(text(SANS_SEMI, title, 20, 28, base, p["head_text"]))
    # Measured against Segoe UI; the margin absorbs wider system fonts.
    x = 28 + SANS_SEMI.measure(title, 20) * 1.08 + 16
    parts.append(
        f'<line x1="{num(x)}" y1="{base - 7}" x2="{W}" y2="{base - 7}" '
        f'stroke="{p["head_text"]}" stroke-opacity="{0.22 if theme == "dark" else 0.25}" stroke-width="1"/>'
    )
    parts.append(f'<circle cx="{num(x)}" cy="{base - 7}" r="2.5" fill="{p["head_accent"]}"/>')
    return svg(W, H, "".join(parts), title)


def pill(theme, label):
    p = PALETTES[theme]
    size, track, side = 12, 0.14, 18
    text_w = MONO_MED.measure(label, size, track)
    arrow = 9
    W = int(text_w + arrow + 10 + 2 * side)
    H = 34
    parts = [
        # Outline only, in the same hairline as the cards, so the links read as
        # part of the page rather than as buttons shouting for attention.
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{(H - 1) / 2}" '
        f'fill="none" stroke="{p["line"]}" stroke-opacity="{p["line_op"]}"/>'
    ]
    parts.append(text(MONO_MED, label, size, side, H / 2 + 4, p["bone"], tracking=track))
    ax = side + text_w + 10
    parts.append(
        f'<path d="M{num(ax)} {H / 2 + 4.5}L{num(ax + 9)} {H / 2 - 4.5}M{num(ax + 2)} {H / 2 - 4.5}H{num(ax + 9)}V{H / 2 + 2.5}" '
        f'fill="none" stroke="{p["muted"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return svg(W, H, "".join(parts), label)


def footer(theme):
    p = PALETTES[theme]
    W, H = 1280, 72
    # Fade both ends so the strip reads as a horizon, not a pasted block.
    parts = [
        '<defs><linearGradient id="edge" x1="0" x2="1">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="0.25" stop-color="#fff"/><stop offset="0.75" stop-color="#fff"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask></defs>'
        '<g mask="url(#m)">'
    ]
    for seed, base, amp, colour, op in (
        (5, 58, 42, p["head_accent"], 0.14),
        (9, 72, 27, p["head_text"], 0.07),
    ):
        parts.append(
            f'<path d="{ridge_path(ridge(seed, 0, W, base, amp), H)}" fill="{colour}" fill-opacity="{op}"/>'
        )
    parts.append("</g>")
    return svg(W, H, "".join(parts), "")


# What I can do with AI, one column each: the work, where I did it, and the
# tools. Every claim points at a project someone can open and check.
SKILLS = [
    ("RAG", "Answers grounded in your own documents, with sources.",
     "CramRAG, AIthlete", "LangChain · pgvector"),
    ("AGENTS", "Multi-step LLM agents that use tools and keep state.",
     "AIthlete, Onward", "LangGraph · Postgres"),
    ("MODELS", "Deep learning models, trained and evaluated on real data.",
     "Stem separation", "PyTorch · torchaudio"),
    ("PRODUCT", "The app around the model: APIs, web, cloud and CI.",
     "Simform, Cognitus", "React · FastAPI · Docker"),
]


def wrap(font, s, size, width):
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        # Measured against Segoe UI; the margin absorbs wider system fonts.
        if line and font.measure(trial, size) * 1.08 > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def skills(theme):
    p = PALETTES[theme]
    W, pad, gap, size, lead = 840, 26, 18, 14, 20
    col = (W - 2 * pad) / len(SKILLS)
    inner = col - 2 * gap
    wrapped = [wrap(SANS, what, size, inner) for _, what, _, _ in SKILLS]
    depth = max(len(w) for w in wrapped)
    top = pad + 40                     # first line of the claim
    built = top + depth * lead + 8     # where it was done
    tools = built + 20                 # tools used
    H = tools + pad - 4
    parts = [card(p, W, H, radius=14)]
    for c, ((label, _, where, used), lines) in enumerate(zip(SKILLS, wrapped)):
        x = pad + c * col + (gap if c else 0) - (0 if c else 0)
        if c:
            lx = num(pad + c * col)
            parts.append(f'<line x1="{lx}" y1="{pad}" x2="{lx}" y2="{num(H - pad)}" '
                         f'stroke="{p["line"]}" stroke-opacity="{p["line_op"]}"/>')
        parts.append(text(MONO_MED, label, 10.5, x, pad + 10, p["accent"], tracking=0.14))
        for i, line in enumerate(lines):
            parts.append(text(SANS, line, size, x, top + i * lead, p["bone"]))
        parts.append(text(SANS_SEMI, where, 12.5, x, built, p["muted"]))
        parts.append(text(MONO, used, 10, x, tools, p["muted"]))
    title = "What I do with AI. " + " ".join(f"{l if l == 'RAG' else l.capitalize()}: {w} {b}. {t.replace(' · ', ', ')}." for l, w, b, t in SKILLS)
    return svg(W, H, "".join(parts), title)


TIMELINE = [
    ("2020", "Charotar Univ.", "B.TECH COMPUTER ENGINEERING"),
    ("2022–23", "Simform", "FULL STACK DEVELOPER"),
    ("2025–26", "Cognitus", "FULL STACK INTERN"),
    ("2026", "Northeastern", "M.S. COMPUTER SCIENCE"),
]


def timeline(theme):
    p = PALETTES[theme]
    W, H = 840, 112
    line_y, step = 38, 210
    ink, accent = p["head_text"], p["head_accent"]
    parts = [
        f'<line x1="6" y1="{line_y}" x2="{3 * step + 6}" y2="{line_y}" stroke="{ink}" stroke-opacity="0.3" stroke-width="1"/>',
        # What comes next: the line keeps going, dashed.
        f'<line x1="{3 * step + 6}" y1="{line_y}" x2="{W}" y2="{line_y}" stroke="{accent}" stroke-opacity="0.7" '
        f'stroke-width="1" stroke-dasharray="2 6" stroke-linecap="round"/>',
    ]
    for i, (when, where, what) in enumerate(TIMELINE):
        x = i * step + 6
        last = i == len(TIMELINE) - 1
        parts.append(text(MONO_MED, when, 11.5, x - 6, line_y - 16, accent, tracking=0.1))
        if last:
            parts.append(f'<circle cx="{x}" cy="{line_y}" r="9" fill="{accent}" fill-opacity="0.2" class="halo"/>')
        parts.append(
            f'<circle cx="{x}" cy="{line_y}" r="4.5" fill="{accent if last else PALETTES[theme]["head_text"]}" '
            f'fill-opacity="{1 if last else 0.85}"/>'
        )
        parts.append(text(SANS_SEMI, where, 17, x - 6, line_y + 36, ink))
        parts.append(text(MONO, what, 10.5, x - 6, line_y + 56, ink, tracking=0.06, opacity=0.7))
    style = (
        ".halo{animation:breathe 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes breathe{0%,100%{opacity:.3;transform:scale(.7)}50%{opacity:1;transform:scale(1.3)}}"
    )
    title = "Timeline: " + "; ".join(f"{a} {b}, {c.lower()}" for a, b, c in TIMELINE)
    return svg(W, H, "".join(parts), title, style)


SECTIONS = [
    ("experience", "01", "Path so far"),
    ("activity", "02", "On GitHub"),
    ("listening", "03", "Listening"),
]

PILLS = [("portfolio", "PORTFOLIO"), ("linkedin", "LINKEDIN"), ("resume", "RÉSUMÉ")]


def main():
    for old in [*OUT.glob("h-*.svg"), *OUT.glob("stack-*.svg")]:
        old.unlink()
    for theme in PALETTES:
        files = {
            f"banner-{theme}.svg": banner(theme),
            f"footer-{theme}.svg": footer(theme),
            f"timeline-{theme}.svg": timeline(theme),
            f"ai-{theme}.svg": skills(theme),
        }
        for slug, idx, title in SECTIONS:
            files[f"h-{slug}-{theme}.svg"] = heading(theme, idx, title)
        for slug, label in PILLS:
            files[f"pill-{slug}-{theme}.svg"] = pill(theme, label)
        for name, body in files.items():
            (OUT / name).write_text(body, encoding="utf-8")
    print("wrote", len(list(OUT.glob("*.svg"))), "svgs")


if __name__ == "__main__":
    main()
