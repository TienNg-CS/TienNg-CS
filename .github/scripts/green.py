"""Streets and open space: month boulevards, and parks for weeks without contributions.

Places are given in city units: a runs along the weeks, b runs towards the river.
at(a, b, z) turns them into screen coordinates. Functions return (ground, things),
where things is a list of (depth, drawing) to be sorted together with the buildings.
"""
from iso import poly

LAWN, PATH, WATER = "#2b4d3f", "#6a7078", "#2c5a7a"


def area(at, a0, b0, a1, b1, fill):
    return poly([at(a0, b0), at(a1, b0), at(a1, b1), at(a0, b1)], fill)


def oval(at, a, b, ra, rb, fill):
    """An ellipse lying on the ground; ra and rb are its radii in city units."""
    x, y = at(a, b)
    return f'<ellipse transform="matrix(24 12 -24 12 {x:g} {y:g})" rx="{ra:g}" ry="{rb:g}" fill="{fill}"/>'


def small_tree(at, a, b, size=1.0):
    x, y = at(a, b)
    return (
        a + b,
        f'<g transform="translate({x:g} {y:g}) scale({size:g})"><path d="M-1 0v-6h2v6z" fill="#4a3b32"/><circle cy="-9" r="5.500" fill="#2f5a48"/><circle cx="1.700" cy="-10.700" r="3" fill="#437a5f"/></g>',
    )


def lamp(at, a, b):
    x, y = at(a, b)
    return (
        a + b,
        f'<ellipse cx="{x:g}" cy="{y:g}" rx="9" ry="4.500" fill="#ffd48a" opacity=".2"/><path d="M{x:g} {y:g}v-13" stroke="#8b95a1" stroke-width="1.200"/><circle cx="{x:g}" cy="{y - 14:g}" r="2" fill="#ffe2a6"/>',
    )


def walker(at, a, b, shirt):
    x, y = at(a, b)
    return a + b, f'<path d="M{x:g} {y:g}v-4" stroke="{shirt}" stroke-width="2.400"/><circle cx="{x:g}" cy="{y - 5.4:g}" r="1.500" fill="#f1d9bd"/>'


def month_road(at, a, b, width, rows):
    """A tree-lined boulevard in front of the first week of a month."""
    mid = a + width / 2
    (x1, y1), (x2, y2) = at(mid, b), at(mid, b + rows)
    ground = area(at, a, b, a + width, b + rows, "#2c3440") + area(at, a + 0.04, b, a + 0.24, b + rows, "#56616b")
    ground += area(at, a + width - 0.24, b, a + width - 0.04, b + rows, "#56616b")
    ground += f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="#c9b878" stroke-dasharray="6 6" opacity=".5"/>'
    trees = [small_tree(at, a + side, b + 0.6 + i * 1.45, 0.8) for i in range(5) for side in (0.14, width - 0.14)]
    return ground, trees


def fountain(at, a, b, size):
    """Round basin with a jet of water."""
    x, y = at(a, b)
    jets = "".join(f'<path d="M{x:g} {y:g}q{dx / 2:g} {-h:g} {dx:g} {-2 + abs(dx) / 6:g}" fill="none" stroke="#bfe6ff" stroke-width="1.200" opacity=".85"/>' for dx, h in ((-13, 26), (-7, 30), (7, 30), (13, 26)))
    return oval(at, a, b, size, size, "#9aa3ad") + oval(at, a, b, size * 0.84, size * 0.84, "#3f84ad"), (a + b, f'<g class="w">{jets}</g>')


def park(at, a, b, width, rows, theme, rng):
    """One open space for a run of quiet weeks. It is width weeks long and rows days deep."""
    shirts = ["#e4574f", "#4fa3e4", "#f0c24a", "#e8e8e8", "#6fc28a"]
    ma, mb, things = a + width / 2, b + rows / 2, []
    edge = 0.14
    ground = area(at, a + edge, b + edge, a + width - edge, b + rows - edge, PATH)
    inner = (a + 0.3, b + 0.3, a + width - 0.3, b + rows - 0.3)

    def border(step=1.25):
        for i in range(int((rows - 1) / step) + 1):
            for side in (0.55, width - 0.55):
                things.append(small_tree(at, a + side, b + 0.6 + i * step, rng.choice([0.9, 1, 1.15])))

    if width < 2.6 and theme in (2, 3):  # too narrow for a pitch or flower beds
        theme = 4
    if width < 1.6:  # pocket park
        ground += area(at, *inner, LAWN)
        things += [small_tree(at, ma, b + 0.8 + i * 1.1, rng.choice([0.9, 1.1, 1.25])) for i in range(6)]
        things.append(lamp(at, ma, b + rows - 0.6))
    elif theme == 0:  # lake with a little island
        ground += area(at, *inner, LAWN)
        ra, rb = width * 0.33, rows * 0.36
        ground += oval(at, ma, mb, ra + 0.16, rb + 0.16, "#8c8a78") + oval(at, ma, mb, ra, rb, WATER) + oval(at, ma - ra * 0.2, mb - rb * 0.2, ra * 0.6, rb * 0.55, "#3a6f92")
        ground += oval(at, ma, mb + 0.3, ra * 0.3, 0.5, "#3a6650")
        things += [small_tree(at, ma, mb + 0.2, 1.1)]
        border()
    elif theme == 1:  # square with a fountain
        ground += area(at, *inner, "#7b7f86") + area(at, a + 0.3, mb - 0.35, a + width - 0.3, mb + 0.35, "#949aa2") + area(at, ma - 0.35, b + 0.3, ma + 0.35, b + rows - 0.3, "#949aa2")
        for da in (-1, 1):
            for db in (-1, 1):
                ca, cb = ma + da * width * 0.29, mb + db * rows * 0.3
                ground += area(at, ca - width * 0.13, cb - rows * 0.12, ca + width * 0.13, cb + rows * 0.12, LAWN)
                things += [small_tree(at, ca, cb - 0.4, 1.1), small_tree(at, ca, cb + 0.4)]
        base, jet = fountain(at, ma, mb, min(width * 0.26, 1.1))
        ground += base
        things.append(jet)
        things += [walker(at, a + rng.uniform(0.6, width - 0.6), mb + rng.choice([-0.5, 1.4, -1.4]), rng.choice(shirts)) for _ in range(6)]
    elif theme == 2:  # football pitch
        ground += area(at, *inner, LAWN)
        pa, pb = max(0.45, width / 2 - 1.5), 0.8
        ground += area(at, a + pa, b + pb, a + width - pa, b + rows - pb, "#3f8a55")
        for i in range(0, 6, 2):
            step = (rows - 2 * pb) / 6
            ground += area(at, a + pa, b + pb + i * step, a + width - pa, b + pb + (i + 1) * step, "#47965e")
        corners = [at(a + pa + 0.12, b + pb + 0.12), at(a + width - pa - 0.12, b + pb + 0.12), at(a + width - pa - 0.12, b + rows - pb - 0.12), at(a + pa + 0.12, b + rows - pb - 0.12)]
        (x1, y1), (x2, y2) = at(a + pa + 0.12, mb), at(a + width - pa - 0.12, mb)
        ground += f'<path d="M{"L".join(f"{x:g} {y:g}" for x, y in corners)}zM{x1:g} {y1:g}L{x2:g} {y2:g}" fill="none" stroke="#dfeee2" stroke-width="1" opacity=".8"/>'
        things += [walker(at, a + rng.uniform(pa + 0.3, width - pa - 0.3), b + rng.uniform(1.3, rows - 1.3), rng.choice(["#e4574f", "#4fa3e4"])) for _ in range(9)]
        things += [lamp(at, a + pa, b + pb), lamp(at, a + width - pa, b + rows - pb), lamp(at, a + width - pa, b + pb)]
    elif theme == 3:  # flower garden
        ground += area(at, *inner, LAWN)
        colors = ["#e77c93", "#f0c24a", "#b58ae0", "#ef9a5d", "#e8e8e8"]
        beds = max(3, int(rows / 1.1))
        for i in range(beds):
            low = b + 0.7 + i * (rows - 1.2) / beds
            ground += area(at, a + 0.9, low, ma - 0.2, low + 0.5, colors[i % 5]) + area(at, ma + 0.2, low, a + width - 0.9, low + 0.5, colors[(i + 2) % 5])
        ground += area(at, ma - 0.16, b + 0.3, ma + 0.16, b + rows - 0.3, PATH)
        border(1.5)
        things += [lamp(at, ma, b + 1), lamp(at, ma, b + rows - 1)]
    else:  # old trees and winding paths
        ground += area(at, *inner, LAWN)
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = at(a + 0.3, b + 1), at(a + width, b + 2), at(a, b + rows - 2), at(a + width - 0.3, b + rows - 1)
        ground += f'<path d="M{x1:g} {y1:g}C{x2:g} {y2:g} {x3:g} {y3:g} {x4:g} {y4:g}" fill="none" stroke="{PATH}" stroke-width="7"/>'
        for i in range(int(rows / 1.1)):
            for k in range(int(width / 1.05)):
                if rng.random() < 0.72:
                    things.append(small_tree(at, a + 0.7 + k * 1.05 + rng.uniform(-0.15, 0.25), b + 0.7 + i * 1.1 + rng.uniform(-0.2, 0.2), rng.choice([1, 1.2, 1.4])))
        things += [lamp(at, ma, mb)]
    return ground, things
