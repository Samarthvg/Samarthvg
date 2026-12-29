"""Draw assets/activity-{dark,light}.svg from live GitHub data.

Standard library only. Run daily by .github/workflows/stats.yml, which commits the result only when
it changes. Locally:

    GH_TOKEN=$(gh auth token) python tools/stats.py

With the workflow's own GITHUB_TOKEN only public repositories are visible. Set
a STATS_TOKEN secret (a fine-grained token with read-only Metadata on all of
your repositories) to count private repositories' languages too. Repository
names never appear in the output, only totals.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.request
from collections import Counter

from svgkit import MONO, MONO_MED, PALETTES, SANS, SANS_LIGHT, SANS_SEMI, card, num, publish, svg, text

LOGIN = os.environ.get("STATS_LOGIN", "Samarthvg")
WEEKS = 16
TOP_LANGUAGES = 5
# A notebook is Python with its outputs saved alongside; counting it as its
# own language mostly measures how many plots were left in the cells.
MERGE = {"Jupyter Notebook": "Python"}

QUERY = """
query($login: String!, $after: String) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      totalRepositoriesWithContributedCommits
    }
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, isFork: false) {
      pageInfo { hasNextPage endCursor }
      nodes { languages(first: 20) { edges { size node { name color } } } }
    }
  }
}
"""


def graphql(token: str, variables: dict) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.load(resp)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]["user"]


def fetch(token: str) -> dict:
    after, languages, colours, first = None, Counter(), {}, None
    while True:
        user = graphql(token, {"login": LOGIN, "after": after})
        first = first or user
        repos = user["repositories"]
        for repo in repos["nodes"]:
            for edge in repo["languages"]["edges"]:
                raw = edge["node"]["name"]
                name = MERGE.get(raw, raw)
                languages[name] += edge["size"]
                if name == raw and edge["node"]["color"]:
                    colours[name] = edge["node"]["color"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        after = repos["pageInfo"]["endCursor"]

    collection = first["contributionsCollection"]
    days = [d for w in collection["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    # (first day of the week, contributions that week)
    weekly = [
        (w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"]))
        for w in collection["contributionCalendar"]["weeks"]
    ]
    total = sum(languages.values()) or 1
    return {
        "year": collection["contributionCalendar"]["totalContributions"],
        "best_week": max(n for _, n in weekly),
        "repos": collection["totalRepositoriesWithContributedCommits"],
        "weekly": weekly[-WEEKS:],
        # GitHub's own language colours, the ones on every repository page.
        "languages": [(n, s / total, colours.get(n)) for n, s in languages.most_common(TOP_LANGUAGES)],
        "as_of": days[-1]["date"],
    }


def nice_ceiling(v: int) -> int:
    """The smallest 1, 2 or 5 times a power of ten that is at least v."""
    step = 1
    while True:
        for m in (1, 2, 5):
            if m * step >= v:
                return m * step
        step *= 10


def weekly_bars(p: dict, weekly: list, left: float, right: float, top: float, base: float) -> str:
    """Contributions per week: a linear scale from a shared baseline, one
    gridline at a round number, the busiest and latest weeks labelled, months
    underneath."""
    parts = []
    tick = nice_ceiling(max((n for _, n in weekly), default=0) or 1)
    label_w = MONO.measure(f"{tick:,}", 12) + 8
    plot_l = left + label_w
    gap = 4
    slot = (right - plot_l + gap) / len(weekly)
    bw = min(24, slot - gap)
    scale = (base - top) / tick

    # Gridline at the round tick, and the baseline, both hairlines.
    parts.append(text(MONO, f"{tick:,}", 12, left, top + 4, p["muted"]))
    parts.append(f'<line x1="{num(plot_l)}" y1="{top}" x2="{num(right)}" y2="{top}" stroke="{p["line"]}"/>')
    parts.append(text(MONO, "0", 12, left, base + 4, p["muted"]))

    peak_i = max(range(len(weekly)), key=lambda i: weekly[i][1])
    prev_month, months = None, []
    for i, (start, n) in enumerate(weekly):
        x = plot_l + i * slot
        if n:
            h = max(2.0, n * scale)
            r = min(4.0, bw / 2, h)
            y = base - h
            # Rounded at the data end, square on the baseline.
            parts.append(
                f'<path d="M{num(x)} {num(base)}V{num(y + r)}Q{num(x)} {num(y)} {num(x + r)} {num(y)}'
                f'H{num(x + bw - r)}Q{num(x + bw)} {num(y)} {num(x + bw)} {num(y + r)}V{num(base)}Z" fill="{p["bar"]}">'
                f"<title>Week of {start}: {n} contributions</title></path>"
            )
        # Label only the busiest week and the current one, so the numbers stay
        # few enough to mean something.
        if n and (i == peak_i or i == len(weekly) - 1):
            parts.append(text(MONO_MED, str(n), 13, x + bw / 2, base - n * scale - 6, p["bone"], anchor="middle"))
        if start[:7] != prev_month:
            months.append((x, dt.date.fromisoformat(start).strftime("%b").upper()))
            prev_month = start[:7]
    # The window usually opens mid-month; drop that first label when the next
    # month's would crowd it.
    if len(months) > 1 and months[1][0] - months[0][0] < 2 * slot:
        months.pop(0)
    for x, label in months:
        parts.append(text(MONO, label, 12, x, base + 19, p["muted"], tracking=0.06))
    parts.append(f'<line x1="{num(plot_l)}" y1="{base}" x2="{num(right)}" y2="{base}" stroke="{p["muted"]}" stroke-opacity="0.6"/>')
    return "".join(parts)


def activity(theme: str, s: dict) -> str:
    p = PALETTES[theme]
    # Figures, their labels and the languages are 16px or larger, GitHub's
    # body size; section and axis labels are smaller.
    W, H = 840, 312
    parts = [card(p, W, H)]
    split = 452
    parts.append(
        f'<line x1="{split}" y1="24" x2="{split}" y2="{H - 24}" stroke="{p["line"]}" stroke-opacity="{p["line_op"]}"/>'
    )

    # Left: three figures, then weekly bars.
    x0 = 32
    figures = [
        (f'{s["year"]:,}', "Past year"),
        (f'{s["best_week"]:,}', "Busiest week"),
        (str(s["repos"]), "Repositories"),
    ]
    parts.append(text(MONO, "CONTRIBUTIONS", 12, x0, 42, p["muted"], tracking=0.14))
    col = (split - 2 * x0) / 3
    for i, (figure, label) in enumerate(figures):
        x = x0 + i * col
        parts.append(text(SANS_LIGHT, figure, 40, x - 1, 94, p["accent"]))
        parts.append(text(SANS, label, 16, x, 120, p["bone"]))

    parts.append(text(MONO, f"PER WEEK, LAST {WEEKS} WEEKS", 12, x0, 164, p["muted"], tracking=0.14))
    parts.append(weekly_bars(p, s["weekly"], left=x0, right=split - x0, top=200, base=256))

    # Right: languages by share of code.
    rx = split + 36
    rw = W - rx - 32
    parts.append(text(MONO, "LANGUAGES", 12, rx, 42, p["muted"], tracking=0.14))
    row = 42
    top_share = s["languages"][0][1] if s["languages"] else 1
    for i, (name, share, colour) in enumerate(s["languages"]):
        y = 80 + i * row
        parts.append(text(SANS_SEMI, name, 16, rx, y, p["bone"]))
        parts.append(text(SANS, f"{share * 100:.0f}%", 16, rx + rw, y, p["muted"], anchor="end"))
        parts.append(
            f'<rect x="{rx}" y="{y + 10}" width="{num(rw)}" height="4" rx="2" fill="{p["bone"]}" fill-opacity="0.1"/>'
        )
        parts.append(
            f'<rect x="{rx}" y="{y + 10}" width="{num(max(4, rw * share / top_share))}" height="4" rx="2" '
            f'fill="{colour or p["accent"]}"/>'
        )

    stamp = dt.date.fromisoformat(s["as_of"]).strftime("UPDATED %d %b %Y").upper()
    parts.append(text(MONO, stamp, 12, W - 32, H - 20, p["muted"], tracking=0.1, anchor="end", opacity=0.8))

    langs = ", ".join(f"{n} {sh * 100:.0f}%" for n, sh, _ in s["languages"])
    title = (
        f'{s["year"]} contributions in the past year, {s["best_week"]} in the busiest week, '
        f'commits to {s["repos"]} repositories. Languages: {langs}.'
    )
    return svg(W, H, "".join(parts), title)


def main():
    token = os.environ.get("GH_TOKEN") or os.environ["GITHUB_TOKEN"]
    s = fetch(token)
    for theme in PALETTES:
        publish(f"activity-{theme}", activity(theme, s))
    print(json.dumps({k: v for k, v in s.items() if k != "weekly"}))


if __name__ == "__main__":
    main()
