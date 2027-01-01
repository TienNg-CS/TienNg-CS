"""Metro line 1, Ben Thanh - Suoi Tien, on a viaduct along the grand boulevard.

The train has one car for every active day of the last seven days.
"""
from iso import on_left_wall, poly

DECK, TOP = 13, 16  # underside and top of the viaduct
HALL = 2.7  # length of a terminal


def cars_for(levels):
    """Active days among the last seven. A quiet week still keeps one car running."""
    return max(1, sum(levels[key] > 0 for key in sorted(levels)[-7:]))


def viaduct(at, b, length):
    half = 0.17
    out = ""
    for i in range(int(length / 2) + 1):
        x, y = at(min(i * 2 + 0.5, length - 0.3), b + half * 0.4)
        out += f'<path d="M{x - 1.8:g} {y:g}v-{DECK}h3.600v{DECK}z" fill="#7d8792"/><path d="M{x - 4:g} {y - DECK + 3:g}l2.200 2.500h3.600l2.200-2.500z" fill="#8f99a4"/>'
    out += poly([at(0, b - half, TOP), at(length, b - half, TOP), at(length, b + half, TOP), at(0, b + half, TOP)], "#a4adb7")
    out += poly([at(0, b + half, DECK), at(length, b + half, DECK), at(length, b + half, TOP + 1), at(0, b + half, TOP + 1)], "#c3cad2")
    (x1, y1), (x2, y2) = at(0, b, TOP), at(length, b, TOP)
    return out + f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="#59636e" stroke-width="1.200"/>'


def train(cars):
    """The train at the origin. Its tail is at 0 and it points down and to the right."""

    def p(a, b, z):
        return round((a - b) * 24, 2), round((a + b) * 12 - z, 2)

    half, tall, out = 0.13, 10, ""
    for i in range(cars):
        a0, a1 = i * 1.16, i * 1.16 + 1.1
        out += poly([p(a0, half, 1), p(a1, half, 1), p(a1, half, tall), p(a0, half, tall)], "#f3f6f9")
        out += poly([p(a0, half, 1), p(a1, half, 1), p(a1, half, 3.2), p(a0, half, 3.2)], "#1f74c4")
        out += poly([p(a0, -half, tall), p(a1, -half, tall), p(a1, half, tall), p(a0, half, tall)], "#cfd7df")
        out += poly([p(a1, half, 1), p(a1, -half, 1), p(a1, -half, tall), p(a1, half, tall)], "#1f74c4" if i == cars - 1 else "#aab4bf")
        for k in range(4):
            w0 = a0 + 0.1 + k * 0.245
            out += poly([p(w0, half, 4.6), p(w0 + 0.17, half, 4.6), p(w0 + 0.17, half, 8.4), p(w0, half, 8.4)], "#ffe2a0")
    nose = (cars - 1) * 1.16 + 1.1
    out += poly([p(nose, half * 0.75, 5), p(nose, -half * 0.75, 5), p(nose, -half * 0.75, 9), p(nose, half * 0.75, 9)], "#14202c")
    x, y = p(nose, 0, 3)
    return out + f'<circle cx="{x - 1.5:g}" cy="{y + .8:g}" r="1" fill="#fff6d0"/><circle cx="{x + 1.5:g}" cy="{y - .8:g}" r="1" fill="#fff6d0"/>'


def hall(at, a, b, name, opening):
    """A terminal. Returns what stands behind the train and what stands in front of it."""
    b0, b1, high, end = b - 0.36, b + 0.33, 31, a + HALL

    def face(z0, z1, fill, a0=a, a1=end):
        return poly([at(a0, b1, z0), at(a1, b1, z0), at(a1, b1, z1), at(a0, b1, z1)], fill)

    back = poly([at(end, b1), at(end, b0), at(end, b0, high), at(end, b1, high)], "#7f8b98")
    if opening:
        back += poly([at(end, b1 - 0.1, DECK), at(end, b0 + 0.1, DECK), at(end, b0 + 0.1, high - 3), at(end, b1 - 0.1, high - 3)], "#18222e")
    front = face(0, high, "#dfe5ea") + face(17, 27, "#26323f")
    for i in range(9):
        w0 = a + 0.1 + i * (HALL - 0.1) / 9
        front += face(18, 26, "#ffe2a0", w0, w0 + 0.2)
    roof = [at(a - 0.08, b0 - 0.08, high), at(end + 0.08, b0 - 0.08, high), at(end + 0.08, b1 + 0.08, high), at(a - 0.08, b1 + 0.08, high)]
    front += poly(roof, "#3f86c9") + poly([at(a - 0.08, b1 + 0.08, high - 2.5), at(end + 0.08, b1 + 0.08, high - 2.5), roof[2], roof[3]], "#2b6aa8")
    x, y = at(a, b1, 2.5)
    wide = HALL * 24
    badge = '<circle cx="7.500" cy="-6" r="4.800" fill="#fff"/><text x="7.500" y="-3.300" font-size="7.500" class="t" fill="#1f5fa8">M</text>'
    front += on_left_wall(x, y, f'<path d="M1 0V-12H{wide - 1:g}V0z" fill="#1f5fa8"/>{badge}<text x="{wide / 2 + 6:g}" y="-3" font-size="8.500" textLength="{wide - 19:g}" lengthAdjust="spacingAndGlyphs" class="t" fill="#fff">{name}</text>')
    return back, front


def metro(at, b, length, cars):
    """The whole line. The train shuttles between the two terminals."""
    (west_back, west), (east_back, east) = hall(at, 0.15, b, "BẾN THÀNH", True), hall(at, length - HALL - 0.15, b, "SUỐI TIÊN", False)
    low, high = at(HALL - 0.35, b)[0], at(length - 1, b)[0]
    x, y = at(0, b, TOP)
    start, stop = HALL - 0.6 - cars * 1.16, length - HALL + 0.4
    return (
        f'<style>.g{{animation:g 34s ease-in-out -11s infinite alternate}}@keyframes g{{0%,6%{{transform:translate({start * 24:.1f}px,{start * 12:.1f}px)}}94%,to{{transform:translate({stop * 24:.1f}px,{stop * 12:.1f}px)}}}}</style>'
        f'<clipPath id="m"><rect x="{low:g}" y="0" width="{high - low:g}" height="2000"/></clipPath>'
        f'{viaduct(at, b, length)}{west_back}{east_back}<g clip-path="url(#m)"><g transform="translate({x:g} {y:g})"><g class="g">{train(cars)}</g></g></g>{west}{east}'
    )
