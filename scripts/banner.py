"""Render the profile banner with a seasonal line that changes every day (Almaty time).

Dec 1 - end of Feb : "Day N of winter"
Dec 31             : "New Year's Eve"
Jan 1 - Jan 3      : "Happy New Year <year>!"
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
        return "New Year's Eve"
    if today.month == 1 and today.day <= 3:
        return f"Happy New Year {today.year}!"
    if today.month == 12 or today.month <= 2:
        winter_start = dt.date(today.year if today.month == 12 else today.year - 1, 12, 1)
        return f"Day {(today - winter_start).days + 1} of winter"
    return None


def background():
    # GitHub does not load external images inside an SVG, so the looping
    # fireplace video (animated WebP) is embedded as a data URI.
    with open(BG_VIDEO, "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode()


SLOT = 4.0          # seconds each subtitle line stays on screen
START = 0.35        # pause before typing starts
TYPE_DT = 0.055     # seconds per typed character
ERASE_AT = 3.25     # when backspacing starts inside a slot
ERASE_DT = 0.014    # seconds per erased character
SIZE = 22           # subtitle font size (px)


def esc(ch):
    return {"&": "&amp;", "<": "&lt;", ">": "&gt;"}.get(ch, ch)


def typed_subtitle(lines):
    """Type each line letter by letter with a caret, backspace it, then show the next one.

    Hidden letters get font-size 0, so they take no space and the caret always sits
    right after the last typed letter.
    """
    total = SLOT * len(lines)
    pct = lambda t: f"{100 * t / total:.3f}%"
    css, out = [".ch{font-size:0}"], []
    for k, (text, color) in enumerate(lines):
        t0 = k * SLOT
        css.append(f"@keyframes ln{k}{{0%,{pct(t0)}{{opacity:0}}{pct(t0 + .001)},{pct(t0 + SLOT - .001)}"
                   f"{{opacity:1}}{pct(t0 + SLOT)},100%{{opacity:0}}}}")
        spans, n = [], len(text)
        for i, ch in enumerate(text):
            on = t0 + START + i * TYPE_DT
            off = t0 + ERASE_AT + (n - 1 - i) * ERASE_DT
            css.append(f"@keyframes c{k}_{i}{{0%,{pct(on)}{{font-size:0}}{pct(on + .001)},{pct(off)}"
                       f"{{font-size:{SIZE}px}}{pct(off + .001)},100%{{font-size:0}}}}")
            spans.append(f'<tspan class="ch" style="animation:c{k}_{i} {total:.2f}s linear infinite">'
                         f'{esc(ch)}</tspan>')
        caret = (f'<tspan style="font-size:{SIZE}px;animation:blink 1s steps(1) infinite">|</tspan>')
        out.append(f'      <g style="opacity:0;animation:ln{k} {total:.2f}s linear infinite">'
                   f'<text x="40" y="145" fill="{color}" xml:space="preserve">{"".join(spans)}{caret}</text></g>')
    return f"<style>{''.join(css)}</style>\n" + "\n".join(out)


def render(today):
    svg = open(TEMPLATE, encoding="utf-8").read().replace("{{BG_VIDEO}}", background())
    line = season_line(today)
    lines = [("3rd-year student at KBTU · Almaty", "#cfe8ff")]
    if line:
        lines.append((line, "#ffd166"))
    return svg.replace("{{SUBTITLE}}", typed_subtitle(lines)), line


if __name__ == "__main__":
    out = sys.argv[1]
    today = (dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2
             else dt.datetime.now(ALMATY).date())
    svg, line = render(today)
    open(out, "w", encoding="utf-8").write(svg)
    print(f"{today}: {line or '(no seasonal line)'}")
