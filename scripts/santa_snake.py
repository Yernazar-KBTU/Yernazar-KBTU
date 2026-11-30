"""Santa snake for a GitHub profile.

A Santa-styled snake leaves its little house (built from graph cubes), eats every
contribution "gift", grows one segment per gift, walks back home, goes in through
the door, and the loop starts again. Snow falls on top.

Usage: python scripts/santa_snake.py <username> <out-light.svg> <out-dark.svg>
"""
import datetime as dt
import random
import re
import sys
import urllib.request
from collections import deque

STEP, CELL, PAD = 16, 12, 2          # grid pitch, cube size, cube offset in a cell
ROWS = 7
DT = 0.11                            # seconds per grid step
START_LEN = 3

THEMES = {
    "light": {
        "bg": "#ffffff", "empty": "#ebedf0", "border": "#1b1f230f",
        "levels": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "snow": "#9cc3e6", "ribbon": "#d62839", "bow": "#ff6b6b",
    },
    "dark": {
        "bg": "#0d1117", "empty": "#161b22", "border": "#ffffff0d",
        "levels": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "snow": "#ffffff", "ribbon": "#e5383b", "bow": "#ff8787",
    },
}
HOUSE = {"roof": "#c1121f", "roof_dark": "#8d0801", "snow": "#ffffff", "wall": "#a0663a",
         "wall_dark": "#7f4f24", "window": "#ffd166", "door": "#5a3214", "knob": "#ffd166",
         "chimney": "#6c757d"}


# ---------------------------------------------------------------- data
def fetch_grid(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                                 headers={"User-Agent": "santa-snake"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    days = {}
    for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        d = re.search(r'data-date="([\d-]+)"', tag)
        lv = re.search(r'data-level="(\d)"', tag)
        if d and lv:
            days[dt.date.fromisoformat(d.group(1))] = int(lv.group(1))
    first = min(days)
    first_sunday = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    grid = {}
    for day, lv in days.items():
        col = (day - first_sunday).days // 7
        row = (day.weekday() + 1) % 7
        grid[(col, row)] = lv
    cols = max(c for c, _ in grid) + 1
    return grid, cols


# ---------------------------------------------------------------- house
def house_cells(c0):
    """Cube roles of a 6-wide, 7-tall house whose left column is c0."""
    cells = {}
    cells[(c0 + 4, 0)] = "chimney"
    for c in (c0 + 2, c0 + 3):
        cells[(c, 0)] = "roof_snow"
    for c in range(c0 + 1, c0 + 5):
        cells[(c, 1)] = "roof"
    for c in range(c0, c0 + 6):
        cells[(c, 2)] = "roof_dark"
    for r in range(3, 7):
        for c in range(c0 + 1, c0 + 5):
            cells[(c, r)] = "wall" if (c + r) % 2 else "wall_dark"
    cells[(c0 + 2, 4)] = "window"
    cells[(c0 + 4, 5)] = "door"
    cells[(c0 + 4, 6)] = "door"
    return cells


def pick_house(grid):
    for c0 in range(0, 20):
        if all(grid.get((c, r), 0) == 0 for c in range(c0, c0 + 7) for r in range(ROWS)):
            return c0
    return 0


# ---------------------------------------------------------------- path
def bfs(start, goal, blocked, cols):
    prev = {start: None}
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur == goal:
            break
        c, r = cur
        for nxt in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
            if 0 <= nxt[0] < cols and 0 <= nxt[1] < ROWS and nxt not in blocked and nxt not in prev:
                prev[nxt] = cur
                q.append(nxt)
    path, cur = [], goal
    while cur != start:
        path.append(cur)
        cur = prev[cur]
    return path[::-1]


def plan(grid, cols, house):
    door = next(cell for cell, role in house.items() if role == "door" and cell[1] == 6)
    outside = (door[0] + 1, door[1])
    blocked = set(house)
    gifts = [cell for cell, lv in grid.items() if lv > 0 and cell not in house]

    path = [door, outside]
    eat_step = {}
    pos, left = outside, set(gifts)
    while left:
        target = min(left, key=lambda g: (abs(g[0] - pos[0]) + abs(g[1] - pos[1]), g))
        path += bfs(pos, target, blocked, cols)
        eat_step[target] = len(path) - 1
        pos = target
        left.discard(target)
    path += bfs(pos, outside, blocked, cols)
    path.append(door)
    return path, eat_step, gifts


# ---------------------------------------------------------------- svg helpers
def xy(cell):
    return cell[0] * STEP, cell[1] * STEP


def keyframes(name, path, total_steps):
    """Translate keyframes for the head along `path`, then wait at the door."""
    frames, last = [], None
    for i, cell in enumerate(path):
        pct = 100 * i / total_steps
        x, y = xy(cell)
        frames.append(f"{pct:.3f}%{{transform:translate({x}px,{y}px)}}")
        last = (x, y)
    frames.append(f"100%{{transform:translate({last[0]}px,{last[1]}px)}}")
    return f"@keyframes {name}{{{''.join(frames)}}}"


def santa_head():
    return (
        # face
        '<circle cx="8" cy="8.6" r="5.6" fill="#f6c9a8"/>'
        # beard
        '<path d="M2.3 8.6 C2.6 14.5 6 16.6 8 16.6 C10 16.6 13.4 14.5 13.7 8.6 '
        'C12 10.6 10.4 10.2 8 10.4 C5.6 10.2 4 10.6 2.3 8.6 Z" fill="#ffffff" stroke="#dfe3e8" stroke-width=".4"/>'
        # moustache and nose
        '<path d="M4.6 10.2 C6 9 7.4 9.4 8 10 C8.6 9.4 10 9 11.4 10.2 C10 11.2 8.8 10.9 8 10.6 '
        'C7.2 10.9 6 11.2 4.6 10.2 Z" fill="#ffffff" stroke="#dfe3e8" stroke-width=".3"/>'
        '<circle cx="8" cy="8.9" r="1" fill="#e98a7a"/>'
        # hat
        '<path d="M2.2 5.4 C3.4 -1.6 9 -6.4 16.6 -4.6 C13.4 -3 12.8 1 13.8 5.4 Z" fill="#d62828"/>'
        '<rect x="1.4" y="3.6" width="13.2" height="3.4" rx="1.7" fill="#ffffff" stroke="#dfe3e8" stroke-width=".4"/>'
        '<circle cx="16.8" cy="-4.4" r="2.2" fill="#ffffff" stroke="#dfe3e8" stroke-width=".4"/>'
    )


def santa_body(i):
    parts = [
        f'<rect x="{PAD}" y="{PAD}" width="{CELL}" height="{CELL}" rx="3" fill="#d62828" stroke="#9d0208" stroke-width=".8"/>',
        f'<rect x="{PAD}" y="{PAD + CELL - 3.2}" width="{CELL}" height="3.2" rx="1.6" fill="#ffffff"/>',
    ]
    if i % 3 == 1:  # belt with a golden buckle
        parts.append(f'<rect x="{PAD}" y="{PAD + 4.6}" width="{CELL}" height="2.6" fill="#1b1b1b"/>')
        parts.append(f'<rect x="{PAD + 4.3}" y="{PAD + 4}" width="3.4" height="3.8" rx=".6" fill="none" stroke="#ffd166" stroke-width="1"/>')
    return "".join(parts)


def gift(cell, color, theme):
    x, y = xy(cell)
    x, y = x + PAD, y + PAD
    cx, cy = x + CELL / 2, y + CELL / 2
    r, b = theme["ribbon"], theme["bow"]
    return (
        f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{color}" stroke="{theme["border"]}"/>'
        f'<rect x="{cx - 1.1:.1f}" y="{y}" width="2.2" height="{CELL}" fill="{r}"/>'
        f'<rect x="{x}" y="{cy - 1.1:.1f}" width="{CELL}" height="2.2" fill="{r}"/>'
        f'<ellipse cx="{cx - 2.3:.1f}" cy="{y + .6:.1f}" rx="2.3" ry="1.5" fill="none" stroke="{r}" stroke-width="1.2"/>'
        f'<ellipse cx="{cx + 2.3:.1f}" cy="{y + .6:.1f}" rx="2.3" ry="1.5" fill="none" stroke="{r}" stroke-width="1.2"/>'
        f'<circle cx="{cx:.1f}" cy="{y + .8:.1f}" r="1.3" fill="{b}"/>'
    )


def house_cube(cell, role):
    x, y = xy(cell)
    x, y = x + PAD, y + PAD
    base = f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{HOUSE.get(role, HOUSE["roof"])}"/>'
    if role == "roof_snow":
        return (f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{HOUSE["roof"]}"/>'
                f'<path d="M{x} {y + 5} Q{x + 3} {y + 8} {x + 6} {y + 5} Q{x + 9} {y + 8} {x + 12} {y + 5} '
                f'L{x + 12} {y + 2} Q{x + 12} {y} {x + 10} {y} L{x + 2} {y} Q{x} {y} {x} {y + 2} Z" fill="#ffffff"/>')
    if role == "window":
        return (base + f'<rect x="{x + 5.3}" y="{y}" width="1.4" height="{CELL}" fill="{HOUSE["wall_dark"]}"/>'
                f'<rect x="{x}" y="{y + 5.3}" width="{CELL}" height="1.4" fill="{HOUSE["wall_dark"]}"/>')
    if role == "door" and cell[1] == 6:
        return base + f'<circle cx="{x + 3}" cy="{y + 5}" r="1.1" fill="{HOUSE["knob"]}"/>'
    if role == "chimney":
        return base + '<g fill="#cfd8dc" opacity=".8">' + "".join(
            f'<circle cx="{x + 6}" cy="{y}" r="{1.6 + k * .5}"><animate attributeName="cy" values="{y};{y - 14}" '
            f'dur="3s" begin="{k}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" '
            f'dur="3s" begin="{k}s" repeatCount="indefinite"/></circle>' for k in range(3)) + "</g>"
    return base


def snow(width, height, color, flakes=46):
    rnd = random.Random(2027)
    styles, dots = [], []
    for i in range(flakes):
        x = -16 + rnd.random() * width
        r = rnd.choice([1.2, 1.6, 2.0, 2.4])
        dur = rnd.uniform(6, 12)
        delay = -rnd.uniform(0, dur)
        styles.append(f"@keyframes f{i}{{to{{transform:translate({rnd.uniform(-14, 14):.1f}px,{height + 14}px)}}}}")
        dots.append(f'<circle cx="{x:.1f}" cy="-38" r="{r}" style="animation:f{i} {dur:.1f}s linear {delay:.1f}s infinite"/>')
    return f"<style>{''.join(styles)}</style><g fill=\"{color}\" opacity=\".85\">{''.join(dots)}</g>"


# ---------------------------------------------------------------- render
def render(grid, cols, mode):
    t = THEMES[mode]
    c0 = pick_house(grid)
    house = house_cells(c0)
    path, eat_step, gifts = plan(grid, cols, house)
    max_len = START_LEN + len(gifts)
    total = len(path) - 1 + max_len + 10          # walk + everyone gets inside + rest
    dur = total * DT
    width, height = cols * STEP + 32, ROWS * STEP + 56

    css = [keyframes("walk", path, total),
           f".seg{{animation:walk {dur:.2f}s linear infinite both}}"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-16 -40 {width} {height}" '
           f'width="{width}" height="{height}">', "<desc>Santa snake: eats gifts, grows, goes home.</desc>"]

    # empty cubes
    cubes = []
    for c in range(cols):
        for r in range(ROWS):
            if (c, r) in house or (c, r) not in grid:
                continue
            x, y = xy((c, r))
            cubes.append(f'<rect x="{x + PAD}" y="{y + PAD}" width="{CELL}" height="{CELL}" rx="2" '
                         f'fill="{t["empty"]}" stroke="{t["border"]}"/>')
    out.append(f"<g>{''.join(cubes)}</g>")

    # gifts vanish when the head reaches them
    for k, cell in enumerate(sorted(gifts, key=lambda g: eat_step[g])):
        p = 100 * eat_step[cell] / total
        css.append(f"@keyframes g{k}{{0%,{p:.3f}%{{opacity:1}}{p + .01:.3f}%,100%{{opacity:0}}}}")
        out.append(f'<g style="animation:g{k} {dur:.2f}s linear infinite">'
                   f'{gift(cell, t["levels"][grid[cell]], t)}</g>')

    # snake: tail first so the head is drawn on top
    grow_at = sorted(eat_step.values())
    for i in reversed(range(max_len)):
        delay = i * DT
        style = f"animation-delay:{delay:.2f}s"
        if i >= START_LEN:
            p = 100 * grow_at[i - START_LEN] / total
            css.append(f"@keyframes v{i}{{0%,{p:.3f}%{{opacity:0}}{p + .01:.3f}%,100%{{opacity:1}}}}")
            inner = f'<g style="animation:v{i} {dur:.2f}s linear infinite">{santa_body(i)}</g>'
        else:
            inner = santa_head() if i == 0 else santa_body(i)
        out.append(f'<g class="seg" style="{style}">{inner}</g>')

    # house on top hides whoever is inside
    hx, hy = xy((c0, 0))
    out.append(f'<rect x="{hx - 1}" y="{hy - 1}" width="{6 * STEP + 2}" height="{ROWS * STEP + 2}" fill="{t["bg"]}"/>')
    out.append("".join(house_cube(cell, role) for cell, role in house.items()))

    out.append(snow(width, height, t["snow"]))
    out.insert(2, f"<style>{''.join(css)}</style>")
    out.append("</svg>")
    return "\n".join(out), len(gifts), dur


if __name__ == "__main__":
    user, light_path, dark_path = sys.argv[1:4]
    grid, cols = fetch_grid(user)
    for mode, path in (("light", light_path), ("dark", dark_path)):
        svg, n, dur = render(grid, cols, mode)
        open(path, "w").write(svg)
        print(f"wrote {path}: {n} gifts, loop {dur:.1f}s")
