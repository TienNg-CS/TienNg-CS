"""Draw assets/city.svg, a downtown at night built from the contribution calendar.

Contribution levels (0-4) are read from assets/snake.svg, which the workflow
generates first. Every day is one city block: a plaza, park or car park for a
quiet day, then a shop, an apartment block, an office and a skyscraper as the
level goes up. The Saigon street in front and the landmarks behind the city are
extras that do not stand for single days; see saigon.py.
"""
import json
import os
import random
import re
import urllib.request

from iso import box, flat, panel, poly
from saigon import bus, power_lines, rewards, street, streaks, swarm

SNAKE = "assets/snake.svg"
CITY = "assets/city.svg"
STATS = "assets/stats.json"  # last known numbers, used when GitHub cannot be reached
WEEKS = 22
W, H = 880, 514
TX, TY = 24, 12  # half width and half height of a block, streets included
CURB = 5  # street width taken from each side of a block
OX, OY = 296, 104  # top corner of the city
DEPTH = 10  # 7 days, a boulevard, the Saigon street and a front road
PAVEMENT = 9.1  # where the front road starts
SKY = "#0d1420"

QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) { nodes { stargazerCount } }
  }
}"""

# Wall colors: (left side, right side)
BRICK = [("#6b4038", "#96594b"), ("#5c4a44", "#8a7063"), ("#59606b", "#868f9c"), ("#6e6250", "#a39478")]
GLASS = [("#22384f", "#34546f"), ("#2a3340", "#465364"), ("#1f4048", "#316069")]
NEON = ["#ff5d73", "#3fd6e0", "#ffb13d", "#7de07a"]
LIT = ["#ffd48a", "#ffc266", "#fff0cf", "#cfe6f5"]
DARK = "#1b2430"
CARS = ["#d9dee5", "#c94b4b", "#e0a63a", "#4b7fc9", "#30363f"]


def read_levels(svg):
    """Return {(week, weekday): level} from the snake image."""
    level_of = dict(re.findall(r"\.c\.(c\w+)\{fill:var\(--c(\d)\)", svg))
    cells = re.findall(r'<rect class="c(?: (c\w+))?" x="(\d+)" y="(\d+)"', svg)
    if not cells:
        raise SystemExit("No contribution cells found in " + SNAKE)
    return {(int(x) // 16, int(y) // 16): int(level_of.get(c, 0)) for c, x, y in cells}


def fetch_stats():
    """Return fresh numbers from GitHub, or the saved ones when that fails."""
    with open(STATS, encoding="utf-8") as f:
        saved = json.load(f)
    token, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY_OWNER")
    if not token or not login:
        return saved
    try:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=15) as res:
            user = json.load(res)["data"]["user"]
        year = user["contributionsCollection"]
        return {
            "contributions": year["contributionCalendar"]["totalContributions"],
            "commits": year["totalCommitContributions"],
            "stars": sum(repo["stargazerCount"] for repo in user["repositories"]["nodes"]),
        }
    except Exception as err:
        print(f"::warning::GitHub stats unavailable, keeping the last numbers: {err}")
        return saved


def billboard(stats, active_days, best, current):
    """LED board in the empty corner below the city."""
    cells = [
        (stats["contributions"], "contributions", "#ffd98f"),
        (stats["commits"], "public commits", "#5eead4"),
        (stats["stars"], "stars", "#ffb13d"),
        (active_days, "active days", "#8fc7e8"),
        (best, "best streak", "#ff9a76"),
        (current, "current streak", "#a5e07a"),
    ]
    x0, y0, width, height = 14, 388, 328, 114
    out = [
        f'<rect x="{x0}" y="{y0}" width="{width}" height="{height}" rx="8" fill="#0a0f17" fill-opacity=".92" stroke="#3a4656"/>'
        f'<path d="M{x0 + width / 3:g} {y0 + 12}v{height - 24}M{x0 + width * 2 / 3:g} {y0 + 12}v{height - 24}M{x0 + 14} {y0 + height / 2}h{width - 28}" stroke="#232d3a"/>'
    ]
    for i, (value, label, color) in enumerate(cells):
        x, y = x0 + 10 + (i % 3) * width / 3, y0 + 31 + (i // 3) * height / 2
        star = ""
        if label == "stars":
            star = f'<path transform="translate({x + 9:g} {y - 8:g})" d="M0-9L2.6-3L9-2.5L4.2 1.8L5.6 8L0 4.7L-5.6 8L-4.2 1.8L-9-2.5L-2.6-3z" fill="{color}"/>'
        out.append(
            f'{star}<text x="{x + 24 if star else x:g}" y="{y:g}" class="v" fill="{color}">{value:,}</text>'
            f'<text x="{x:g}" y="{y + 16:g}" class="l">{label}</text>'
        )
    return "".join(out)


def style_snake(svg):
    """Round the cells and put the snake on the same night sky as the city."""
    svg = re.sub(r'rx="2" ry="2"', 'rx="6" ry="6"', svg)
    panel = f'<rect x="-16" y="-32" width="880" height="192" rx="12" fill="{SKY}"/>'
    return svg if panel in svg else svg.replace("</style>", "</style>" + panel, 1)


def light(rng, chance):
    """Fill and optional flicker for one window."""
    if rng.random() > chance:
        return DARK, ""
    flicker = f' class="w" style="animation-delay:-{rng.randint(0, 110) / 10}s"' if rng.random() < 0.15 else ""
    return rng.choice(LIT), flicker


def windows(x, y, floors, rng, pitch=10):
    """Two separate windows per floor on each wall."""
    out = []
    for floor in range(floors):
        for off in (3, 10):
            for side in (-1, 1):
                fill, flicker = light(rng, 0.6)
                out.append(panel(x + side * off, y - 4 - floor * pitch - off / 2, side, 4, 5, fill, flicker))
    return "".join(out)


def strips(x, y, half, floors, rng, pitch):
    """Office floors: a band of glass on each wall, partly lit."""
    out = []
    for floor in range(floors):
        base = y - 4 - floor * pitch
        for side in (-1, 1):
            at = 2
            while at < half - 2:
                width = min(rng.choice([3, 5, 7]), half - 2 - at)
                fill, flicker = light(rng, 0.55)
                out.append(panel(x + side * at, base - at / 2, side, width, pitch - 4, fill, flicker))
                at += width
    return "".join(out)


def building(level, x, y, rng):
    """(x, y) is the front corner of the lot."""
    if level == 1:  # shop with a lit front and a neon sign
        walls, neon = rng.choice(BRICK), rng.choice(NEON)
        sign = rng.choice([-1, 1])
        return (
            box(x, y, 15, 15, walls)
            + "".join(panel(x + s * 2, y - 3, s, 11, 5, "#ffd48a") for s in (-1, 1))
            + "".join(panel(x + s, y - 9, s, 13, 2, neon) for s in (-1, 1))
            + panel(x + sign * 3, y - 16, sign, 9, 5, neon, ' class="n"')
            + box(x - 4, y - 19, 4, 4, ("#4a525e", "#6a7480"), "#808a96")
        )
    if level == 2:  # apartment block with a water tank
        walls, top = rng.choice(BRICK), y - 43
        tank = (
            f'<path d="M{x - 4:g} {top - 7:g}v-11l5-3 5 3v11z" fill="#6b4a3a"/>'
            f'<path d="M{x + 1:g} {top - 4:g}v-17l5 3v11z" fill="#8a6048"/>'
        )
        return box(x, y, 16, 43, walls) + windows(x, y, 4, rng) + tank
    if level == 3:  # glass office with rooftop units
        walls, top = rng.choice(GLASS), y - 66
        units = "".join(box(x + dx, top - dy, 4, 4, ("#4a525e", "#6a7480"), "#808a96") for dx, dy in ((5, 7), (-5, 5)))
        return box(x, y, 17, 66, walls) + strips(x, y, 17, 7, rng, 9) + units
    walls, top = rng.choice(GLASS), y - 84  # skyscraper with a setback and a mast
    return (
        box(x, y, 17, 84, walls)
        + strips(x, y, 17, 9, rng, 9)
        + box(x, top - 4, 12, 20, walls)
        + strips(x, top - 4, 12, 2, rng, 9)
        + f'<path d="M{x:g} {top - 30:g}v-14" stroke="#aab4c0" stroke-width="1.5"/>'
        + f'<circle class="b" cx="{x:g}" cy="{top - 45:g}" r="2" fill="#ff5d5d"/>'
    )


def car(color):
    """A small car at the origin, heading down and to the right."""
    return (
        '<path d="M-5-4.5L5 .5V3L-5-2z" fill="#14181f"/>'
        f'<path d="M-5-4.5L-1-6.5L9-1.5L5 .5z" fill="{color}"/><path d="M5 .5L9-1.5V1L5 3z" fill="#ffe9a8"/>'
    )


def quiet(x, y, rng):
    """An empty lot. (x, y) is its center."""
    kind = rng.random()
    if kind < 0.22:  # park
        trees = "".join(
            f'<path d="M{x + dx - 1:g} {y + dy:g}v-5h2v5z" fill="#4a3b32"/><circle cx="{x + dx:g}" cy="{y + dy - 8:g}" r="5" fill="#2f5a48"/>'
            f'<circle cx="{x + dx + 1.5:g}" cy="{y + dy - 9.5:g}" r="2.5" fill="#437a5f"/>'
            for dx, dy in ((0, -2), (-8, 2), (7, 3))
        )
        return flat(x, y + 8, 16, "#27453c") + trees
    if kind < 0.42:  # car park
        return "".join(
            f'<g transform="translate({x + dx:g} {y + dy:g})">{car(rng.choice(CARS))}</g>'
            for dx, dy in ((2, -3), (-7, 2))[: rng.randint(1, 2)]
        )
    if kind < 0.62:  # street lamp
        return (
            f'<ellipse cx="{x + 4:g}" cy="{y + 2:g}" rx="10" ry="5" fill="#ffd48a" opacity=".22"/>'
            f'<path d="M{x:g} {y + 2:g}v-16h4" fill="none" stroke="#8b95a1" stroke-width="1.2"/><circle cx="{x + 4:g}" cy="{y - 13:g}" r="1.8" fill="#ffe2a6"/>'
        )
    return ""


def skyline(rng):
    """Distant buildings behind the city."""
    out, x = [], 0
    while x < W:
        width = min(rng.randint(22, 48), W - x)
        top = rng.randint(250, 360)
        out.append(f'<path d="M{x} {H}V{top}h{width}V{H}z" fill="{rng.choice(["#18222f", "#1b2735", "#16202c"])}"/>')
        for _ in range(7):
            wx, wy = x + rng.randint(4, max(4, width - 7)), rng.randint(top + 8, H - 30)
            out.append(f'<path d="M{wx} {wy}h3v4h-3z" fill="#c9a56b" opacity=".45"/>')
        x += width
    return "".join(out)


def traffic(lanes, rng):
    """Vehicles on lanes of (row, heading down right?, drawing). Later buildings hide them."""
    out = []
    for i, (row, forward, what) in enumerate(lanes):
        seconds = rng.randint(30, 44) if row < 7 else 36
        delay = rng.randint(0, seconds) if row < 7 else i * 12 + 3
        out.append(
            f'<g transform="translate({OX - row * TX:g} {OY + row * TY:g})"><g class="c{"" if forward else " r"}" '
            f'style="animation-duration:{seconds}s;animation-delay:-{delay}s">{what}</g></g>'
        )
    return "".join(out)


def drive(weeks):
    """CSS that moves the traffic from one end of the city to the other."""
    dx, dy = weeks * TX, weeks * TY
    return (
        f"<style>.c{{animation:c linear infinite}}.r{{animation-direction:reverse}}@keyframes c{{from{{transform:translate(16px,8px)}}4%,96%{{opacity:1}}"
        f"from,to{{opacity:0}}to{{transform:translate({dx - 16}px,{dy - 8}px)}}}}</style>"
    )


def draw(levels, stats):
    last = max(week for week, _ in levels)
    first = max(0, last - WEEKS + 1)
    n = last - first + 1
    rng = random.Random(7)
    stars = "".join(
        f'<circle cx="{rng.randint(10, W - 10)}" cy="{rng.randint(10, 200)}" r="{rng.choice([0.7, 1])}" fill="#dfe7f0" opacity=".55"/>'
        for _ in range(26)
    )
    right, front = (OX + n * TX, OY + n * TY), (OX + (n - DEPTH) * TX, OY + (n + DEPTH) * TY)
    left, deep = (OX - DEPTH * TX, OY + DEPTH * TY), 14
    base = (
        poly([left, front, (front[0], front[1] + deep), (left[0], left[1] + deep)], "#141a23")
        + poly([right, front, (front[0], front[1] + deep), (right[0], right[1] + deep)], "#1c2430")
        + poly([(OX, OY), right, front, left], "#262d38")
    )
    best, current = streaks(levels)
    mark = f"M{OX - 7.52 * TX:g} {OY + 7.52 * TY:g}l{n * TX} {n * TY}"
    boulevard = f'<path d="{mark}" stroke="#c9b878" stroke-dasharray="7 6" opacity=".55"/>'
    pavement = poly([(OX + (a - b) * TX, OY + (a + b) * TY) for a, b in ((0, 8.02), (n, 8.02), (n, PAVEMENT), (0, PAVEMENT))], "#525a66")
    back = [(row, True, car(rng.choice(CARS[:4])) if row % 2 else swarm(3, rng)) for row in range(1, 7)]
    back += [(7.3, False, swarm(6, rng, False)), (7.3, False, car("#e0a63a")), (7.75, True, swarm(6, rng)), (7.75, True, bus())]
    front_road = [(9.38, False, swarm(6, rng, False)), (9.38, False, swarm(4, rng, False)), (9.38, False, car("#4b7fc9"))]
    front_road += [(9.78, True, swarm(8, rng)), (9.78, True, bus()), (9.78, True, swarm(5, rng))]
    shops, signs = street(n, lambda w: (OX + (w - 7.9) * TX, OY + (w + 9.9) * TY - 4), rng)
    lots, blocks = [], []
    half = TX - CURB
    for week, day in sorted(((w, d) for w in range(first, last + 1) for d in range(7)), key=lambda p: (sum(p), p)):
        w = week - first
        x, y = OX + (w - day) * TX, OY + (w + day + 1) * TY  # center of the block
        plot = random.Random(week * 7 + day)
        level = levels.get((week, day), 0)
        lots.append(flat(x, y + half / 2, half, "#4d5663" if level else plot.choice(["#3d4551", "#414a56", "#39414c"])))
        blocks.append(building(level, x, y + half / 2 - 1, plot) if level else quiet(x, y, plot))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution city">
<style>.v{{font:700 24px ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}}.l{{font:11px ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;fill:#9fb0c3}}.t{{font-family:"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-weight:800;text-anchor:middle}}.f{{animation:f 60s linear infinite}}.s{{fill:#cfd6de;animation:s 4.8s linear infinite}}@keyframes s{{0%{{opacity:.6;transform:translate(0,0)}}to{{opacity:0;transform:translate(6px,-16px)}}}}.p{{animation:p 2.6s ease-in-out infinite}}@keyframes p{{50%{{transform:translateY(-4px)}}}}.z{{font-family:monospace;animation:z 4s infinite}}@keyframes f{{to{{transform:rotate(360deg)}}}}@keyframes z{{0%{{opacity:0;transform:translate(0,0)}}40%{{opacity:1}}to{{opacity:0;transform:translate(-6px,-12px)}}}}.w{{animation:w 11s infinite}}.b{{animation:b 2.4s infinite}}.n{{animation:n 7s infinite}}@keyframes w{{0%,88%,to{{opacity:1}}93%{{opacity:.2}}}}@keyframes b{{50%{{opacity:.15}}}}@keyframes n{{0%,90%,94%,to{{opacity:1}}92%,96%{{opacity:.35}}}}</style>
<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{SKY}"/><stop offset=".6" stop-color="#1a2636"/><stop offset="1" stop-color="#3a3d45"/></linearGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#g)"/>
{stars}<circle cx="756" cy="52" r="16" fill="#e6e3d6"/>
{skyline(rng)}{rewards(best, 410)}
{base}{"".join(lots)}{boulevard}{pavement}
{drive(n)}{traffic(back, rng)}
{"".join(blocks)}
{shops}
{power_lines(n, lambda w: (OX + (w - PAVEMENT + 0.06) * TX, OY + (w + PAVEMENT) * TY))}{signs}
{traffic(front_road, rng)}
{billboard(stats, sum(level > 0 for level in levels.values()), best, current)}
</g></svg>
"""


if __name__ == "__main__":
    with open(SNAKE, encoding="utf-8") as f:
        snake = f.read()
    stats = fetch_stats()
    with open(STATS, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
        f.write("\n")
    with open(CITY, "w", encoding="utf-8") as f:
        f.write(draw(read_levels(snake), stats))
    with open(SNAKE, "w", encoding="utf-8") as f:
        f.write(style_snake(snake))
