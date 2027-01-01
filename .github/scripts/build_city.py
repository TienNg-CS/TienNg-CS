"""Draw assets/city.svg, a riverside downtown at night built from the contribution calendar.

Contribution levels (0-4) are read from assets/snake.svg, which the workflow
generates first. The year is split into two districts: the older half at the
back and the latest half by the river, with a boulevard before every month.
Every day is one city block: an open lot for a quiet day, then a shop, an
apartment block, an office and a skyscraper as the level goes up. Weeks without
any contribution become a park (green.py). The Saigon street (saigon.py) and the
river (river.py) are extras that do not stand for single days.
"""
import datetime
import json
import os
import random
import re
import urllib.request

from green import area, lamp, month_road, park, small_tree
from iso import box, flat, panel, poly
from metro import cars_for, metro
from river import bridge, lanterns, pier, quay, reflections, sampan, water, water_bus
from saigon import bus, power_lines, progress, rewards, street, streaks, swarm

SNAKE = "assets/snake.svg"
CITY = "assets/city.svg"
STATS = "assets/stats.json"  # last known numbers, used when GitHub cannot be reached
W, H = 1400, 924
TX, TY = 24, 12  # half width and half height of a block, streets included
CURB = 5  # street width taken from each side of a block
OX, OY = 537, 196  # top corner of the city
LENGTH = 35  # land along the week axis, enough for the longest half year with its boulevards
ROAD = 0.85  # width of a month boulevard
AVENUE = 2.8  # the grand boulevard between the two districts, with the metro on its far side
METRO = 7.48  # middle of the metro viaduct
CARS_FROM = 7.85  # where the roadway of the boulevard starts
FRONT = 7 + AVENUE  # where the district by the river starts
STREET = FRONT + 7  # where the Saigon street starts
PAVEMENT = STREET + 3.6  # where the riverside road starts
QUAY = PAVEMENT + 0.9  # where the promenade starts
SHORE = QUAY + 0.5
WALL = 15  # height of the quay wall
HORIZON = 476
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
    """LED board on the water below the city."""
    cells = [
        (stats["contributions"], "contributions", "#ffd98f"),
        (stats["commits"], "public commits", "#5eead4"),
        (stats["stars"], "stars", "#ffb13d"),
        (active_days, "active days", "#8fc7e8"),
        (best, "best streak", "#ff9a76"),
        (current, "current streak", "#a5e07a"),
    ]
    x0, y0, width, height = 0, 0, 328, 114
    out = [
        f'<g transform="translate(22 {H - 22 - 114 * 1.36:g}) scale(1.36)">'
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
    return "".join(out) + "</g>"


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
    if kind < 0.34:  # car park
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
    """Distant buildings on the far bank."""
    out, x = [], 0
    while x < W:
        width = min(rng.randint(26, 58), W - x)
        top = rng.randint(HORIZON - 190, HORIZON - 50)
        out.append(f'<path d="M{x} {HORIZON}V{top}h{width}V{HORIZON}z" fill="{rng.choice(["#18222f", "#1b2735", "#16202c"])}"/>')
        for _ in range(6):
            wx, wy = x + rng.randint(4, max(4, width - 7)), rng.randint(top + 8, HORIZON - 10)
            out.append(f'<path d="M{wx} {wy}h3v4h-3z" fill="#c9a56b" opacity=".45"/>')
        x += width
    return "".join(out)


def at(a, b, z=0):
    """Screen position: a runs along the weeks, b towards the river, z up."""
    return round(OX + (a - b) * TX, 2), round(OY + (a + b) * TY - z, 2)


def traffic(lanes, rng, seconds=46):
    """Vehicles along the week axis, on lanes of (b, heading down right?, drawing)."""
    out = []
    for i, (b, forward, what) in enumerate(lanes):
        x, y = at(0, b)
        delay = (i * seconds * 0.38 + rng.randint(0, 5)) % seconds
        out.append(
            f'<g transform="translate({x:g} {y:g})"><g class="c{"" if forward else " r"}" '
            f'style="animation-duration:{seconds}s;animation-delay:-{delay:.1f}s">{what}</g></g>'
        )
    return "".join(out)


def crossing(a, b, rng):
    """A car and a motorbike going down and up a month boulevard."""
    out = ""
    for offset, back, what in ((0.36, "", car(rng.choice(CARS[:4]))), (0.64, " r", swarm(2, rng, False))):
        x, y = at(a + ROAD * offset, b)
        seconds = rng.randint(13, 22)
        out += f'<g transform="translate({x:g} {y:g}) scale(-1 1)"><g class="e{back}" style="animation-duration:{seconds}s;animation-delay:-{rng.randint(0, seconds)}s">{what}</g></g>'
    return out


def motion():
    """CSS that moves the traffic from one end of a road to the other."""
    far = LENGTH + 10
    return (
        "<style>.c{animation:c linear infinite}.m .c{animation-name:m}.e{animation:e linear infinite}.r{animation-direction:reverse}.q{animation:q 6s ease-in-out infinite}.o{animation:o 9s ease-in-out infinite}@keyframes o{50%{transform:translate(9px,3px)}}"
        "@keyframes q{50%{opacity:.12;transform:translateX(5px)}}"
        f"@keyframes c{{from{{transform:translate(16px,8px)}}3%,97%{{opacity:1}}from,to{{opacity:0}}to{{transform:translate({far * TX}px,{far * TY}px)}}}}"
        f"@keyframes m{{from{{transform:translate(16px,8px)}}3%,97%{{opacity:1}}from,to{{opacity:0}}to{{transform:translate({(LENGTH - 1.5) * TX:g}px,{(LENGTH - 1.5) * TY:g}px)}}}}"
        f"@keyframes e{{from{{transform:translate(8px,4px)}}8%,92%{{opacity:1}}from,to{{opacity:0}}to{{transform:translate({6.7 * TX:g}px,{6.7 * TY:g}px)}}}}</style>"
    )


def last_day(levels, today):
    """Date of the newest cell: the latest day, up to today, on that weekday (0 is Sunday)."""
    _, weekday = max(levels)
    return today - datetime.timedelta(days=(today.isoweekday() - weekday) % 7)


def plan(levels, today):
    """Split the calendar in two halves. Each is a list of (first day of the month's first week, weeks)."""
    newest_week, weekday = max(levels)
    sunday = last_day(levels, today) - datetime.timedelta(days=weekday)
    months = []
    for week in range(min(w for w, _ in levels), newest_week + 1):
        day = sunday - datetime.timedelta(weeks=newest_week - week)
        if not months or months[-1][0].month != day.month:
            months.append((day, []))
        months[-1][1].append(week)
    if len(months) > 1 and len(months[0][1]) == 1:  # a single old week does not need its own boulevard
        (_, weeks), (day, more) = months[:2]
        months[:2] = [(day, weeks + more)]

    def size(half):
        return sum(len(weeks) + ROAD for _, weeks in half)

    cut = min(range(len(months)), key=lambda i: max(size(months[:i]), size(months[i:])))
    return months[:cut], months[cut:]


def month_sign(a, b, text):
    """Blue street sign, like the ones in Saigon."""
    x, y = at(a, b)
    return (
        f'<path d="M{x:g} {y:g}v-15" stroke="#aab4bf" stroke-width="1.600"/><rect x="{x - 19:g}" y="{y - 33:g}" width="38" height="19" rx="3" fill="#1d5fae" stroke="#e8f0f8" stroke-width="1.400"/>'
        f'<text x="{x:g}" y="{y - 18.6:g}" font-size="13" class="t" fill="#fff">{text}</text>'
    )


def district(half, b, levels, sunday_of, rng):
    """Draw one half year. Returns ground, moving cars, things to sort by depth, and month signs."""
    ground, cars, things, signs = [], [], [], []
    a = 0
    side = TX - CURB
    for day, weeks in half:
        road, trees = month_road(at, a, b, ROAD, 7)
        ground.append(road)
        things += trees
        cars.append(crossing(a, b, rng))
        signs.append((a + ROAD / 2, day.strftime("%b")))
        a += ROAD
        run = 0
        for i, week in enumerate(weeks):
            first = sunday_of(week)
            if not any(levels.get((week, d), 0) for d in range(7)):
                run += 1
                if i + 1 < len(weeks) and not any(levels.get((weeks[i + 1], d), 0) for d in range(7)):
                    continue
                lawn, plants = park(at, a, b, run, 7, day.month % 5, random.Random(day.toordinal()))
                ground.append(lawn)
                things += plants
                a += run
                run = 0
                continue
            for d in range(7):
                x, y = at(a + 0.5, b + d + 0.5)
                plot = random.Random(first.toordinal() + d)
                level = levels.get((week, d), 0)
                ground.append(flat(x, y + side / 2, side, "#4d5663" if level else plot.choice(["#3d4551", "#414a56", "#39414c"])))
                things.append((a + b + d + 1, building(level, x, y + side / 2 - 1, plot) if level else quiet(x, y, plot)))
            a += 1
    if LENGTH - a > 0.4:  # room that is left for the next weeks
        lawn, plants = park(at, a, b, LENGTH - a, 7, 4, random.Random(5))
        ground.append(lawn)
        things += plants
    return "".join(ground), "".join(cars), things, signs


def stack(things):
    """Far things first, so that near ones cover them."""
    return "".join(drawing for _, drawing in sorted(things, key=lambda thing: thing[0]))


def draw(levels, stats, today):
    rng = random.Random(7)
    stars = "".join(
        f'<circle cx="{rng.randint(10, W - 10)}" cy="{rng.randint(10, 260)}" r="{rng.choice([0.9, 1.3])}" fill="#dfe7f0" opacity=".55"/>'
        for _ in range(46)
    )
    newest_week, weekday = max(levels)
    newest_sunday = last_day(levels, today) - datetime.timedelta(days=weekday)
    older, latest = plan(levels, today)
    halves = [
        district(half, b, levels, lambda week: newest_sunday - datetime.timedelta(weeks=newest_week - week), rng)
        for half, b in ((older, 0), (latest, FRONT))
    ]
    corner, right, near, left = at(0, 0), at(LENGTH, 0), at(LENGTH, SHORE), at(0, SHORE)
    base = (
        poly([left, near, (near[0], near[1] + WALL), (left[0], left[1] + WALL)], "#3d4652")
        + poly([right, near, (near[0], near[1] + WALL), (right[0], right[1] + WALL)], "#2b333e")
        + poly([corner, right, near, left], "#262d38")
    )
    # grand boulevard: two roads and a green strip, then over the bridge
    mid = (CARS_FROM + FRONT) / 2
    avenue = area(at, 0, 7.05, LENGTH, CARS_FROM, "#35594a") + area(at, 0, CARS_FROM, LENGTH, FRONT - 0.05, "#303946") + area(at, 0, mid - 0.2, LENGTH, mid + 0.2, "#35594a")
    for b in (CARS_FROM + 0.42, FRONT - 0.45):
        (x1, y1), (x2, y2) = at(0, b), at(LENGTH, b)
        avenue += f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="#c9b878" stroke-dasharray="7 6" opacity=".45"/>'
    median = [small_tree(at, 0.6 + i * 1.3, mid, 0.95) if i % 3 else lamp(at, 0.6 + i * 1.3, mid) for i in range(int(LENGTH / 1.3))]
    bridge_road, bridge_top = bridge(at, LENGTH, CARS_FROM + 0.05, FRONT - 0.1, 11)
    far_side = traffic([(CARS_FROM + 0.25, False, swarm(5, rng, False)), (CARS_FROM + 0.25, False, car("#e0a63a")), (CARS_FROM + 0.62, False, car("#d9dee5"))], rng)
    near_side = traffic([(mid + 0.35, True, swarm(6, rng)), (mid + 0.35, True, bus()), (mid + 0.7, True, car("#c94b4b"))], rng)
    # Saigon street and the riverside road
    (x1, y1), (x2, y2) = at(0, STREET + 0.52), at(LENGTH, STREET + 0.52)
    lane = f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="#c9b878" stroke-dasharray="7 6" opacity=".55"/>'
    pavement = area(at, 0, STREET + 1.02, LENGTH, PAVEMENT, "#525a66")
    shops, signs = street(LENGTH, lambda w: (OX + (w - PAVEMENT + 1.2) * TX, OY + (w + PAVEMENT + 0.8) * TY - 4), at, PAVEMENT - 0.08, rng)
    lines = power_lines(LENGTH, lambda w: at(w + 0.06, PAVEMENT))

    def local(lanes):
        """Traffic that stays on the land instead of crossing the bridge."""
        return f'<g class="m">{traffic(lanes, rng, 52)}</g>'

    back_lane = local([(STREET + 0.3, False, swarm(6, rng, False)), (STREET + 0.75, True, swarm(6, rng)), (STREET + 0.75, True, car("#4b7fc9"))])
    front_road = local(
        [(PAVEMENT + 0.28, False, swarm(6, rng, False)), (PAVEMENT + 0.28, False, swarm(4, rng, False)), (PAVEMENT + 0.28, False, car("#4b7fc9"))]
        + [(PAVEMENT + 0.66, True, swarm(8, rng)), (PAVEMENT + 0.66, True, bus()), (PAVEMENT + 0.66, True, swarm(5, rng))]
    )
    boats = traffic([(SHORE + 2.2, True, water_bus())], rng, 75) + traffic([(SHORE + 3.6, False, sampan()), (SHORE + 1.3, False, sampan())], rng, 130)
    board_right, board_top = 22 + 328 * 1.36 + 22, H - 22 - 114 * 1.36 - 16

    def open_water(x, y):
        """Keep lanterns inside the picture and away from the LED board, the caption and the pier."""
        pier_x, pier_y = at(16.5, SHORE + 0.4)
        return (
            16 < x < W - 16 and y < H - 14
            and not (x < board_right and y > board_top)
            and not (x < board_right + 225 and y > H - 52)
            and abs(x - pier_x) + abs(y - pier_y - WALL) > 75
        )

    caption = f'<text x="{board_right:g}" y="{H - 28}" class="l" style="font-size:14px">every star lights a lantern</text>'
    back_months = "".join(month_sign(a, 0.05, text) for a, text in halves[0][3])
    front_months = "".join(month_sign(a, SHORE - 0.12, text) for a, text in halves[1][3])
    best, current = streaks(levels)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution city">
<style>.v{{font:700 24px ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}}.l{{font:11px ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;fill:#9fb0c3}}.t{{font-family:"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-weight:800;text-anchor:middle}}.f{{animation:f 60s linear infinite}}.p{{animation:p 2.6s ease-in-out infinite}}@keyframes p{{50%{{transform:translateY(-4px)}}}}.z{{font-family:monospace;animation:z 4s infinite}}@keyframes f{{to{{transform:rotate(360deg)}}}}@keyframes z{{0%{{opacity:0;transform:translate(0,0)}}40%{{opacity:1}}to{{opacity:0;transform:translate(-6px,-12px)}}}}.w{{animation:w 11s infinite}}.b{{animation:b 2.4s infinite}}.n{{animation:n 7s infinite}}@keyframes w{{0%,88%,to{{opacity:1}}93%{{opacity:.2}}}}@keyframes b{{50%{{opacity:.15}}}}@keyframes n{{0%,90%,94%,to{{opacity:1}}92%,96%{{opacity:.35}}}}</style>
<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{SKY}"/><stop offset=".35" stop-color="#1a2636"/><stop offset=".52" stop-color="#3a3d45"/></linearGradient><linearGradient id="h" x2="0" y2="1"><stop stop-color="#21384d"/><stop offset=".5" stop-color="#15293d"/><stop offset="1" stop-color="#0e1c2c"/></linearGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#g)"/>
{stars}<circle cx="150" cy="96" r="24" fill="#e6e3d6"/>
{skyline(rng)}{rewards(best, current, HORIZON)}
{water(W, HORIZON, H, rng)}{motion()}{progress(current, HORIZON)}
{reflections(at, LENGTH, SHORE, WALL, rng)}
{base}{halves[0][0]}{avenue}{halves[1][0]}{lane}{pavement}{bridge_road}
{halves[0][1]}{stack(halves[0][2])}
{metro(at, METRO, LENGTH, cars_for(levels))}{far_side}{stack(median)}{near_side}{bridge_top}
{halves[1][1]}{back_lane}{stack(halves[1][2])}
{shops}{lines}{front_road}{quay(at, LENGTH, QUAY, SHORE, WALL)}{pier(at, 15, SHORE, WALL)}
{lanterns(at, stats["stars"], LENGTH, SHORE, open_water)}{boats}{back_months}{front_months}{signs}
{billboard(stats, sum(level > 0 for level in levels.values()), best, current)}{caption}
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
        f.write(draw(read_levels(snake), stats, datetime.date.today()))
    with open(SNAKE, "w", encoding="utf-8") as f:
        f.write(style_snake(snake))
