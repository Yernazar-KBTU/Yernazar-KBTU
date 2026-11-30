"""Give the Platane/snk snake a New Year look: Santa hat, eyes, falling snow, garland colours.

Usage: python scripts/new_year_snake.py <snk.svg> <out.svg> <light|dark>
"""
import random
import re
import sys

PALETTES = {
    # --cs snake, --ce/--c0 empty cell, --c1..--c4 contribution levels (garland lights)
    "light": {"--cb": "#1b1f230a", "--cs": "#000000", "--ce": "#eef3f8", "--c0": "#eef3f8",
              "--c1": "#ffd166", "--c2": "#f4845f", "--c3": "#e63946", "--c4": "#1b7f3b"},
    "dark": {"--cb": "#ffffff0d", "--cs": "#000000", "--ce": "#161b22", "--c0": "#161b22",
             "--c1": "#ffd166", "--c2": "#f4845f", "--c3": "#e63946", "--c4": "#2ea043"},
}
SNOW = {"light": "#9cc3e6", "dark": "#ffffff"}


def recolor(svg, palette):
    def repl(m):
        return f"{m.group(1)}:{palette[m.group(1)]}" if m.group(1) in palette else m.group(0)
    return re.sub(r"(--c[a-z0-9]+):([^;}]+)", repl, svg, count=0)


def snow(view_x, view_y, width, height, color, flakes=42):
    rnd = random.Random(2027)
    parts = [f'<g fill="{color}" opacity="0.85">']
    for i in range(flakes):
        x = view_x + rnd.random() * width
        r = rnd.choice([1.2, 1.6, 2.0, 2.4])
        dur = rnd.uniform(6, 12)
        delay = -rnd.uniform(0, dur)
        drift = rnd.uniform(-14, 14)
        parts.append(
            f'<circle cx="{x:.1f}" cy="{view_y - 6}" r="{r}" '
            f'style="animation:fall{i} {dur:.1f}s linear {delay:.1f}s infinite"/>'
        )
        parts.append(
            f"<style>@keyframes fall{i}{{from{{transform:translate(0,0)}}"
            f"to{{transform:translate({drift:.1f}px,{height + 12}px)}}}}</style>"
        )
    parts.append("</g>")
    return "".join(parts)


def hat_group(head_animation_css):
    # Drawn in head-cell coordinates (the head is a ~16x16 cell at the origin).
    return (
        f'<g style="{head_animation_css}">'
        # eyes
        '<circle cx="5.5" cy="8.5" r="1.6" fill="#fff"/><circle cx="10.5" cy="8.5" r="1.6" fill="#fff"/>'
        '<circle cx="5.9" cy="8.8" r="0.8" fill="#000"/><circle cx="10.9" cy="8.8" r="0.8" fill="#000"/>'
        # Santa hat: red cone flopping to the right, white brim and pompom
        '<path d="M2.5 3.2 C4 -4 9 -9.5 17 -7.5 C13.5 -5.5 13 -1 13.5 3.2 Z" fill="#e63946"/>'
        '<path d="M8 -6.8 C10.5 -8.6 13.8 -8.8 17 -7.5" stroke="#b71c1c" stroke-width="0.9" fill="none" opacity=".6"/>'
        '<rect x="1.2" y="1.6" width="13.6" height="3.6" rx="1.8" fill="#ffffff" stroke="#d9dee4" stroke-width=".5"/>'
        '<circle cx="17.2" cy="-7.4" r="2.4" fill="#ffffff" stroke="#d9dee4" stroke-width=".5"/>'
        "</g>"
    )


def main(src, dst, mode):
    svg = open(src).read()
    svg = recolor(svg, PALETTES[mode])
    if mode == "dark":
        # keep the black snake readable on the dark page
        svg = svg.replace("</style>", ".s{stroke:#8b949e;stroke-width:1px}</style>", 1)

    vx, vy, vw, vh = (float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split())
    duration = re.search(r"\.s\{[^}]*?(\d+)ms", svg).group(1)
    head_css = f"animation:s0 {duration}ms linear infinite;transform:translate(0px,-16px)"

    extra = snow(vx, vy, vw, vh, SNOW[mode]) + hat_group(head_css)
    svg = svg.replace("</svg>", extra + "</svg>")
    open(dst, "w").write(svg)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
