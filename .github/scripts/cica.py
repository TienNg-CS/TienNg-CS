"""Flagship store of the Cica project, built after the project's banner. 3 lots.

The cream wall carries the logo, the side is a wall of tropical leaves,
and the mascot stands on the roof next to the routine score.
The mascot and the mark are the original pictures of the project (github.com/TienNg-CS/Cica).
"""
import random

from iso import art, picture

CREAM, DEEP, LIT = "#f6f5ec", "#12372a", "#ffe9b8"
FRAMES, CELL, TALL = 31, 108, 150  # cica-twirl.webp: one row of frames, first the standing one, then a full turn
GREENS = ["#1d5b3c", "#2a7a4d", "#3b9a5c", "#57b268", "#174a33"]


def leaves(width, low, high, seed):
    """A wall of tropical leaves, from height low to high."""
    rng = random.Random(seed)
    out = f'<path d="M0{-low:g}V{-high:g}H{width:g}V{-low:g}z" fill="#0f3324"/>'
    row = high + 1
    while row > low + 1:
        x = 2
        while x < width - 1.5:
            size, turn = rng.uniform(0.75, 1.15), rng.randint(-50, 50)
            out += (
                f'<g transform="translate({x + rng.uniform(-1, 1):.1f} {-row + rng.uniform(-1, 1):.1f}) rotate({turn}) scale({size:.2f})">'
                f'<path d="M0-1Q5 1.500 0 8Q-5 1.500 0-1z" fill="{rng.choice(GREENS)}"/><path d="M0 0v6.500" stroke="#8fd68c" stroke-width=".4" opacity=".7"/></g>'
            )
            x += 4.2
        row -= 4
    return out


def mascot(x, y, height):
    """Cica standing with her feet at (x, y). Every few seconds she twirls once."""
    k = height / TALL
    return (
        f'<style>.k{{animation:k 9s infinite}}@keyframes k{{0%,72%{{transform:none;animation-timing-function:steps({FRAMES},end)}}to{{transform:translateX({-CELL * FRAMES}px)}}}}</style>'
        f'<svg x="{x - 51 * k:g}" y="{y - 145 * k:g}" width="{CELL * k:g}" height="{height:g}" viewBox="0 0 {CELL} {TALL}">'
        f'<image class="k" width="{CELL * FRAMES}" height="{TALL}" href="{picture("cica-twirl.webp")}"/></svg>'
    )


def planter(p, s, t):
    x, y = p.pos(s, t)
    fronds = "".join(f'<path transform="rotate({a})" d="M0 0Q3.200-6 0-12Q-3.200-6 0 0z" fill="{c}"/>' for a, c in ((-58, "#237048"), (58, "#237048"), (-28, "#3b9a5c"), (28, "#2f8a54"), (0, "#57b268")))
    return f'<g transform="translate({x:g} {y:g}) scale(.68)"><g transform="translate(0 -5)">{fronds}</g><path d="M-4-6H4L3 0Q0 1.500-3 0z" fill="#f2f0e6"/><path d="M0-6H4L3 0Q1.500 .8 0 .8z" fill="#cfd2c6"/></g>'


def shopfront(width):
    """Lit glass with shelves of skincare bottles and a door in the middle."""
    out = f'<path d="M0 0V-16H{width:g}V0z" fill="{LIT}"/>'
    bottles = ["#4cae7c", "#fff", "#c9a84c", "#9ed8b8", "#f4b6b0", "#2f6b50"]
    door = width / 2
    for shelf, y in enumerate((-3, -8.5)):
        for i in range(int(width / 3.1)):
            x = 2 + i * 3.1
            if abs(x + 1 - door) < 7:
                continue
            tall = 3.4 if (i + shelf) % 3 else 2.4
            out += f'<path d="M{x:g} {y:g}v{-tall:g}h.5v-.8h.9v.8h.5v{tall:g}z" fill="{bottles[(i * 2 + shelf) % 6]}"/>'
        out += f'<path d="M1 {y + .4:g}H{door - 6:g}M{door + 6:g} {y + .4:g}H{width - 1:g}" stroke="#b98d52" stroke-width=".8"/>'
    out += f'<path d="M{door - 5:g} 0V-13H{door + 5:g}V0z" fill="#fff8e2" stroke="{DEEP}" stroke-width="1"/><path d="M{door:g} 0V-13M{door - 1.4:g}-5v-3M{door + 1.4:g}-5v-3" stroke="{DEEP}" stroke-width=".8"/>'
    return out + "".join(f'<path d="M{x:g} 0V-16" stroke="{DEEP}" stroke-width=".9"/>' for x in (0.4, door / 2 - 2, width - door / 2 + 2, width - 0.4))


def cica(p):
    s0, s1, t0, t1, mid, top = 0.18, 2.72, 0.62, 2.1, 17, 46
    width, depth = (s1 - s0) * 24, (t1 - t0) * 24
    # plaza with paving joints and the light falling out of the shop
    out = p.floor(0.04, 2.96, 0, 2.5, "#7d8580")
    for i in range(1, 6):
        (x1, y1), (x2, y2) = p.pos(i * 0.5, 0), p.pos(i * 0.5, t0)
        out += f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="#6b736f" stroke-width=".8"/>'
    out += p.shape('#ffe2a0" opacity=".3', (s0, t0, 0), (s1, t0, 0), (s1 - 0.15, 0.12, 0), (s0 + 0.15, 0.12, 0))
    out += p.tree(0.3, 2.35) + p.tree(1.1, 2.4)
    # walls
    out += p.side(s1, t0, t1, 0, top, "#0f3324") + p.on_side(s1, t0, 0, leaves(depth, 0, top, 7))
    out += p.on_side(s1, t0, 0, f'<path d="M5 0V-14H{depth - 5:g}V0z" fill="{DEEP}"/><path d="M6.200 0V-13H{depth - 6.2:g}V0z" fill="#ffdc9a"/><path d="M{depth / 2:g} 0V-13" stroke="{DEEP}"/>')
    out += p.front(s0, s1, t0, 0, top, CREAM) + p.on_front(s0, t0, 0, shopfront(width))
    out += p.on_front(s0, t0, 0, f'<image x="3" y="-43.500" width="20" height="20" href="{picture("cica-mark.webp")}"/><g transform="translate(25.300 -28) scale(.84)">{art("cica-wordmark.svg")}</g>')
    # the three feature tags of the banner
    out += p.on_front(s0, t0, 0, "".join(f'<path d="M{x:g}-20.800h{w}" stroke="#b9dcc8" stroke-width="2.600" stroke-linecap="round"/>' for x, w in ((6, 12), (24, 14), (44, 11))))
    # canopy with a warm strip of light below it
    c0 = t0 - 0.2
    out += p.front(s0, s1, t0 - 0.01, mid - 2.4, mid - 1, "#fff4cf") + p.solid(s0 - 0.05, s1 + 0.05, c0, t0, mid - 1, mid + 1.2, ("#2f7a57", "#1a4a35", "#4cae7c"))
    # roof terrace
    out += p.floor(s0, s1, t0, t1, "#dfe3d6", top) + p.floor(s0 + 0.12, s1 - 0.12, t0 + 0.12, t1 - 0.12, "#3f7d55", top)
    for s, t in ((0.45, 1.85), (0.9, 1.9), (1.4, 1.85), (2.5, 1.85), (0.4, 1.2)):
        x, y = p.pos(s, t, top)
        out += f'<circle cx="{x:g}" cy="{y - 3:g}" r="4.500" fill="#2a7a4d"/><circle cx="{x + 1.2:g}" cy="{y - 4.2:g}" r="2.600" fill="#57b268"/>'
    # mascot on its round stage, and the floating score card
    x, y = p.pos(2.2, 1.3, top)
    out += f'<ellipse cx="{x:g}" cy="{y:g}" rx="15" ry="7.500" fill="#2f7a57"/><ellipse cx="{x:g}" cy="{y - 2.5:g}" rx="15" ry="7.500" fill="{CREAM}"/><ellipse cx="{x:g}" cy="{y - 2.5:g}" rx="11.500" ry="5.500" fill="#ffe9a8"/>'
    out += mascot(x, y - 1.5, 66)
    x, y = p.pos(1.12, 1.12, top)
    out += f'<ellipse cx="{x + 1:g}" cy="{y + 2.5:g}" rx="9" ry="3" fill="#1d4a33" opacity=".5"/><g transform="translate({x - 18.5:g} {y - 20.5:g}) scale(.76)"><g class="p">{art("cica-score.svg")}</g></g>'
    return out + planter(p, 0.25, 0.3) + planter(p, 1.14, 0.3) + planter(p, 1.76, 0.3) + planter(p, 2.68, 0.3)
