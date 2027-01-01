"""The parts of the city that are about its owner, not about single days.

- a Saigon street in front of the city, with the owner's home and projects
- rewards on the horizon for long contribution streaks
"""
import math

from iso import block, box, flat, on_left_wall, panel, poly, sign

# Every project gets its own shop: (name on the sign, sign color). Newest last.
PROJECTS = [("CICA", "#8ff0c4")]

FACADES = [("#c9a24f", "#8f7238"), ("#6f9c8c", "#4c7064"), ("#c98a78", "#8f5f52"), ("#8fa3c2", "#62728c"), ("#cfc3a4", "#948a70"), ("#a87f9a", "#76586c")]
SHIRTS = ["#e4574f", "#4fa3e4", "#f0c24a", "#e8e8e8", "#6fc28a", "#c98ae0"]
# One letter per lot: t houses, c cafe, b banh mi, p pho, H home, P project, m market, g trees, . open pavement
STREET = "tb.H.P.tctb.P.ptgm.tc"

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


# Seen from the side at twice the final size; the floor is y = 0
ROOM = (
    '<path d="M-2 2V-42H46V2z" fill="#4a3428"/><path d="M0 0V-40H44V0z" fill="#e8b56c"/><path d="M0 0V-6H44V0z" fill="#c98f52"/>'
    # shelf with books and a plant
    '<path d="M1-31H19V-29.500H1z" fill="#7a5238"/><path d="M2-31v-6h2v6zM7-31v-5.500h2v5.500z" fill="#a8483f"/><path d="M4.500-31v-7h2v7z" fill="#3f6b78"/>'
    '<circle cx="15" cy="-34" r="3" fill="#4f9a68"/><path d="M13-31v-2.500h4v2.500z" fill="#d9c9ad"/>'
    # desk, monitor, mug
    '<path d="M3-20L6.500-25L9-24.500V-13.500L6-12.500z" fill="#232a35"/><path d="M9-24.500L20-27.500V-16L9-13.500z" fill="#bfeaff" opacity=".4"/><path d="M8.300-24.300h1.200v10.800h-1.200z" fill="#9fe3ff"/>'
    '<path d="M0-11H24V-8.500H0z" fill="#7a5238"/><path d="M2-8.500h2V0H2zM20-8.500h2V0h-2z" fill="#5f3f2b"/><path d="M12.500-12h7v1h-7z" fill="#2b323d"/><path d="M1-14h2.500v3H1z" fill="#f4efe4"/>'
    # chair, legs, sweater
    '<path d="M38.500-19h2.500V0h-2.500zM26-4h15v2.500H26z" fill="#6b4630"/><path d="M36-7H24Q21-7 21-4V0h4.500V-2.500H36z" fill="#2c313b"/>'
    '<path d="M25.500-5L25-12Q25-18.500 31.500-19.500H35Q41-18.500 41-11L40.500-5z" fill="#f3ead8"/><path d="M36-17Q38-11 37.500-5" fill="none" stroke="#d5c8ae" stroke-width="1"/>'
    '<path d="M31-14.500L26-9.300L18.500-12.300" fill="none" stroke="#dccfb6" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="16.800" cy="-12.900" r="2" fill="#dba983"/>'
    # neck and face: straight nose, square jaw, short beard
    '<path d="M28-23.500h6.500v5.500H28z" fill="#c48f69"/><path d="M24.500-34.500V-30L22.600-26.800H24.300V-22L25.500-20.300H30L34-23.500V-34.500z" fill="#dba983"/>'
    '<path d="M24.300-23.800L26.500-24.300L29.500-27H31V-22.500L29.800-20.300H25.500L24.300-22z" fill="#6b4a38" opacity=".75"/>'
    '<path d="M24.500-31.300h3.600" stroke="#1d1513" stroke-width="1.500"/><path d="M25.600-29.800v1.300" stroke="#1d1513" stroke-width="1.100"/>'
    # shoulder-length curly hair
    '<g fill="#2a1f1c"><path d="M24-32.500Q24-39 31-39.500Q39-39.500 39-31L39.500-18H32.500V-27L30-32z"/><circle cx="25.500" cy="-35" r="2.600"/><circle cx="28.500" cy="-38" r="3"/><circle cx="33.500" cy="-38.800" r="3"/><circle cx="38" cy="-36" r="3.200"/>'
    '<circle cx="40" cy="-31" r="3"/><circle cx="40.500" cy="-26" r="3"/><circle cx="40" cy="-21" r="3.200"/><circle cx="36.500" cy="-18" r="3"/><circle cx="33" cy="-19.500" r="2.300"/></g>'
    '<path d="M29-36.500q2-2 4 0M35-34.500q2.500 0 3 3M36-28q2.500 1 2 3.500M35.500-22.500q2 .5 3-1" fill="none" stroke="#5a4238" stroke-width="1"/>'
    # headphones
    '<path d="M32-29Q33-37 31.800-41" fill="none" stroke="#8a96a5" stroke-width="1.800"/><ellipse cx="31.800" cy="-28.500" rx="2.700" ry="3.600" fill="#11151b" stroke="#8a96a5" stroke-width=".8"/>'
)


def home(x, y):
    """The owner's home: the room from the pixel banner, with the ginger cat on the roof."""
    left, right, height = 25, 18, 56
    wood, trim = "#7a5238", "#f5ead2"
    out = block(x, y, left, right, height, ("#dfc9a3", "#a38c66"), "#8a6a55")
    # parapet and floor lines
    for level in (20, height - 3):
        out += panel(x, y - level, -1, left, 2.5, trim) + panel(x, y - level, 1, right, 2.5, "#c4ad86")
    # ground floor: door with a lamp, and a lit window with flowers
    out += panel(x - 3, y - 1.5, -1, 7, 14, wood) + panel(x - 4, y - 7.5, -1, 5, 6, "#ffd48a")
    out += panel(x - 13, y - 11, -1, 9, 7.5, wood) + panel(x - 14, y - 11.7, -1, 7, 6, "#ffc266") + panel(x - 12.5, y - 9.3, -1, 10, 2.5, "#8a5a3c")
    out += "".join(f'<circle cx="{x - 14 - i * 2.6:g}" cy="{y - 12.5 - i * 1.3:g}" r="1.500" fill="{c}"/>' for i, c in enumerate(["#ff8a9a", "#5faa72", "#ffd15c", "#5faa72"]))
    # side windows, one pair per floor
    for dx, up, lit in ((3, 5, True), (10.5, 5, False), (3, 27, False), (10.5, 27, True)):
        out += panel(x + dx - 0.7, y - up - dx / 2 + 0.7, 1, 5.4, 9.4, "#6e5a42")
        out += panel(x + dx, y - up - dx / 2, 1, 4, 8, "#ffc266" if lit else "#26303c")
    # the room, with a flower box under the window
    out += on_left_wall(x - 23.5, y - 35.5, f'<g transform="scale(.5)">{ROOM}</g>')
    out += panel(x - 1, y - 21.8, -1, 23, 2.5, "#8a5a3c")
    out += "".join(f'<circle cx="{x - 3 - i * 3.2:g}" cy="{y - 24.5 - i * 1.6:g}" r="1.400" fill="{"#5faa72" if i % 2 else "#3f8a5c"}"/>' for i in range(7))
    top = y - height
    lights = "".join(
        f'<circle cx="{x - left + i * 3.57:g}" cy="{top - left / 2 + 3.5 + i * 1.785 + (i % 2):g}" r="1" fill="{"#ff8a6b" if i % 2 else "#ffe09a"}"/>' for i in range(8)
    )
    cat = (
        f'<g transform="translate({x - 3:g} {top - 8:g})"><path class="k" d="M7-1Q13-1 11-7" fill="none" stroke="#e08a3c" stroke-width="2.200" stroke-linecap="round"/>'
        '<ellipse cx="1" cy="-3" rx="7.500" ry="4.200" fill="#ee9a48"/><path d="M1-7v3M4-6.500v3" stroke="#c9722c" stroke-width="1.200"/>'
        '<circle cx="-6" cy="-5" r="3.600" fill="#ee9a48"/><path d="M-9-7L-8.800-11L-6-8.300zM-3-7L-3.200-11L-6-8.300z" fill="#ee9a48"/>'
        '<path d="M-8.300-4.800h1.600M-5.300-4.800h1.600" stroke="#5a3216" stroke-width=".8"/></g>'
        f'<text class="z" x="{x - 15:g}" y="{top - 20:g}" font-size="8" fill="#e6edf5">z</text>'
    )
    return out + lights + cat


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
        if kind == "H":
            out.append(home(x, y))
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
