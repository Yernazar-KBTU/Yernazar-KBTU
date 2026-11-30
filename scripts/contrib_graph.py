"""Draw the last N weeks of a GitHub contribution graph as an SVG with normal-size squares.

Usage: python scripts/contrib_graph.py <username> <weeks> <output.svg>
"""
import datetime as dt
import re
import sys
import urllib.request

CELL, GAP = 11, 3
STEP = CELL + GAP
LEFT, TOP = 30, 20
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fetch_levels(user):
    req = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={"User-Agent": "contrib-graph"},
    )
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    levels = {}
    for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        date = re.search(r'data-date="([\d-]+)"', tag)
        level = re.search(r'data-level="(\d)"', tag)
        if date and level:
            levels[dt.date.fromisoformat(date.group(1))] = int(level.group(1))
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    return levels, (total.group(1) if total else None)


def render(levels, total, weeks):
    last = max(levels)
    # Start on the Sunday `weeks - 1` weeks before the week containing `last`.
    start = last - dt.timedelta(days=(last.weekday() + 1) % 7) - dt.timedelta(weeks=weeks - 1)
    width = LEFT + weeks * STEP + 4
    height = TOP + 7 * STEP + 26
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" font-size="10">',
        "<style>"
        ".t{fill:#57606a}.l0{fill:#ebedf0}.l1{fill:#9be9a8}.l2{fill:#40c463}.l3{fill:#30a14e}.l4{fill:#216e39}"
        "rect{shape-rendering:geometricPrecision;stroke:rgba(27,31,35,.06);stroke-width:1}"
        "@media (prefers-color-scheme:dark){.t{fill:#8b949e}.l0{fill:#161b22}.l1{fill:#0e4429}"
        ".l2{fill:#006d32}.l3{fill:#26a641}.l4{fill:#39d353}rect{stroke:rgba(255,255,255,.05)}}"
        "</style>",
    ]
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        out.append(f'<text class="t" x="0" y="{TOP + row * STEP + 9}">{label}</text>')
    prev_month = None
    for w in range(weeks):
        week_start = start + dt.timedelta(weeks=w)
        if week_start.month != prev_month and week_start.day <= 7 or w == 0:
            if w < weeks - 2:
                out.append(f'<text class="t" x="{LEFT + w * STEP}" y="12">{MONTHS[week_start.month - 1]}</text>')
            prev_month = week_start.month
        for d in range(7):
            day = week_start + dt.timedelta(days=d)
            if day > last:
                break
            lvl = levels.get(day, 0)
            out.append(
                f'<rect class="l{lvl}" x="{LEFT + w * STEP}" y="{TOP + d * STEP}" '
                f'width="{CELL}" height="{CELL}" rx="2"><title>{day}</title></rect>'
            )
    caption = f"{total} contributions in the last year" if total else ""
    out.append(f'<text class="t" x="{LEFT}" y="{height - 6}">{caption}</text>')
    legend_x = width - 4 - 5 * STEP - 30
    out.append(f'<text class="t" x="{legend_x - 26}" y="{height - 6}">Less</text>')
    for i in range(5):
        out.append(f'<rect class="l{i}" x="{legend_x + i * STEP}" y="{height - 16}" width="{CELL}" height="{CELL}" rx="2"/>')
    out.append(f'<text class="t" x="{legend_x + 5 * STEP + 2}" y="{height - 6}">More</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    user, weeks, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    levels, total = fetch_levels(user)
    with open(path, "w") as f:
        f.write(render(levels, total, weeks))
    print(f"wrote {path}: {sum(1 for v in levels.values() if v)} active days")
