"""LED board on the water: totals on top, a fire card and a trophy card for the streaks below."""

WIDTH, HEIGHT, SCALE = 328, 128, 1.36
FIRE = ("#ff6b35", "#ffb13d", "#fff0b0")
ASH = ("#4d525a", "#686e77", "#8b919a")
STYLE = (
    "<style>.h{animation:h 1.1s ease-in-out infinite alternate}@keyframes h{to{transform:scale(1.05,.93)}}"
    '.s{font:600 9px ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}</style>'
)


def number(x, y, value, color):
    return f'<text x="{x:g}" y="{y:g}" class="t" font-size="19" fill="{color}">{value:,}</text>'


def label(x, y, text, color="#9fb0c3", anchor="start"):
    return f'<text x="{x:g}" y="{y:g}" class="s" fill="{color}" text-anchor="{anchor}">{text}</text>'


def flame(x, y, burning):
    """A flickering flame standing on (x, y). It turns to ash when the streak is broken."""
    outer, middle, core = FIRE if burning else ASH
    return (
        f'<g transform="translate({x} {y})"><g class="{"h" if burning else "a"}">'
        f'<path d="M0 0C-9 0-13-6-12-13C-11.500-18-8-20-7-25C-4-23-3-20-3-17C0-20 2-26 0-33C8-29 13-20 13-12C13-5 8 0 0 0z" fill="{outer}"/>'
        f'<path d="M0 0C-6 0-8-4-7.500-8C-7-12-4-13-3-17C0-15 1-12 1-10C3-12 4-14 4-16C7-13 8-10 8-7C8-3 5 0 0 0z" fill="{middle}"/>'
        f'<path d="M0 0C-3 0-4-2-4-4.500C-4-7-1-8 0-11C3-8 4-6 4-4C4-2 3 0 0 0z" fill="{core}"/></g></g>'
    )


def trophy(x, y):
    return (
        f'<g transform="translate({x} {y})"><path d="M-9-27H9V-18Q9-10 0-9Q-9-10-9-18z" fill="#ffc53d"/>'
        '<path d="M-9-25H-14Q-14-15-7-14M9-25H14Q14-15 7-14" fill="none" stroke="#e09a1f" stroke-width="2.400"/>'
        '<path d="M-2-10H2V-4H-2z" fill="#e09a1f"/><path d="M-8-4H8V0H-8z" fill="#b87715"/><path d="M-5.500-24V-18" stroke="#fff3c4" stroke-width="2" stroke-linecap="round"/>'
        '<path class="w" transform="translate(1.500 -19)" d="M0-4L1.200-1.300L4-1.200L1.800 .6L2.500 3.300L0 1.800L-2.500 3.300L-1.800 .6L-4-1.200L-1.200-1.300z" fill="#fff3c4"/></g>'
    )


def week_dots(x, y, days):
    """The last seven days, today on the right. An empty today is still open, so it gets a dashed ring."""
    out = ""
    for i, active in enumerate(days):
        cx = x + i * 14
        if active:
            out += f'<circle cx="{cx}" cy="{y}" r="4.800" fill="#ff8a3d"/><path d="M{cx - 2} {y}l1.500 1.600 2.700-3" fill="none" stroke="#fff" stroke-width="1.200"/>'
        elif i == len(days) - 1:
            out += f'<circle cx="{cx}" cy="{y}" r="4.200" fill="none" stroke="#ff8a3d" stroke-width="1.200" stroke-dasharray="2 1.300"/>'
        else:
            out += f'<circle cx="{cx}" cy="{y}" r="4.800" fill="#3f2c26"/>'
    return out


def board(stats, levels, best, current, bottom):
    """The whole board. Its lower edge is at bottom."""
    days = [levels[key] > 0 for key in sorted(levels)]
    out = [
        f'{STYLE}<g transform="translate(22 {bottom - HEIGHT * SCALE:g}) scale({SCALE})">'
        f'<rect width="{WIDTH}" height="{HEIGHT}" rx="9" fill="#0a0f17" fill-opacity=".93" stroke="#3a4656"/><path d="M14 48H{WIDTH - 14}" stroke="#232d3a"/>'
    ]
    totals = [(stats["contributions"], "contributions", "#ffd98f"), (stats["commits"], "public commits", "#5eead4"), (stats["stars"], "stars", "#ffb13d"), (sum(days), "active days", "#8fc7e8")]
    for (value, text, color), x in zip(totals, (45, 131, 210, 279)):
        out.append(number(x, 27, value, color) + label(x, 39, text, anchor="middle"))

    def headline(x, value, text, color, soft):
        """A big number with its label right behind it, whatever the width of the digits."""
        size = 26 if value < 100 else 20
        return f'<text x="{x}" y="84" class="t" style="text-anchor:start" font-size="{size}" fill="{color}">{value}<tspan dx="7" class="s" fill="{soft}">{text}</tspan></text>'

    fire = ("#2a1612", "#7a3b22", "#ffb27a", "#e9b598") if current else ("#171b21", "#39414c", "#aab2bc", "#8b95a1")
    out.append(f'<rect x="10" y="57" width="150" height="62" rx="7" fill="{fire[0]}" stroke="{fire[1]}"/>{flame(32, 104, current > 0)}')
    out.append(headline(54, current, "day streak", fire[2], fire[3]) + week_dots(59, 103, days[-7:]))

    left = best - current + 1
    note = "record right now!" if best and current == best else f'{left} {"day" if left == 1 else "days"} to beat it'
    out.append(f'<rect x="168" y="57" width="150" height="62" rx="7" fill="#251d0c" stroke="#77591d"/>{trophy(190, 102)}')
    out.append(headline(212, best, "best streak", "#ffd35c", "#dcc48a") + '<path d="M214.500 96H306" stroke="#4a3b17" stroke-width="5" stroke-linecap="round"/>')
    if current:
        out.append(f'<path d="M214.500 96H{214.5 + 91.5 * current / best:.1f}" stroke="#ffc53d" stroke-width="5" stroke-linecap="round"/>')
    return "".join(out) + label(212, 111.5, note, "#c2aa74") + "</g>"
