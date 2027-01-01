"""The parts of the city that are about its owner, not about single days.

- a Saigon street in front of the city, with the owner's home and projects
- rewards on the horizon for long contribution streaks
"""
import math
import os
import re

from iso import block, box, flat, on_left_wall, panel, poly, sign

# Every project gets its own shop: (name on the sign, sign color). Newest last.
PROJECTS = [("CICA", "#8ff0c4")]

FACADES = [("#c9a24f", "#8f7238"), ("#6f9c8c", "#4c7064"), ("#c98a78", "#8f5f52"), ("#8fa3c2", "#62728c"), ("#cfc3a4", "#948a70"), ("#a87f9a", "#76586c")]
SHIRTS = ["#e4574f", "#4fa3e4", "#f0c24a", "#e8e8e8", "#6fc28a", "#c98ae0"]
# One letter per lot: t houses, c cafe, b banh mi, p pho, H home, P project, m market, g trees, . open pavement,
# _ part of the lot to its right
STREET = "tb._H.P.ctb.P.ptgm.tc"

WHEEL_DAYS, TOWER_DAYS = 7, 30


def streaks(levels):
    """Return (best, current) runs of active days. An empty last day is still in progress."""
    best = run = 0
    days = [levels[key] > 0 for key in sorted(levels)]
    for active in days:
        run = run + 1 if active else 0
        best = max(best, run)
    if days and not days[-1]:
        days.pop()
    current = 0
    while days and days.pop():
        current += 1
    return best, current


# --- street life -----------------------------------------------------------


def motorbike(shirt, forward=True):
    """Rider on a motorbike at the origin, heading down right or up left."""
    nose, lamp = ((4.2, 0.4), "#fff0b8") if forward else ((4.2, 0.4), "#ff5a4f")
    return (
        '<circle cx="-3" cy="-1" r="1.5" fill="#0b0e13"/><circle cx="3" cy="2" r="1.5" fill="#0b0e13"/>'
        '<path d="M-3-2.2L3 .8" stroke="#aeb7c2" stroke-width="1.8"/>'
        f'<path d="M-.3-2v-4" stroke="{shirt}" stroke-width="3"/><circle cx="-.1" cy="-7.4" r="1.8" fill="#f1e4d0"/>'
        f'<circle cx="{nose[0]}" cy="{nose[1]}" r="1.1" fill="{lamp}"/>'
    )


def swarm(count, rng, forward=True):
    return "".join(
        f'<g transform="translate({2 * a + b:g} {a - b / 2:g})">{motorbike(rng.choice(SHIRTS), forward)}</g>'
        for a, b in ((i * 5.5 + rng.randint(-1, 1), rng.choice([-3, 0, 3])) for i in range(count))
    )


def bus():
    return (
        '<path d="M-15-12L7-1V7L-15-4z" fill="#2c8a57"/><path d="M-15-12L-9-15L13-4L7-1z" fill="#4fbf7f"/><path d="M7-1L13-4V4L7 7z" fill="#237047"/>'
        '<path d="M-13.500-9.500L5-.3V3L-13.500-6.200z" fill="#ffe3a0"/><path d="M8.200-.4L12-2.300V1L8.200 2.900z" fill="#cfe6f5"/>'
    )


def person(x, y, shirt):
    return f'<path d="M{x:g} {y:g}v-4" stroke="{shirt}" stroke-width="2.4"/><circle cx="{x:g}" cy="{y - 5.4:g}" r="1.5" fill="#f1d9bd"/>'


def stools(x, y, rng):
    """Low plastic stools with guests, on the pavement in front of a stall."""
    out = ""
    for i in range(3):
        sx, sy = x + i * 7, y + i * 3.5
        color = rng.choice(["#e4574f", "#4fa3e4"])
        out += f'<path d="M{sx - 1.6:g} {sy:g}v-2.500h3.200v2.500z" fill="{color}"/>'
        if rng.random() < 0.7:
            out += person(sx, sy - 2, rng.choice(SHIRTS))
    return out


def umbrella(x, y, colors):
    return (
        f'<path d="M{x:g} {y:g}v-22" stroke="#c9d0d8" stroke-width="1.2"/>'
        + poly([(x - 13, y - 17), (x, y - 11), (x, y - 25)], colors[0])
        + poly([(x + 13, y - 17), (x, y - 11), (x, y - 25)], colors[1])
    )


def tree(x, y):
    return (
        f'<path d="M{x - 1:g} {y:g}v-12h2v12z" fill="#4a3b32"/><circle cx="{x:g}" cy="{y - 15:g}" r="7" fill="#2f5a48"/>'
        f'<circle cx="{x + 2:g}" cy="{y - 17:g}" r="4" fill="#437a5f"/>'
    )


def tube_house(x, y, rng):
    """Narrow town house: shutter, balcony with plants, steel water tank."""
    walls = rng.choice(FACADES)
    height, width = rng.choice([24, 29, 34]), 11
    out = block(x, y, width, 17, height, walls, "#8d8478")
    shop = rng.random() < 0.5
    out += panel(x - 1.5, y - 0.8, -1, width - 3, 8, "#ffd48a" if shop else "#4d5560")
    for floor in range(1, height // 10):
        base = y - floor * 10 - 2
        out += panel(x - 3, base - 1.5, -1, 5, 6, rng.choice(["#ffd48a", "#ffc266", "#26303c"]))
        out += panel(x + 1, base + 1, -1, width + 1, 2, "#dcd6c8")
        out += f'<circle cx="{x - rng.randint(2, 9)}" cy="{base - 3:g}" r="1.8" fill="#4f9a68"/>'
        out += panel(x + 5, base - 2.5, 1, 4, 5, rng.choice(["#ffc266", "#26303c", "#26303c"]))
    tx, ty = x + 3, y - height - 6
    return out + f'<path d="M{tx - 3:g} {ty:g}v-6h6v6z" fill="#b9c3cd"/><ellipse cx="{tx:g}" cy="{ty - 6:g}" rx="3" ry="1.500" fill="#e3e9ee"/>'


def houses(x, y, rng):
    return tube_house(x - 12, y - 6, rng) + tube_house(x, y, rng)


def banh_mi(x, y, rng, signs):
    signs.append(sign(x - 18, y - 20.5, 30, 8.5, "BÁNH MÌ", "#c94b4b", "#fff4d6"))
    cart = block(x - 2, y - 5, 15, 7, 5, ("#c94b4b", "#8f3434"), "#e8e0cf") + block(x - 2, y - 10, 15, 7, 6, ("#ffe3a0", "#d9b566"), "#f4f0e6")
    return tree(x + 12, y - 8) + umbrella(x - 4, y - 9, ("#e0a63a", "#f6d37a")) + cart + person(x + 3, y + 1, rng.choice(SHIRTS))


def stall(x, y, text, colors, rng, signs):
    """Open-front food shop with an awning and stools outside."""
    out = block(x + 1, y - 4, 20, 13, 17, ("#8a7560", "#5f5142"), "#6d6255")
    out += panel(x, y - 5, -1, 18, 10, "#ffd48a")
    out += poly([(x - 20, y - 24), (x + 2, y - 13), (x - 2, y - 9), (x - 24, y - 20)], colors[0])
    signs.append(sign(x - 20, y - 24, 22, 9, text, colors[1], "#fff4d6"))
    return out + stools(x - 17, y - 5, rng)


def market(x, y):
    """Small take on the clock tower of Ben Thanh market."""
    wall, roof = ("#d9b566", "#a3854a"), "#a8503c"
    arches = "".join(panel(x - 2 - i * 5.5, y - 1 - i * 2.75, -1, 3.5, 7, "#3a2d20") for i in range(3) if i != 1)
    tower = block(x - 5, y - 6, 9, 9, 32, wall, roof)
    clock = on_left_wall(x - 9.5, y - 33, '<circle r="3.600" fill="#fff8e4"/><path d="M0-2.400V0H1.800" fill="none" stroke="#2b2b2b" stroke-width=".8"/>')
    gate = panel(x - 7, y - 7, -1, 5, 11, "#3a2d20")
    cap = poly([(x - 15, y - 42.5), (x - 5, y - 37.5), (x - 5, y - 52)], "#8a3f30") + poly([(x + 5, y - 42.5), (x - 5, y - 37.5), (x - 5, y - 52)], "#b9583f")
    return block(x, y, 20, 18, 13, wall, roof) + arches + tower + gate + clock + cap


def art(name):
    """Pixel art taken from the banner (assets/pixel-cozy-night.gif), one unit per pixel."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", name), encoding="utf-8") as f:
        return re.search(r"<svg[^>]*>(.*)</svg>", f.read(), re.S)[1]


def home(x, y, signs):
    """The owner's home: a cottage with a garden, a wooden name sign, a map pin and the cat."""
    plot, depth = 46, 21  # the garden takes the left half

    def at(s, t, z=0):
        """Screen position: s runs along the street, t away from it, z up."""
        return x - plot + s + t, y - plot / 2 + s / 2 - t / 2 - z

    def shape(fill, *points):
        return poly([at(*p) for p in points], fill)

    def dot(s, t, z, r, fill):
        cx, cy = at(s, t, z)
        return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{fill}"/>'

    # lawn, stepping stones, and a picket fence at the back and on the left
    out = shape("#3f6b47", (0, 0), (plot, 0), (plot, depth), (0, depth)) + shape("#4b7a51", (1, 1), (21, 1), (21, depth - 1), (1, depth - 1))
    out += "".join(shape("#b9ad98", (33, t), (37, t), (37, t + 1.4), (33, t + 1.4)) for t in (-0.3, 1.8))
    rails = [((s, depth), (s + 1.6, depth)) for s in range(0, 22, 3)] + [((0, t), (0, t + 1.6)) for t in range(depth - 2, -1, -3)]
    out += shape("#d8d2c4", (0, depth, 3), (22, depth, 3), (22, depth, 4), (0, depth, 4)) + shape("#d8d2c4", (0, 0, 3), (0, depth, 3), (0, depth, 4), (0, 0, 4))
    out += "".join(shape("#f4efe4", (*a, 0), (*b, 0), (*b, 5.5), (*a, 5.5)) for a, b in rails)
    out += tree(*at(5, 16))

    # walls with a gable facing the street
    a, b, front, wall, peak = 22, 45, 3.5, 17, 33
    mid = (a + b) / 2
    out += shape("#b8a07a", (b, front), (b, depth), (b, depth, wall), (b, front, wall))
    out += shape("#f2e2c4", (a, front), (b, front), (b, front, wall), (mid, front, peak), (a, front, wall))

    def opening(s, z, width, tall, fill, frame="#fff8ea"):
        return shape(frame, (s - 0.8, front, z - 0.8), (s + width + 0.8, front, z - 0.8), (s + width + 0.8, front, z + tall + 0.8), (s - 0.8, front, z + tall + 0.8)) + shape(
            fill, (s, front, z), (s + width, front, z), (s + width, front, z + tall), (s, front, z + tall)
        )

    out += opening(mid - 2.5, 0.8, 5, 10, "#3f7f86") + dot(mid + 1.3, front, 5, 0.6, "#ffd98f") + opening(mid - 1.3, 7, 2.6, 2.4, "#ffe3a0", "#3f7f86")
    for s in (a + 2, b - 6):
        out += opening(s, 5, 4, 6, "#ffd076")
        out += shape("#fff8ea", (s + 1.7, front, 5), (s + 2.3, front, 5), (s + 2.3, front, 11), (s + 1.7, front, 11))
        out += "".join(dot(s + i * 1.6 - 0.4, front, 3.8, 1, c) for i, c in enumerate(["#ff8fa3", "#5fae6b", "#ffd15c", "#ff8fa3"]))
    out += dot(mid, front, 22, 3.4, "#fff8ea") + dot(mid, front, 22, 2.5, "#ffd076")
    for t in (7, 14):
        out += shape("#d9c49c", (b, t - 0.7, 4.3), (b, t + 4.7, 4.3), (b, t + 4.7, 11.7), (b, t - 0.7, 11.7)) + shape("#ffbf63", (b, t, 5), (b, t + 4, 5), (b, t + 4, 11), (b, t, 11))

    # tiled roof with eaves, and a smoking chimney
    drop = (peak - wall) / (b - mid)
    eave, over = b + 2.5, front - 2.5
    low = wall - 2.5 * drop
    out += shape("#a5503f", (mid, over, peak + 1.5), (mid, depth + 1, peak + 1.5), (eave, depth + 1, low + 1.5), (eave, over, low + 1.5))
    for i in range(1, 5):
        s = mid + (eave - mid) * i / 5
        z = peak + 1.5 - (s - mid) * drop
        out += shape("#8c4133", (s, over, z), (s, depth + 1, z), (s + 0.4, depth + 1, z - 0.6), (s + 0.4, over, z - 0.6))
    for end, edge in ((a - 2.5, a), (eave, b)):
        out += shape("#7a3a2e", (mid, over, peak + 2), (end, over, low + 2), (end, over, low - 0.5), (mid, over, peak - 0.8))
    for i in range(7):
        s = a - 2.5 + (eave - a + 2.5) * i / 6
        out += dot(s, over, peak + 0.4 - abs(s - mid) * drop, 0.9, "#ffe9b8" if i % 2 else "#ffcf7a")
    cx, cy = at(mid + 4, 15, peak - 4)
    out += box(cx, cy, 3, 11, ("#8a5a48", "#b0755e"), "#4a332b")
    out += "".join(f'<circle class="s" cx="{cx:g}" cy="{cy - 14:g}" r="2" style="animation-delay:-{d}s"/>' for d in (0, 1.6, 3.2))

    # flowers by the wall, mailbox by the street, and the cat asleep on the lawn
    out += "".join(dot(a + 1 + i * 2, 1.5, 1, 1.3, c) for i, c in enumerate(["#5fae6b", "#ff8fa3", "#5fae6b", "#ffd15c"]))
    mx, my = at(43, 0.5)
    out += f'<path d="M{mx:g} {my:g}v-6" stroke="#6b4a3a" stroke-width="1.200"/>' + block(mx + 1, my - 5, 4, 2.5, 3.5, ("#d9534f", "#a63d3a"), "#e8807c")
    kx, ky = at(1.5, 3.5)
    out += f'<g transform="translate({kx:g} {ky - 4:g}) scale(.36)">{art("cat.svg")}</g><text class="z" x="{kx + 1:g}" y="{ky - 4:g}" font-size="7" fill="#e6edf5">z</text>'

    # wooden sign in the garden, drawn above the cables
    wx, wy = at(0.5, 7)
    board = (
        '<path d="M3 0V-12M16 0V-12" stroke="#5a3d2a" stroke-width="1.800"/><path d="M0-8V-24H19V-8z" fill="#5a3b28"/><path d="M1-9V-23H18V-9z" fill="#9a6a45"/>'
        '<g font-size="6.200" class="t" fill="#fff3d6"><text x="9.500" y="-17" textLength="14" lengthAdjust="spacingAndGlyphs">MEIN</text>'
        '<text x="9.500" y="-10.500" textLength="14" lengthAdjust="spacingAndGlyphs">HAUS</text></g>'
    )
    px, py = at(mid, depth / 2, peak + 5)
    pin = (
        f'<g transform="translate({px:g} {py:g})"><g class="p"><path d="M0 0C-3-7-9-10-9-17A9 9 0 0 1 9-17C9-10 3-7 0 0z" fill="#ff5d5d" stroke="#fff3df" stroke-width="1.200"/>'
        '<path d="M-5.500-17L0-22.500L5.500-17H4V-12.500H-4V-17z" fill="#fff3df"/><path d="M-1.200-12.500v-3h2.400v3z" fill="#ff5d5d"/></g></g>'
    )
    signs.append(on_left_wall(wx, wy, board) + pin)
    return out


def project(x, y, name, color):
    """A bright flagship store with the project's name in neon on the roof."""
    out = box(x, y, 19, 26, ("#e9eef0", "#a9b4ba"), "#cfd8dc")
    out += panel(x - 2, y - 2, -1, 15, 12, "#fff0cf") + panel(x + 2, y - 2, 1, 15, 12, "#ffe2b0")
    out += "".join(panel(x - 4 - i * 4, y - 5 - i * 2, -1, 2, 5, c) for i, c in enumerate([color, "#ff9fb0", "#8fc7e8"]))
    out += panel(x, y - 16, -1, 19, 2.5, color) + panel(x, y - 16, 1, 19, 2.5, color)
    return out + sign(x - 21, y - 38, 34, 14, name, "#0d1a1c", color, ' style="filter:drop-shadow(0 0 2px)"')


def street(n, at, rng):
    """Return (lots, signs). Signs go on top of the cables. at(week) is the front corner of a lot."""
    waiting, out, signs = list(PROJECTS), [], []
    for week in range(n):
        kind = STREET[week % len(STREET)]
        x, y = at(week)
        if kind == "P":
            if not waiting:
                kind = "t"
            else:
                out.append(project(x, y, *waiting.pop(0)))
                continue
        if kind == "_":
            continue
        if kind == "H":
            out.append(home(x, y, signs))
        elif kind == "t":
            out.append(houses(x, y, rng))
        elif kind == "b":
            out.append(banh_mi(x, y, rng, signs))
        elif kind == "c":
            out.append(stall(x, y, "CÀ PHÊ", ("#4f7a5a", "#5a3b28"), rng, signs))
        elif kind == "p":
            out.append(stall(x, y, "PHỞ", ("#c94b4b", "#a33a32"), rng, signs))
        elif kind == "m":
            out.append(market(x, y))
        elif kind == ".":
            bike = f'<g transform="translate({x - 15:g} {y - 9:g})">{motorbike(rng.choice(SHIRTS))}</g>'
            out.append(bike + person(x - 5, y - 2, rng.choice(SHIRTS)) + person(x - 1, y - 1, rng.choice(SHIRTS)))
        else:
            out.append(tree(x - 9, y - 7) + tree(x + 2, y - 3) + person(x - 3, y, rng.choice(SHIRTS)))
    return "".join(out), "".join(signs)


def power_lines(n, at):
    """Poles and a tangle of cables along the pavement."""
    poles, wires = [], []
    spots = [at(week) for week in range(0, n + 1, 3)]
    for i, (x, y) in enumerate(spots):
        poles.append(f'<path d="M{x:g} {y:g}v-27M{x - 4:g} {y - 27:g}l8 4" stroke="#7b8591" stroke-width="1.500" fill="none"/>')
        if i:
            px, py = spots[i - 1]
            for lift, sag in ((27, 4), (26, 7), (24, 5)):
                wires.append(f"M{px:g} {py - lift:g}Q{(px + x) / 2:g} {(py + y) / 2 - lift + sag:g} {x:g} {y - lift:g}")
    return "".join(poles) + f'<path d="{"".join(wires)}" fill="none" stroke="#07090d" stroke-width=".7" opacity=".7"/>'


# --- streak rewards --------------------------------------------------------


def wheel(x, y):
    """Ferris wheel, unlocked by a one-week streak."""
    r, colors = 50, ["#ff5d73", "#ffb13d", "#7de07a", "#3fd6e0", "#8f9dff", "#f78fd0"]
    spots = [(r * math.cos(i * math.pi / 6), r * math.sin(i * math.pi / 6)) for i in range(12)]
    spokes = "".join(f"M0 0L{a:.1f} {b:.1f}" for a, b in spots)
    cabins = "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.500" fill="{colors[i % 6]}"/>' for i, (a, b) in enumerate(spots))
    return (
        f'<g transform="translate({x} {y})"><path d="M-26 150L0 0L26 150" fill="none" stroke="#5d6b7c" stroke-width="3"/>'
        f'<g class="f"><path d="{spokes}" stroke="#4a5869"/><circle r="{r}" fill="none" stroke="#8b9bb0" stroke-width="2"/>'
        f'<circle r="{r - 8}" fill="none" stroke="#4a5869"/>{cabins}</g><circle r="5" fill="#ffd48a"/></g>'
    )


def tower(x, ground, best):
    """Landmark tower that grows with the best streak and is finished after 30 days."""
    tubes = [(-21, 9, 130), (-13, 9, 185), (12, 9, 150), (-5, 9, 262), (4, 9, 222)]  # left edge, width, height
    full = max(height for _, _, height in tubes)
    built = min(1, best / TOWER_DAYS) * full
    plan = "".join(f"M{x + a} {ground}V{ground - h}h{w}V{ground}" for a, w, h in tubes)
    out = [f'<path d="{plan}" fill="none" stroke="#7f93aa" stroke-dasharray="2 3" opacity=".45"/>']
    for i, (a, w, h) in enumerate(tubes):
        h = min(h, built)
        out.append(f'<path d="M{x + a} {ground}V{ground - h:g}h{w}V{ground}z" fill="{["#2b3d52", "#33485f", "#26374a", "#3d5670", "#2f4359"][i]}"/>')
        rows = "".join(f"M{x + a + 2} {ground - k:g}h{w - 4}" for k in range(8, int(h) - 2, 7))
        out.append(f'<path d="{rows}" stroke="#ffd48a" stroke-width="2.500" stroke-dasharray="2 1.500 1 2" opacity=".8"/>')
    top = ground - built
    if best >= TOWER_DAYS:
        out.append(f'<path d="M{x - 0.5} {top:g}v-34" stroke="#d5dde6" stroke-width="2"/><circle class="b" cx="{x - 0.5}" cy="{top - 35:g}" r="2.500" fill="#ff5d5d"/>')
    else:
        out.append(
            f'<path d="M{x - 10} {top:g}v-34M{x - 32} {top - 28:g}H{x + 14}M{x - 32} {top - 28:g}L{x - 10} {top - 34:g}L{x + 14} {top - 28:g}M{x - 27} {top - 28:g}v14" fill="none" stroke="#f0b13c" stroke-width="1.600"/>'
            f'<path d="M{x + 9} {top - 28:g}h6v5h-6z" fill="#8a94a0"/>'
            f'<text x="{x}" y="{ground + 14}" class="l" text-anchor="middle">streak {best}/{TOWER_DAYS}</text>'
        )
    return "".join(out)


def rewards(best, ground):
    return (wheel(650, 172) if best >= WHEEL_DAYS else "") + tower(838, ground, best)
