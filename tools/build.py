"""Render the profile's SVG assets: the banner, the "I build" line, the
timeline and the footer, each in a dark and a light variant.

Text uses GitHub's own system font stacks (see svgkit.py), so the art reads
as part of the page rather than pasted onto it.

    python tools/build.py      # fontTools, if installed, sharpens measuring

The live activity card is drawn by stats.py, which a daily workflow runs.

Colours are GitHub's own Primer palette (see svgkit.py).
"""

import random

from svgkit import (
    MONO_MED, MONO_STACK, PALETTES, SANS, SANS_SEMI, SANS_STACK,
    num, publish, ridge, ridge_path, svg, text,
)


def banner(theme):
    p = PALETTES[theme]
    # Drawn at the README column's own width, so a font size here is the size
    # a visitor sees. Important text stays at or above GitHub's 16px body size.
    W, H = 840, 196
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
        (7, H - 56, 56, p["accent"], 0.08 if theme == "dark" else 0.07),
        (3, H - 33, 51, p["accent"], 0.12 if theme == "dark" else 0.10),
        (11, H - 10, 42, p["bone"], 0.06 if theme == "dark" else 0.05),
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
        # Low and to the right, so their rise ends below the tagline.
        x = rnd.uniform(520, W - 20)
        y = rnd.uniform(H - 30, H - 8)
        r = rnd.uniform(0.9, 1.8)
        dur = rnd.uniform(9, 16)
        delay = -rnd.uniform(0, dur)
        colour = p["accent2"] if i % 3 else p["accent"]
        parts.append(
            f'<circle class="mote" cx="{num(x)}" cy="{num(y)}" r="{num(r)}" fill="{colour}" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )

    # Top row.
    parts.append(text(SANS, "Software engineer · ML and generative AI", 16, pad, 22, p["muted"]))
    parts.append(text(SANS, "Boston, MA", 16, W - pad, 22, p["muted"], anchor="end"))

    # Name: one run of text, so the gap between the words is the font's own
    # and nothing depends on knowing how wide "Samarth" is.
    parts.append(
        f'<text x="{pad - 2}" y="84" font-family="{SANS_STACK}" font-size="48" letter-spacing="-1">'
        f'<tspan font-weight="600" fill="{p["bone"]}">Samarth</tspan> '
        f'<tspan font-weight="300" fill="{p["accent"]}">Galchar</tspan></text>'
    )

    # Tagline.
    parts.append(text(SANS, "Full-stack products and applied machine learning.", 17, pad, 122, p["muted"]))

    # Status line with a breathing dot.
    # Small tracked capitals, at the size this line had when the banner was
    # drawn at 1280 and scaled down (12.5px there); kept small by choice.
    sy = 158
    parts.append(f'<circle cx="{pad + 3}" cy="{sy - 3}" r="4.6" fill="{p["accent"]}" class="halo"/>')
    parts.append(f'<circle cx="{pad + 3}" cy="{sy - 3}" r="2.6" fill="{p["accent"]}"/>')
    parts.append(
        f'<text x="{pad + 13}" y="{sy}" font-family="{MONO_STACK}" font-size="8.2" letter-spacing="1.3">'
        f'<tspan font-weight="600" fill="{p["bone"]}">OPEN TO FULL-TIME ROLES</tspan>'
        f'<tspan fill="{p["muted"]}"> · M.S. CS, NORTHEASTERN &#8217;26</tspan></text>'
    )


    style = (
        ".mote{animation:rise linear infinite;transform-box:fill-box}"
        "@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:.9}"
        "85%{opacity:.6}100%{transform:translateY(-34px);opacity:0}}"
        ".halo{animation:breathe 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes breathe{0%,100%{opacity:.08;transform:scale(.7)}50%{opacity:.3;transform:scale(1.25)}}"
        ".ridge-far{animation:sway 26s ease-in-out infinite alternate}"
        ".ridge-mid{animation:sway 20s ease-in-out infinite alternate-reverse}"
        "@keyframes sway{to{transform:translateX(-12px)}}"
    )
    return svg(W, H, "".join(parts), "Samarth Galchar, software engineer, ML and generative AI", style)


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


# What I do, as one line: "I build" and then each kind of work in turn. No
# panel, so it reads as a sentence on the page rather than another widget.
DOES = [
    "chatbots that answer from your documents and cite them.",
    "LLM agents that plan, use tools and remember.",
    "deep learning models, trained on real data.",
    "full-stack apps that put AI in front of real users.",
]
HOLD = 4  # seconds each line stays up


def does(theme):
    p = PALETTES[theme]
    W, H, x, base, size = 840, 52, 6, 30, 22
    lead = "I build"
    start = x + SANS.measure(lead, size) * 1.08 + 8
    # A soft band of light sweeps across each line once while it is up, so the
    # line reads as live. One gradient serves every line: it repeats every HOLD
    # seconds, in step with the lines' own cycle.
    widest = max(SANS.measure(line, size) for line in DOES) * 1.08
    band = 120
    glow = "#E0AE6E" if theme == "dark" else "#B8833F"  # warm amber, like lamplight
    parts = [
        f'<defs><linearGradient id="shine" gradientUnits="userSpaceOnUse" '
        f'x1="{num(start - band)}" y1="0" x2="{num(start + band)}" y2="0">'
        f'<stop offset="0" stop-color="{p["accent"]}"/>'
        f'<stop offset=".5" stop-color="{glow}"/>'
        f'<stop offset="1" stop-color="{p["accent"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" '
        f'values="{-band} 0;{num(widest + band)} 0;{num(widest + band)} 0" keyTimes="0;.82;1" '
        f'dur="{HOLD}s" begin="{HOLD * 0.08:.2f}s" repeatCount="indefinite"/>'
        f'</linearGradient></defs>',
        text(SANS, lead, size, x, base, p["muted"]),
    ]
    for i, line in enumerate(DOES):
        width = SANS.measure(line, size)
        # Measured against Segoe UI; the margin absorbs wider system fonts.
        assert start + width * 1.08 < W, f"{line} overflows"
        parts.append(
            f'<g class="line" style="animation-delay:{i * HOLD}s;opacity:{1 if i == 0 else 0}">'
            + text(SANS, line, size, start, base, "url(#shine)") + "</g>"
        )
    cycle = HOLD * len(DOES)
    share = 100 / len(DOES)
    style = (
        f".line{{animation:show {cycle}s ease-in-out infinite both}}"
        f"@keyframes show{{0%{{opacity:0;transform:translateY(6px)}}{share * .12:.1f}%{{opacity:1;transform:none}}"
        f"{share * .88:.1f}%{{opacity:1;transform:none}}{share:.1f}%,100%{{opacity:0;transform:translateY(-6px)}}}}"
    )
    title = "I build " + " I build ".join(DOES)
    return svg(W, H, "".join(parts), title, style)


def wrap(font, s, size, width):
    """Break s into lines no wider than width."""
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


TIMELINE = [
    ("2020", "CHARUSAT", "B.Tech Computer Engineering"),
    ("2022–23", "Simform", "Full Stack Developer"),
    ("2025–26", "Cognitus", "Full Stack Intern"),
    ("2026", "Northeastern", "M.S. Computer Science"),
]


def timeline(theme):
    p = PALETTES[theme]
    W, step = 840, 210
    line_y = 40
    roles = [wrap(SANS, what, 16, step - 18) for _, _, what in TIMELINE]
    H = line_y + 58 + 21 * max(len(r) for r in roles)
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
        parts.append(text(MONO_MED, when, 16, x - 6, line_y - 16, accent))
        if last:
            parts.append(f'<circle cx="{x}" cy="{line_y}" r="9" fill="{accent}" fill-opacity="0.2" class="halo"/>')
        parts.append(
            f'<circle cx="{x}" cy="{line_y}" r="4.5" fill="{accent if last else PALETTES[theme]["head_text"]}" '
            f'fill-opacity="{1 if last else 0.85}"/>'
        )
        parts.append(text(SANS_SEMI, where, 18, x - 6, line_y + 38, ink))
        for k, line in enumerate(roles[i]):
            parts.append(text(SANS, line, 16, x - 6, line_y + 61 + 21 * k, p["muted"]))
    style = (
        ".halo{animation:breathe 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes breathe{0%,100%{opacity:.3;transform:scale(.7)}50%{opacity:1;transform:scale(1.3)}}"
    )
    title = "Timeline: " + "; ".join(f"{a} {b}, {c}" for a, b, c in TIMELINE)
    return svg(W, H, "".join(parts), title, style)


def main():
    for theme in PALETTES:
        publish(f"banner-{theme}", banner(theme))
        publish(f"footer-{theme}", footer(theme))
        publish(f"timeline-{theme}", timeline(theme))
        publish(f"does-{theme}", does(theme))


if __name__ == "__main__":
    main()
