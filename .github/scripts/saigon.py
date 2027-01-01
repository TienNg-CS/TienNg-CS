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
    """The owner's home: a modern townhouse with balconies, the cat on the terrace and a map label above."""
    wide, depth, ground, storey, floors = 34, 20, 17, 16, 3
    top = ground + storey * floors
    white, shade, dark, warm = "#e9ecef", "#a9b1bb", "#2a3039", "#ffd48a"

    def at(s, t, z=0):
        """Screen position: s runs along the street, t away from it, z up."""
        return x - 2 - wide + s + t, y - wide / 2 + s / 2 - t / 2 - z

    def shape(fill, *points, extra=""):
        return poly([at(*p) for p in points], fill).replace("/>", f"{extra}/>")

    def front(s, z, width, tall, fill, t=0, extra=""):
        return shape(fill, (s, t, z), (s + width, t, z), (s + width, t, z + tall), (s, t, z + tall), extra=extra)

    def side(t, z, width, tall, fill, s=wide, extra=""):
        return shape(fill, (s, t, z), (s, t + width, z), (s, t + width, z + tall), (s, t, z + tall), extra=extra)

    def solid(s, t, z, width, deep, tall, faces):
        """A box: front, side and top colours."""
        lid = shape(faces[2], (s, t, z + tall), (s + width, t, z + tall), (s + width, t + deep, z + tall), (s, t + deep, z + tall))
        return front(s, z, width, tall, faces[0], t) + side(t, z, deep, tall, faces[1], s + width) + lid

    def leaf(s, t, z, r, fill):
        cx, cy = at(s, t, z)
        return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{fill}"/>'

    greens = ("#3f8a5c", "#5faa72", "#2f6e4a")
    out = tree(*at(-8, 5)) + solid(0, 0, 0, wide, depth, top, (white, shade, "#6d747e"))
    # charcoal stair tower with a tall slit window, on the right of the front
    out += front(25, 0, 9, top, "#3a424d") + side(0, 0, 5, top, "#262c35")
    out += front(28, ground + 3, 3, top - ground - 7, warm) + "".join(front(28, ground + 3 + i * 8, 3, 0.8, "#3a424d") for i in range(1, 5))

    # ground floor: roller gate for the motorbikes, front door, lamp
    out += front(2, 0, 20, 13, dark) + front(3, 0, 18, 12, "#8d97a3") + "".join(front(3, i * 2, 18, 0.5, "#6f7985") for i in range(1, 6))
    out += front(26.5, 0, 6, 12, "#8a5a3a") + front(27.5, 7, 4, 3.5, warm) + front(26.5, 12.8, 6, 0.9, "#ffe9b8")

    # balconies: sliding doors with curtains, a slab, plants and a glass rail
    for n in range(floors):
        z = ground + n * storey
        out += front(2, z + 1, 21, 12.5, dark)
        out += front(3, z + 1, 9, 11.5, warm) + front(13, z + 1, 9, 11.5, "#ffc266" if n != 1 else "#33414f")
        out += front(3, z + 1, 2.5, 11.5, "#fff1d6") + front(19.5, z + 1, 2.5, 11.5, "#fff1d6" if n != 1 else "#4a5a6a")
        out += solid(0, -5, z - 1.5, 25, 5, 1.8, ("#f7f8fa", "#b9c0c9", "#c9ced6"))
        out += "".join(leaf(3 + i * 2.6 + n * 4, -3.5, z + 2.5 + i % 2, 1.9, greens[(i + n) % 3]) for i in range(4))
        glass = ' fill-opacity=".3"'
        out += front(0, z + 0.3, 25, 5.5, "#bfe3f5", -5, glass) + side(-5, z + 0.3, 5, 5.5, "#8fb9cf", 25, glass)
        out += front(0, z + 5.6, 25, 0.8, "#dfe5ea", -5) + side(-5, z + 5.6, 5, 0.8, "#98a3ae", 25)
    # vines hanging from the top balcony
    out += "".join(leaf(1.5 + i % 3 * 1.6, -5, ground + 2 * storey - 1 - i * 1.5, 1.4, greens[i % 3]) for i in range(7))

    # side wall: windows and air conditioners
    for n in range(floors + 1):
        z = 4 if n == 0 else ground + (n - 1) * storey + 3
        out += side(7.3, z - 0.7, 5.4, 9.4, dark) + side(8, z, 4, 8, "#ffbf63" if n % 2 else "#33414f")
        if n:
            out += side(14.5, z + 1, 4, 3.2, "#d5dae0") + side(15.2, z + 1.6, 1.8, 2, "#7d8792")

    # terrace: stair room, water tank, plants, parapet, string lights, the cat
    out += solid(20, 11, top, 13, 8, 10, ("#dfe3e8", "#9aa3ad", "#565d67")) + front(22, top, 4, 7.5, warm, 11)
    out += "".join(leaf(2 + i * 2.7, 17, top + 3 + i % 2 * 1.5, 2.6, greens[i % 3]) for i in range(6))
    kx, ky = at(5, 5, top)
    out += f'<g transform="translate({kx:g} {ky - 7.5:g}) scale(.36)">{art("cat.svg")}</g><text class="z" x="{kx + 1:g}" y="{ky - 8:g}" font-size="7" fill="#e6edf5">z</text>'
    out += front(0, top, wide, 2.6, "#f7f8fa") + side(0, top, depth, 2.6, "#bcc4cd")
    a, b = at(0.5, 0, top + 2), at(wide - 0.5, 0, top + 2)
    out += f'<path d="M{a[0]:g} {a[1]:g}v-9M{b[0]:g} {b[1]:g}v-9" stroke="#aab3bd" stroke-width=".9"/>'
    out += f'<path d="M{a[0]:g} {a[1] - 9:g}Q{(a[0] + b[0]) / 2:g} {(a[1] + b[1]) / 2 - 2:g} {b[0]:g} {b[1] - 9:g}" fill="none" stroke="#4a525c" stroke-width=".6"/>'
    for i in range(1, 9):
        k = i / 9
        px, py = a[0] + (b[0] - a[0]) * k, a[1] - 9 + (b[1] - a[1]) * k + 14 * k * (1 - k)
        out += f'<circle cx="{px:g}" cy="{py:g}" r="1.100" fill="{"#ffe9b8" if i % 2 else "#ffcf7a"}"/>'

    # map label floating over the roof, in the style of a maps app
    lx, ly = at(wide / 2, depth / 2, top + 15)
    signs.append(
        f'<g transform="translate({lx:g} {ly:g})"><g class="p"><path d="M0 0L-5-7H-32Q-38-7-38-13V-16Q-38-22-32-22H32Q38-22 38-16V-13Q38-7 32-7H5z" fill="#ff5d5d" stroke="#fff3df" stroke-width="1.200"/>'
        '<path d="M-33.500-14.500L-28-20L-22.500-14.500H-24V-9.500H-32V-14.500z" fill="#fff3df"/><path d="M-29.200-9.500v-3h2.400v3z" fill="#ff5d5d"/>'
        '<text x="7" y="-11.200" font-size="9" textLength="52" lengthAdjust="spacingAndGlyphs" class="t" fill="#fffaf0">MEIN HAUS</text></g></g>'
    )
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
