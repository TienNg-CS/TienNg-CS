"""Draw assets/town.svg, a cozy night town built from the contribution calendar.

Contribution levels (0-4) are read from assets/snake.svg, which the workflow
generates first. Every day is one plot: trees and grass for a quiet day, then a
cottage, a house, an apartment block and a tower as the level goes up.
"""
import random
import re

SNAKE = "assets/snake.svg"
TOWN = "assets/town.svg"
WEEKS = 22
W, H = 880, 480
TX, TY = 24, 12  # half width and half height of a plot
OX, OY = 260, 106  # top corner of the town
SKY = "#15132b"

WALLS = [("#8d6f86", "#c9a19a"), ("#7a5a6e", "#b98577"), ("#5d6488", "#8d97b5"), ("#86606a", "#d9b08c")]
ROOFS = [("#7c3b4a", "#b5525a"), ("#5a3a5e", "#87527a"), ("#39516f", "#4f7390"), ("#8a4a3a", "#cc7350")]
LIT = ["#ffd27a", "#ffc05c", "#ffe3a3"]
DARK = "#3b3357"


def read_levels(svg):
    """Return {(week, weekday): level} from the snake image."""
    level_of = dict(re.findall(r"\.c\.(c\w+)\{fill:var\(--c(\d)\)", svg))
    cells = re.findall(r'<rect class="c(?: (c\w+))?" x="(\d+)" y="(\d+)"', svg)
    if not cells:
        raise SystemExit("No contribution cells found in " + SNAKE)
    return {(int(x) // 16, int(y) // 16): int(level_of.get(c, 0)) for c, x, y in cells}


def style_snake(svg):
    """Round the cells and put the snake on the same night sky as the town."""
    svg = re.sub(r'rx="2" ry="2"', 'rx="6" ry="6"', svg)
    panel = f'<rect x="-16" y="-32" width="880" height="192" rx="12" fill="{SKY}"/>'
    return svg if panel in svg else svg.replace("</style>", "</style>" + panel, 1)


def poly(points, fill):
    return f'<path d="M{"L".join(f"{x:g} {y:g}" for x, y in points)}z" fill="{fill}"/>'


def window(x, y, side, rng):
    """A window on the left (-1) or right (1) wall, following the wall's slope."""
    lit = rng.random() < 0.72
    twinkle = f' class="w" style="animation-delay:-{rng.randint(0, 90) / 10}s"' if lit and rng.random() < 0.3 else ""
    fill = rng.choice(LIT) if lit else DARK
    return f'<path d="M{x:g} {y:g}l4 {-2 * side}v5l-4 {2 * side}z" fill="{fill}"{twinkle}/>'


def box(x, y, half, height, colors):
    """Walls of a building whose front corner stands at (x, y)."""
    left, right = colors
    h = half / 2
    return poly([(x - half, y - h), (x, y), (x, y - height), (x - half, y - h - height)], left) + poly(
        [(x + half, y - h), (x, y), (x, y - height), (x + half, y - h - height)], right
    )


def windows(x, y, half, floors, rng):
    out = []
    for floor in range(floors):
        base = y - 10 - floor * 10
        for off in (4, 11) if half >= 16 else (5,):
            out.append(window(x - off - 4, base - (off + 4) / 2, -1, rng))
            out.append(window(x + off, base - off / 2, 1, rng))
    return "".join(out)


def pitched(x, y, half, rise, colors):
    """Hipped roof sitting on walls whose front corner ends at (x, y)."""
    h, left, right = half / 2, *colors
    top, e = (x, y - h - rise), half + 2
    return (
        poly([(x - e, y - h), (x, y - e - h + 1), (x + e, y - h), top], left)
        + poly([(x - e, y - h), (x, y + 1), top], left)
        + poly([(x + e, y - h), (x, y + 1), top], right)
    )


def flat(x, y, half, fill):
    h = half / 2
    return poly([(x - half, y - h), (x, y - 2 * h), (x + half, y - h), (x, y)], fill)


def tree(x, y, rng):
    a, b = rng.choice([("#2f5a55", "#47806b"), ("#3a5f4b", "#5c9468"), ("#7a4a5c", "#b56f78")])
    return (
        f'<path d="M{x - 1:g} {y:g}v-6h2v6z" fill="#5b3f45"/>'
        + poly([(x - 6, y - 5), (x, y - 2), (x, y - 20)], a)
        + poly([(x + 6, y - 5), (x, y - 2), (x, y - 20)], b)
    )


def building(level, x, y, rng):
    """(x, y) is the front corner of the plot."""
    walls, roof = rng.choice(WALLS), rng.choice(ROOFS)
    y -= 3
    if level == 1:
        return box(x, y, 12, 12, walls) + windows(x, y, 12, 1, rng) + pitched(x, y - 12, 12, 11, roof)
    if level == 2:
        chimney = f'<path d="M{x + 5:g} {y - 46:g}h4v12h-4z" fill="{walls[0]}"/>'
        smoke = "".join(
            f'<circle class="s" cx="{x + 7:g}" cy="{y - 48:g}" r="2" style="animation-delay:-{d}s"/>' for d in (0, 1.6, 3.2)
        )
        return box(x, y, 17, 23, walls) + windows(x, y, 17, 2, rng) + pitched(x, y - 23, 17, 15, roof) + chimney + smoke
    floors = 4 if level == 3 else 7
    height = floors * 10 + 4
    top = y - height
    out = box(x, y, 17, height, walls) + windows(x, y, 17, floors, rng) + flat(x, top, 17, "#4a4068") + flat(x, top - 2, 13, "#5b4f7c")
    if level == 3:
        return out + tree(x - 4, top - 8, rng) + tree(x + 5, top - 6, rng)
    return (
        out
        + box(x, top - 5, 8, 9, walls)
        + flat(x, top - 14, 8, roof[1])
        + f'<path d="M{x:g} {top - 18:g}v-16" stroke="#c9b6d6" stroke-width="1.5"/>'
        + f'<circle class="b" cx="{x:g}" cy="{top - 35:g}" r="2.5" fill="#ff7a6b"/>'
    )


def draw(levels):
    last = max(week for week, _ in levels)
    first = max(0, last - WEEKS + 1)
    rng = random.Random(7)
    sky = "".join(
        f'<circle cx="{rng.randint(10, W - 10)}" cy="{rng.randint(10, 250)}" r="{rng.choice([0.8, 1.1, 1.5])}" fill="#fff3d6"'
        + (f' class="w" style="animation-delay:-{rng.randint(0, 90) / 10}s"/>' if i % 3 == 0 else ' opacity=".7"/>')
        for i in range(70)
    )
    n = last - first + 1
    corners = [(OX, OY), (OX + n * TX, OY + n * TY), (OX + (n - 7) * TX, OY + (n + 7) * TY), (OX - 7 * TX, OY + 7 * TY)]
    (_, _), right, front, left = corners
    deep = 14
    base = (
        poly([left, front, (front[0], front[1] + deep), (left[0], left[1] + deep)], "#2a2346")
        + poly([right, front, (front[0], front[1] + deep), (right[0], right[1] + deep)], "#3a3059")
    )
    plots, blocks = [], []
    for week, day in sorted(levels, key=lambda p: (p[0] + p[1], p[0])):
        if week < first:
            continue
        w = week - first
        x, y = OX + (w - day) * TX, OY + (w + day) * TY
        # Seeded by the plot, so the town looks the same on every run that week
        plot = random.Random(week * 7 + day)
        level = levels[week, day]
        grass = "#3b4a5f" if level else plot.choice(["#2f4a52", "#33505a", "#2c454f"])
        plots.append(poly([(x, y + 1), (x + TX - 2, y + TY), (x, y + 2 * TY - 1), (x - TX + 2, y + TY)], grass))
        if level:
            blocks.append(building(level, x, y + 2 * TY, plot))
        elif plot.random() < 0.3:
            blocks.append(tree(x + plot.randint(-6, 6), y + TY + 3, plot))
    ground = poly(corners, "#4b4170")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution town">
<style>.w{{animation:w 9s infinite}}.b{{animation:b 2.4s infinite}}.s{{fill:#d9cfe6;animation:s 4.8s linear infinite}}@keyframes w{{0%,86%,to{{opacity:1}}92%{{opacity:.25}}}}@keyframes b{{50%{{opacity:.2}}}}@keyframes s{{0%{{opacity:.7;transform:translate(0,0)}}to{{opacity:0;transform:translate(7px,-20px)}}}}</style>
<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{SKY}"/><stop offset=".6" stop-color="#2b2350"/><stop offset="1" stop-color="#5a3a63"/></linearGradient><radialGradient id="m"><stop stop-color="#ffe9b8" stop-opacity=".35"/><stop offset="1" stop-color="#ffe9b8" stop-opacity="0"/></radialGradient></defs>
<rect width="{W}" height="{H}" rx="12" fill="url(#g)"/>
{sky}
<circle cx="724" cy="92" r="96" fill="url(#m)"/><circle cx="724" cy="92" r="34" fill="#ffe9b8"/><g fill="#f0cf94"><circle cx="713" cy="84" r="6"/><circle cx="734" cy="102" r="8"/><circle cx="735" cy="78" r="4"/></g>
{base}{ground}
{"".join(plots)}
{"".join(blocks)}
</svg>
"""


if __name__ == "__main__":
    with open(SNAKE, encoding="utf-8") as f:
        snake = f.read()
    with open(TOWN, "w", encoding="utf-8") as f:
        f.write(draw(read_levels(snake)))
    with open(SNAKE, "w", encoding="utf-8") as f:
        f.write(style_snake(snake))
