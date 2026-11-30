"""Render the profile banner with a seasonal line that changes every day (Almaty time).

Dec 1 - end of Feb : "Day N of winter ❄️"
Dec 31             : "New Year's Eve 🎄"
Jan 1 - Jan 3      : "Happy New Year <year>! 🎄"
rest of the year   : no seasonal line, only the KBTU line is shown

Usage: python scripts/banner.py <out.svg> [YYYY-MM-DD]
"""
import base64
import datetime as dt
import os
import sys

ALMATY = dt.timezone(dt.timedelta(hours=5))
HERE = os.path.dirname(__file__)
TEMPLATE = os.path.join(HERE, "banner.template.svg")
BG_VIDEO = os.path.join(HERE, "banner-bg.webp")


def season_line(today):
    if today.month == 12 and today.day == 31:
        return "New Year's Eve 🎄"
    if today.month == 1 and today.day <= 3:
        return f"Happy New Year {today.year}! 🎄"
    if today.month == 12 or today.month <= 2:
        winter_start = dt.date(today.year if today.month == 12 else today.year - 1, 12, 1)
        return f"Day {(today - winter_start).days + 1} of winter ❄️"
    return None


def background():
    # GitHub does not load external images inside an SVG, so the looping
    # fireplace video (animated WebP) is embedded as a data URI.
    with open(BG_VIDEO, "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode()


def render(today):
    svg = open(TEMPLATE, encoding="utf-8").read().replace("{{BG_VIDEO}}", background())
    line = season_line(today)
    if line:
        block = (f'      <g class="line l2"><text class="type" x="40" y="145" '
                 f'fill="#ffd166">{line}</text></g>')
    else:
        block = ""
        # only the KBTU line: keep it on screen all the time
        svg = svg.replace(".l1{animation:show 8s infinite 0s}", ".l1{opacity:1}")
    return svg.replace("{{SEASON_LINE}}", block), line


if __name__ == "__main__":
    out = sys.argv[1]
    today = (dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2
             else dt.datetime.now(ALMATY).date())
    svg, line = render(today)
    open(out, "w", encoding="utf-8").write(svg)
    print(f"{today}: {line or '(no seasonal line)'}")
