"""Give the Platane/snk snake a New Year look.

- contribution cubes keep their normal GitHub colours, but are wrapped like gifts
  (ribbon + bow) that vanish together with the cube when the snake eats it
- the snake is snowy: white-to-ice gradient, frosty outline, soft glow, Santa hat
- snow falls over the whole graph

Usage: python scripts/new_year_snake.py <snk.svg> <out.svg> <light|dark>
"""
import random
import re
import sys

CELL = 12
RIBBON = {"light": ("#d62839", "#ff6b6b"), "dark": ("#e5383b", "#ff8787")}
SNOW = {"light": "#9cc3e6", "dark": "#ffffff"}
FROST = {"light": "#8ec5ff", "dark": "#cfe8ff"}


def gifts(svg, mode):
    ribbon, shine = RIBBON[mode]
    # When each cube gets eaten: "@keyframes c4{49.1%{...}49.12%,100%{fill:var(--ce)}}"
    eaten = {
        m.group(1): (m.group(2), m.group(3))
        for m in re.finditer(r"@keyframes c([0-9a-z]+)\{([\d.]+)%\{[^}]*\}([\d.]+)%,100%", svg)
    }
    duration = re.search(r"\.c\{[^}]*?(\d+)ms", svg).group(1)
    styles, shapes = [], []
    for m in re.finditer(r'<rect class="c c([0-9a-z]+)" x="([\d.]+)" y="([\d.]+)"', svg):
        idx, x, y = m.group(1), float(m.group(2)), float(m.group(3))
        if idx not in eaten:
            continue
        before, after = eaten[idx]
        styles.append(f"@keyframes g{idx}{{0%,{before}%{{opacity:1}}{after}%,100%{{opacity:0}}}}")
        cx, cy = x + CELL / 2, y + CELL / 2
        shapes.append(
            f'<g style="animation:g{idx} {duration}ms linear infinite">'
            # ribbon cross
            f'<rect x="{cx - 1.1:.1f}" y="{y:.1f}" width="2.2" height="{CELL}" fill="{ribbon}"/>'
            f'<rect x="{x:.1f}" y="{cy - 1.1:.1f}" width="{CELL}" height="2.2" fill="{ribbon}"/>'
            # bow: two loops and a knot on top of the box
            f'<ellipse cx="{cx - 2.3:.1f}" cy="{y + 0.6:.1f}" rx="2.3" ry="1.5" fill="none" stroke="{ribbon}" stroke-width="1.2"/>'
            f'<ellipse cx="{cx + 2.3:.1f}" cy="{y + 0.6:.1f}" rx="2.3" ry="1.5" fill="none" stroke="{ribbon}" stroke-width="1.2"/>'
            f'<circle cx="{cx:.1f}" cy="{y + 0.8:.1f}" r="1.3" fill="{shine}"/>'
            "</g>"
        )
    return f"<style>{''.join(styles)}</style><g>{''.join(shapes)}</g>"


def snow(view_x, view_y, width, height, color, flakes=42):
    rnd = random.Random(2027)
    styles, dots = [], []
    for i in range(flakes):
        x = view_x + rnd.random() * width
        r = rnd.choice([1.2, 1.6, 2.0, 2.4])
        dur = rnd.uniform(6, 12)
        delay = -rnd.uniform(0, dur)
        drift = rnd.uniform(-14, 14)
        dots.append(
            f'<circle cx="{x:.1f}" cy="{view_y - 6}" r="{r}" '
            f'style="animation:fall{i} {dur:.1f}s linear {delay:.1f}s infinite"/>'
        )
        styles.append(
            f"@keyframes fall{i}{{from{{transform:translate(0,0)}}"
            f"to{{transform:translate({drift:.1f}px,{height + 12}px)}}}}"
        )
    return f"<style>{''.join(styles)}</style><g fill=\"{color}\" opacity=\"0.85\">{''.join(dots)}</g>"


def snowy_snake(svg, mode):
    frost = FROST[mode]
    defs = (
        "<defs>"
        '<linearGradient id="snowbody" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d6ecff"/>'
        "</linearGradient>"
        '<filter id="frostglow" x="-50%" y="-50%" width="200%" height="200%">'
        f'<feDropShadow dx="0" dy="0" stdDeviation="1.6" flood-color="{frost}" flood-opacity="0.9"/>'
        "</filter>"
        "</defs>"
    )
    style = (
        f".s{{fill:url(#snowbody);stroke:{frost};stroke-width:1px;filter:url(#frostglow)}}"
    )
    svg = svg.replace("</style>", style + "</style>" + defs, 1)
    return svg


def hat_and_face(head_animation_css):
    # Drawn in head-cell coordinates (the head is a ~16x16 cell at the origin).
    return (
        f'<g style="{head_animation_css}">'
        # eyes and rosy cheeks on the snowy head
        '<circle cx="5.5" cy="8.6" r="1.3" fill="#1d3557"/><circle cx="10.5" cy="8.6" r="1.3" fill="#1d3557"/>'
        '<circle cx="5.9" cy="8.2" r="0.45" fill="#fff"/><circle cx="10.9" cy="8.2" r="0.45" fill="#fff"/>'
        '<circle cx="3.6" cy="11" r="1.1" fill="#ffadad" opacity=".8"/><circle cx="12.4" cy="11" r="1.1" fill="#ffadad" opacity=".8"/>'
        # Santa hat
        '<path d="M2.5 3.2 C4 -4 9 -9.5 17 -7.5 C13.5 -5.5 13 -1 13.5 3.2 Z" fill="#e63946"/>'
        '<path d="M8 -6.8 C10.5 -8.6 13.8 -8.8 17 -7.5" stroke="#b71c1c" stroke-width="0.9" fill="none" opacity=".6"/>'
        '<rect x="1.2" y="1.6" width="13.6" height="3.6" rx="1.8" fill="#ffffff" stroke="#d9dee4" stroke-width=".5"/>'
        '<circle cx="17.2" cy="-7.4" r="2.4" fill="#ffffff" stroke="#d9dee4" stroke-width=".5"/>'
        "</g>"
    )


def main(src, dst, mode):
    svg = open(src).read()
    vx, vy, vw, vh = (float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split())
    duration = re.search(r"\.s\{[^}]*?(\d+)ms", svg).group(1)
    head_css = f"animation:s0 {duration}ms linear infinite;transform:translate(0px,-16px)"

    gift_layer = gifts(svg, mode)
    svg = snowy_snake(svg, mode)
    # gifts sit right after the cubes (under the snake); snow and the hat go on top
    first_snake = svg.index('<rect class="s s0"')
    svg = svg[:first_snake] + gift_layer + svg[first_snake:]
    svg = svg.replace("</svg>", snow(vx, vy, vw, vh, SNOW[mode]) + hat_and_face(head_css) + "</svg>")
    open(dst, "w").write(svg)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
