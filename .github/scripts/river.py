"""The Saigon river around the city: water, quay, boats, star lanterns and the Ba Son bridge."""
from iso import box, on_left_wall, poly


def water(width, top, bottom, rng):
    """Water from the horizon down to the lower edge, with faint moving ripples."""
    out = [f'<path d="M0 {top}H{width}V{bottom}H0z" fill="url(#h)"/>']
    for group in range(3):
        dashes = []
        for _ in range(46):
            y = top + 8 + (bottom - top - 12) * rng.random() ** 0.8
            size = 6 + 26 * (y - top) / (bottom - top)
            dashes.append(f"M{rng.randint(0, width)} {y:.0f}h{size * rng.uniform(0.5, 1):.0f}")
        out.append(f'<path class="q" style="animation-delay:-{group * 2}s" d="{"".join(dashes)}" stroke="#5c84a6" stroke-width="1.200" stroke-linecap="round" opacity=".3"/>')
    return "".join(out)


def reflections(at, length, depth, drop, rng):
    """Light from the quay and the city trembling on the water."""
    out = []
    for group in range(2):
        for color in ("#ffcf7a", "#ff8f7a", "#7fd6e0"):
            d = ""
            for _ in range(13 if color == "#ffcf7a" else 4):
                x, y = at(rng.uniform(0.3, length - 0.3), depth)
                y += drop + 3
                for k in range(rng.randint(3, 6)):
                    half = rng.uniform(2, 5.5)
                    d += f"M{x - half:.1f} {y + k * 5:.1f}h{2 * half:.1f}"
            out.append(f'<path class="q" style="animation-delay:-{group * 3}s" d="{d}" stroke="{color}" stroke-width="1.800" stroke-linecap="round" opacity=".42"/>')
    return "".join(out)


def quay(at, length, near, far, drop):
    """Promenade between the front road and the river, with lamps and a railing."""
    out = poly([at(0, near), at(length, near), at(length, far), at(0, far)], "#6b7480")
    (x1, y1), (x2, y2) = at(0, far), at(length, far)
    out += f'<path d="M{x1:g} {y1 - 5:g}L{x2:g} {y2 - 5:g}M{x1:g} {y1 - 2.5:g}L{x2:g} {y2 - 2.5:g}" stroke="#aab4bf" stroke-width=".8"/>'
    for i in range(int(length / 0.5) + 1):
        x, y = at(i * 0.5, far)
        out += f'<path d="M{x:g} {y:g}v-5" stroke="#aab4bf" stroke-width=".8"/>'
    for i in range(1, int(length / 2.5) + 1):
        x, y = at(i * 2.5 - 1, far - 0.1)
        out += f'<path d="M{x:g} {y:g}v-17" stroke="#8b95a1" stroke-width="1.300"/><circle cx="{x:g}" cy="{y - 18:g}" r="5" fill="#ffd48a" opacity=".25"/><circle cx="{x:g}" cy="{y - 18:g}" r="2.300" fill="#ffe9b8"/>'
    return out


def pier(at, a, far, drop):
    """Water bus stop."""
    out = ""
    low, top = -drop - 2, -drop + 3
    out += poly([at(a, far + 0.75, low), at(a + 3, far + 0.75, low), at(a + 3, far + 0.75, top), at(a, far + 0.75, top)], "#5f5344")
    out += poly([at(a + 3, far, low), at(a + 3, far + 0.75, low), at(a + 3, far + 0.75, top), at(a + 3, far, top)], "#4a4136")
    out += poly([at(a, far, top), at(a + 3, far, top), at(a + 3, far + 0.75, top), at(a, far + 0.75, top)], "#8a7a64")
    x, y = at(a + 0.2, far + 0.7, top)
    width = 2.6 * 24
    posts = "".join(f'<path d="M{k * width / 3:g} 0V-15" stroke="#c9d0d8" stroke-width="1.300"/>' for k in range(4))
    return out + on_left_wall(
        x, y, f'{posts}<path d="M-3-14V-26H{width + 3:g}V-14z" fill="#1f6fa8"/><text x="{width / 2:g}" y="-16.800" font-size="9" textLength="{width - 4:g}" lengthAdjust="spacingAndGlyphs" class="t" fill="#fff">BẠCH ĐẰNG</text>'
    )


def water_bus():
    """Saigon's yellow river bus, at the origin, heading down and to the right."""
    return (
        '<path d="M-36-14L24 16L40 14L30 24Q26 27 20 24L-36-4z" fill="#e9edf0"/><path d="M-36-8L27 23.500L24 25.500L-36-4z" fill="#2b6ea3"/>'
        '<path d="M-36-14L-24-20L36 10L24 16z" fill="#c9d0d6"/><path d="M-31-24L15-1V11.500L-31-11.500z" fill="#f2b632"/><path d="M15-1L24-5.500V7L15 11.500z" fill="#c98f1f"/>'
        '<path d="M-31-24L-22-28.500L24-5.500L15-1z" fill="#ffd36b"/><path d="M-28.500-19.500L12.500 1V7L-28.500-13.500z" fill="#fff3c9"/><path d="M-18-17v10M-8-12v10M2-7v10" stroke="#f2b632" stroke-width="1.600"/>'
        '<path d="M17-.5L22.500-3.200V1.800L17 4.500z" fill="#cfe9f7"/><path d="M-40 1L-70-13M-34 6L-60-6" stroke="#cfe4f2" stroke-width="1.200" opacity=".5"/>'
    )


def sampan():
    """Small wooden boat with a lantern."""
    return (
        '<path d="M-18-9Q-12 1 8 8Q16 10 20 7L14 2L-10-9z" fill="#6b4630"/><path d="M-18-9L-10-9L14 2L20 7Q8 5-18-9z" fill="#8f6344"/>'
        '<path d="M-7-7Q-5-17 3-13Q9-10 8 0z" fill="#b08a5a"/><path d="M12 3v-9" stroke="#4a3b32" stroke-width="1.200"/><circle cx="12" cy="-7" r="2.200" fill="#ffb13d"/>'
    )


def lantern():
    """A floating paper lotus with a candle, at the origin."""
    return (
        '<ellipse cy="3" rx="13" ry="5.500" fill="#ffb35a" opacity=".2"/><ellipse cy="2.500" rx="7.500" ry="2.600" fill="#2f6b4a"/>'
        '<path d="M0 2.500Q-10 2-9.500-3.500Q-4.500-3 0 2.500Q4.500-3 9.500-3.500Q10 2 0 2.500z" fill="#e8628c"/><path d="M0 2.500Q-7.500-1-5-7Q-1-4 0 2.500Q1-4 5-7Q7.500-1 0 2.500z" fill="#ff8fb0"/>'
        '<path d="M0 2.500Q-4-3 0-8.500Q4-3 0 2.500z" fill="#ffc4d4"/><circle class="w" cy="-3" r="2.300" fill="#ffe27a"/>'
    )


def lanterns(at, count, length, shore, free):
    """One lantern for every star, up to 120. free(x, y) tells whether a spot on the water is open."""
    out, i, placed = [], 0, 0
    while placed < min(count, 120) and i < 4000:
        i += 1
        # golden-ratio steps spread any number of lanterns evenly and keep old ones in place
        x, y = at(-3 + (i * 0.618034 % 1) * (length + 8), shore + 1.2 + (i * 0.754878 % 1) * 5)
        if not free(x, y):
            continue
        placed += 1
        out.append((y, f'<g transform="translate({x:g} {y:g})"><g class="o" style="animation-delay:-{i * 1.7 % 9:.1f}s">{lantern()}</g></g>'))
    return "".join(art for _, art in sorted(out))


def bridge(at, start, near, far, reach):
    """Ba Son bridge: one leaning pylon with a fan of cables. It continues the grand boulevard."""
    end, thick = start + reach, 6
    out = poly([at(start, far), at(end, far), at(end, far, -thick), at(start, far, -thick)], "#1d2530")
    out += poly([at(start, near), at(end, near), at(end, far), at(start, far)], "#3a4350")
    foot, mid = start + 4.6, (near + far) / 2
    for b in (near + 0.06, far - 0.06):
        (x1, y1), (x2, y2) = at(start, b), at(end, b)
        out += f'<path d="M{x1:g} {y1 - 3:g}L{x2:g} {y2 - 3:g}" stroke="#ffcf7a" stroke-width="1.400" stroke-dasharray="1.500 4"/>'
    (x1, y1), (x2, y2) = at(start, mid), at(end, mid)
    road = out + f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="#c9b878" stroke-dasharray="7 6" opacity=".6"/>'
    # pylon and cables go on top of the traffic
    px, py = at(foot, far + 0.1, -20)
    over = box(px, py + 4, 9, 12, ("#8a94a0", "#66707c"), "#aab4bf")
    tip = at(foot - 1.7, mid, 132)
    cables = ""
    for b, color in ((near + 0.06, "#7fa9c9"), (far - 0.06, "#b9dcf2")):
        fx, fy = at(foot, b)
        d = ""
        for i in range(9):
            k = 0.5 + 0.5 * i / 8  # height on the pylon
            hx, hy = fx + (tip[0] - fx) * k**1.5, fy + (tip[1] - fy) * k
            for target in (foot + 0.9 + i * 0.62, foot - 0.7 - i * 0.38):
                if target > start - 0.1:
                    tx, ty = at(target, b)
                    d += f"M{hx:.1f} {hy:.1f}L{tx:.1f} {ty - 1:.1f}"
        cables += f'<path d="{d}" stroke="{color}" stroke-width=".8" opacity=".75"/>'
    legs = ""
    for b, color in ((near + 0.06, "#b9c3ce"), (far + 0.1, "#eef2f5")):
        fx, fy = at(foot, b, -6 if b > mid else 0)
        legs += f'<path d="M{fx:g} {fy:g}Q{fx + 4:g} {(fy + tip[1]) / 2 - 20:g} {tip[0]:g} {tip[1]:g}" fill="none" stroke="{color}" stroke-width="4.200" stroke-linecap="round"/>'
    return road, over + cables + legs + f'<circle class="b" cx="{tip[0]:g}" cy="{tip[1] - 4:g}" r="2.500" fill="#ff5d5d"/>'
