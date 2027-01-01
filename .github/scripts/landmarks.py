"""Famous places of Saigon, standing along the river in front of the city.

Each one is drawn on a Site, whose units are city blocks: s runs along the
street from the left, t runs away from the street, z is the height in pixels.
"""
from iso import poly


class Site:
    def __init__(self, at, a, b):
        self.at, self.a, self.b = at, a, b

    def pos(self, s, t, z=0):
        return self.at(self.a + s, self.b - t, z)

    def shape(self, fill, *points):
        return poly([self.pos(*p) for p in points], fill)

    def front(self, s0, s1, t, z0, z1, fill):
        return self.shape(fill, (s0, t, z0), (s1, t, z0), (s1, t, z1), (s0, t, z1))

    def side(self, s, t0, t1, z0, z1, fill):
        return self.shape(fill, (s, t0, z0), (s, t1, z0), (s, t1, z1), (s, t0, z1))

    def floor(self, s0, s1, t0, t1, fill, z=0):
        return self.shape(fill, (s0, t0, z), (s1, t0, z), (s1, t1, z), (s0, t1, z))

    def solid(self, s0, s1, t0, t1, z0, z1, colors):
        """A box: front, side and top colors."""
        return self.front(s0, s1, t0, z0, z1, colors[0]) + self.side(s1, t0, t1, z0, z1, colors[1]) + self.floor(s0, s1, t0, t1, colors[2], z1)

    def spire(self, s0, s1, t0, t1, z0, z1, colors):
        """A pyramid roof."""
        top = ((s0 + s1) / 2, (t0 + t1) / 2, z1)
        return self.shape(colors[0], (s0, t0, z0), (s1, t0, z0), top) + self.shape(colors[1], (s1, t0, z0), (s1, t1, z0), top)

    def hip(self, s0, s1, t0, t1, z0, z1, inset, colors):
        """A tiled roof with its ridge along the street. inset 0 gives plain gable ends."""
        mid = (t0 + t1) / 2
        return self.shape(colors[0], (s0, t0, z0), (s1, t0, z0), (s1 - inset, mid, z1), (s0 + inset, mid, z1)) + self.shape(colors[1], (s1, t0, z0), (s1, t1, z0), (s1 - inset, mid, z1))

    def nave(self, s0, s1, t0, t1, z0, z1, wall, roof):
        """A roof with its ridge running away from the street: front gable and right slope."""
        mid = (s0 + s1) / 2
        return self.shape(roof, (s1, t0, z0), (s1, t1, z0), (mid, t1, z1), (mid, t0, z1)) + self.shape(wall, (s0, t0, z0), (s1, t0, z0), (mid, t0, z1))

    def on_front(self, s, t, z, art):
        """Flat artwork on a front wall, in pixels (24 per block)."""
        x, y = self.pos(s, t, z)
        return f'<g transform="matrix(1 .5 0 1 {x:g} {y:g})">{art}</g>'

    def on_side(self, s, t, z, art):
        x, y = self.pos(s, t, z)
        return f'<g transform="matrix(1 -.5 0 1 {x:g} {y:g})">{art}</g>'

    def tree(self, s, t, size=1.0):
        x, y = self.pos(s, t)
        return f'<g transform="translate({x:g} {y:g}) scale({size:g})"><path d="M-1 0v-7h2v7z" fill="#4a3b32"/><circle cy="-10" r="6" fill="#2f5a48"/><circle cx="1.700" cy="-11.700" r="3.400" fill="#437a5f"/></g>'


def arch(x, width, height, fill, y=0):
    """Round-topped opening, standing on y."""
    r = width / 2
    return f'<path d="M{x:g} {y:g}v{r - height:g}a{r:g} {r:g} 0 0 1 {width:g} 0v{height - r:g}z" fill="{fill}"/>'


def flag(x, y):
    """The national flag on a pole."""
    return f'<path d="M{x:g} {y:g}v-20" stroke="#dfe5ea" stroke-width="1.200"/><path d="M{x:g} {y - 20:g}l13 2v8l-13-2z" fill="#da251d"/><path transform="translate({x + 6.5:g} {y - 15:g})" d="M0-3L.9-.9L3-.9L1.300 .5L2 2.700L0 1.400L-2 2.700L-1.300 .5L-3-.9L-.9-.9z" fill="#ffde3b"/>'


LIT, CREAM = "#ffd48a", "#f2e3c2"


def bitexco(p):
    """Bitexco Financial Tower: a lotus bud with a helipad. 2 blocks."""
    out = p.floor(0.1, 1.9, 0, 2.4, "#5d6672") + p.solid(0.2, 1.8, 0.35, 1.95, 0, 9, ("#8fa0b0", "#5f6f80", "#77879a"))
    x, y = p.pos(1, 1.15, 9)
    left = f"M{x:g} {y + 6:g}L{x - 16:g} {y - 1:g}C{x - 20:g} {y - 55:g} {x - 15:g} {y - 105:g} {x - 3:g} {y - 142:g}L{x:g} {y - 136:g}z"
    right = f"M{x:g} {y + 6:g}L{x + 16:g} {y - 1:g}C{x + 19:g} {y - 50:g} {x + 14:g} {y - 95:g} {x + 5:g} {y - 126:g}L{x - 3:g} {y - 142:g}L{x:g} {y - 136:g}z"
    rows_l = rows_r = ""
    for i in range(18):
        z = 4 + i * 7
        half = 15.5 + 2 * (1 - abs(z - 45) / 45) if z < 90 else 15.5 - (z - 90) * 0.24
        rows_l += f"M{x - half + 1.5:.1f} {y - z - 1 + (half - 1.5) * -0.05:.1f}L{x - 1.5:.1f} {y - z + 5:.1f}"
        rows_r += f"M{x + 1.5:.1f} {y - z + 5:.1f}L{x + half - 2:.1f} {y - z - 1:.1f}"
    out += f'<path d="{left}" fill="#4f7390"/><path d="{right}" fill="#34506a"/>'
    out += f'<path d="{rows_l}" stroke="#ffe2a0" stroke-width="2.200" stroke-dasharray="4 1.500 2 1 3 2" opacity=".85"/><path d="{rows_r}" stroke="#a9d4ec" stroke-width="2.200" stroke-dasharray="3 1.500 5 2" opacity=".7"/>'
    hx, hy = x + 15, y - 92
    out += f'<path d="M{hx - 14:g} {hy:g}Q{hx:g} {hy + 15:g} {hx + 13:g} {hy:g}z" fill="#6d7c8b"/><ellipse cx="{hx:g}" cy="{hy:g}" rx="13.500" ry="5" fill="#c9d3dc"/><ellipse cx="{hx:g}" cy="{hy:g}" rx="9" ry="3.200" fill="none" stroke="#e4574f" stroke-width="1"/>'
    return out + f'<path d="M{x - 2:g} {y - 140:g}v-12" stroke="#cfd8e0" stroke-width="1.300"/><circle class="b" cx="{x - 2:g}" cy="{y - 153:g}" r="2" fill="#ff5d5d"/>' + p.tree(0.25, 0.1, 0.8) + p.tree(1.85, 0.1, 0.8)


def cathedral(p):
    """Notre-Dame Cathedral Basilica of Saigon. 3 blocks."""
    wall, shade, trim = "#c0664d", "#85452f", "#edd3ac"
    out = p.floor(0.1, 2.9, 0, 2.5, "#666e79") + p.tree(0.35, 2.1) + p.tree(0.3, 1.2)
    a, b, f = 0.55, 2.35, 0.55
    # nave
    out += p.side(b - 0.3, f, 2.45, 0, 24, shade) + p.nave(a + 0.3, b - 0.3, f, 2.45, 24, 44, wall, "#8d4b3a")
    out += p.on_side(b - 0.3, f + 0.55, 0, "".join(arch(i * 10 + 1, 5, 17, LIT, -3) for i in range(3)) + "".join(f'<path d="M{i * 10 - 1.5:g} 0v-22" stroke="#6b3525" stroke-width="2"/>' for i in range(4)))

    def tower(s0, s1):
        t1 = f + 0.52
        o = p.solid(s0, s1, f - 0.06, t1, 0, 50, (wall, shade, "#6d3a2b"))
        for z in (18, 33, 48):
            o += p.front(s0, s1, f - 0.06, z, z + 2, trim) + p.side(s1, f - 0.06, t1, z, z + 2, "#b39a78")
        half = (s1 - s0) * 12
        o += p.on_front(s0, f - 0.06, 0, arch(half - 2.5, 5, 11, "#5a2c20", -20 + 0) + arch(half - 3, 6, 11, LIT, -36) + arch(half - 2.5, 5, 12, "#4a2418"))
        o += p.on_side(s1, f - 0.06, 0, arch(3.500, 5, 11, LIT, -36))
        o += p.spire(s0 - 0.02, s1 + 0.02, f - 0.08, t1 + 0.02, 50, 88, ("#9aa9b5", "#6b7985"))
        x, y = p.pos((s0 + s1) / 2, f + 0.23, 87)
        return o + f'<path d="M{x:g} {y:g}v-8M{x - 2.5:g} {y - 5.5:g}h5" stroke="#f4efe4" stroke-width="1.300"/>'

    out += tower(a, a + 0.54)
    # facade between the towers: portals, rose window, gable
    out += p.front(a + 0.54, b - 0.54, f - 0.03, 0, 32, wall) + p.shape(wall, (a + 0.54, f - 0.03, 32), (b - 0.54, f - 0.03, 32), ((a + b) / 2, f - 0.03, 44))
    w = (b - a - 1.08) * 24
    art = f'<path d="M0-18H{w:g}v-2H0zM0-32H{w:g}v-1.500H0z" fill="{trim}"/>' + arch(w / 2 - 4, 8, 15, trim) + arch(w / 2 - 3, 6, 13, "#4a2418")
    art += f'<circle cx="{w / 2:g}" cy="-26" r="4.600" fill="{trim}"/><circle cx="{w / 2:g}" cy="-26" r="3.400" fill="{LIT}"/><path d="M{w / 2:g}-29.400v6.800M{w / 2 - 3.4:g}-26h6.800" stroke="#a8573f" stroke-width=".8"/>'
    out += p.on_front(a + 0.54, f - 0.03, 0, art) + tower(b - 0.54, b)
    # square with the statue
    x, y = p.pos(1.45, 0.22)
    out += f'<ellipse cx="{x:g}" cy="{y:g}" rx="10" ry="5" fill="#3f6b4c"/><path d="M{x - 2:g} {y:g}v-5h4v5z" fill="#aab3bd"/><path d="M{x - 1.6:g} {y - 5:g}q1.600-11 3.200 0z" fill="#fff"/>'
    return out + p.tree(2.65, 1.6) + p.tree(2.7, 0.9) + p.tree(2.7, 0.2, 0.8)


def post_office(p):
    """Saigon Central Post Office. 4 blocks."""
    wall, shade, trim, green = "#eebf62", "#b3863a", "#fff3d4", "#3f7d63"
    out = p.floor(0.05, 3.95, 0, 2.5, "#666e79")
    s0, s1, t0, t1 = 0.2, 3.8, 0.55, 2.2
    out += p.solid(s0, s1, t0, t1, 0, 24, (wall, shade, "#8a5a44")) + p.hip(s0 - 0.04, s1 + 0.04, t0 - 0.04, t1, 25, 34, 0.45, ("#a8604a", "#7b4234"))
    windows = "".join(arch(i * 8.6 + 2.5, 4.6, 8, trim, -12.5) + arch(i * 8.6 + 3.1, 3.4, 6.8, LIT if i % 3 else green, -13) + arch(i * 8.6 + 2.5, 4.6, 9, green, -1) for i in range(10))
    width = (s1 - s0) * 24
    out += p.on_front(s0, t0, 0, windows + f'<path d="M0-10.500H{width:g}v-1.300H0zM0-23H{width:g}v-2H0z" fill="{trim}"/>')
    out += p.on_side(s1, t0, 0, "".join(arch(i * 9 + 3, 4.6, 8, LIT, -12.5) + arch(i * 9 + 3, 4.6, 9, "#2f5f4b", -1) for i in range(4)) + f'<path d="M0-10.500H{(t1 - t0) * 24:g}v-1.300H0zM0-23H{(t1 - t0) * 24:g}v-2H0z" fill="#d8c49a"/>')
    # central pavilion with the great arch and the clock
    a, b = 1.42, 2.58
    out += p.solid(a, b, t0 - 0.16, t0 + 0.5, 0, 31, ("#f4cb74", shade, "#9a6a4a"))
    w = (b - a) * 24
    art = f'<path d="M0-31Q{w / 2:g}-47 {w:g}-31z" fill="#f4cb74"/><path d="M0-31Q{w / 2:g}-47 {w:g}-31" fill="none" stroke="{trim}" stroke-width="1.500"/><path d="M0-30H{w:g}v-2H0z" fill="{trim}"/>'
    art += arch(w / 2 - 8.5, 17, 22, trim) + arch(w / 2 - 7, 14, 20.5, "#3c6e8c") + f'<path d="M{w / 2 - 7:g} 0v-11h14V0z" fill="{LIT}"/><path d="M{w / 2 - 7:g}-11h14M{w / 2 - 2.5:g} 0v-20M{w / 2 + 2.5:g} 0v-20" stroke="{green}" stroke-width="1"/>'
    art += f'<circle cx="{w / 2:g}" cy="-33.500" r="4.300" fill="{trim}"/><circle cx="{w / 2:g}" cy="-33.500" r="3.300" fill="#fff"/><path d="M{w / 2:g}-36v2.500l2 1" stroke="#26303c" stroke-width=".9" fill="none"/>'
    out += p.on_front(a, t0 - 0.16, 0, art)
    x, y = p.pos(2, t0 + 0.1, 42)
    return out + flag(x, y) + "".join(p.tree(s, 0.18, 0.75) for s in (0.3, 0.9, 3.1, 3.7))


def opera(p):
    """Saigon Opera House (Municipal Theatre). 3 blocks."""
    wall, shade, trim = "#f0dcc0", "#b59c7c", "#fffaf0"
    out = p.floor(0.1, 2.9, 0, 2.5, "#666e79") + p.tree(0.35, 1.9) + p.tree(0.3, 1.1)
    a, b, f = 0.5, 2.3, 0.6
    out += p.side(b, f, 2.4, 0, 27, shade) + p.nave(a, b, f, 2.4, 27, 40, wall, "#7d6a66")
    out += p.on_side(b, f + 0.15, 0, "".join(arch(i * 9 + 2, 5, 15, LIT, -5) for i in range(4)) + '<path d="M0-25H39v-2H0z" fill="#d8c6a8"/>')
    out += p.front(a, b, f, 0, 27, wall)
    w = (b - a) * 24
    art = f'<path d="M0-26H{w:g}v-2H0z" fill="{trim}"/>' + "".join(arch(x, 4.5, 12, LIT, -6) for x in (2, w - 6.5))
    # grand arch with its sculpted fan
    c = w / 2
    art += f'<path d="M{c - 15:g} 0V-27a15 15 0 0 1 30 0V0z" fill="{trim}"/><path d="M{c - 12.5:g} 0V-27a12.500 12.500 0 0 1 25 0V0z" fill="#8a6a52"/><path d="M{c - 11:g}-20.500v-6.500a11 11 0 0 1 22 0v6.500z" fill="{LIT}"/>'
    art += f'<path d="M{c:g}-21L{c - 9:g}-31M{c:g}-21L{c - 5:g}-36M{c:g}-21V-38M{c:g}-21L{c + 5:g}-36M{c:g}-21L{c + 9:g}-31" stroke="{trim}" stroke-width="1"/>'
    art += "".join(arch(c - 10.5 + i * 7.5, 6, 17, LIT) + arch(c - 9.5 + i * 7.5, 4, 10, "#7a4a33") for i in range(3))
    art += "".join(f'<path d="M{c + dx:g} 0V-24" stroke="{trim}" stroke-width="2.400"/>' for dx in (-13.5, 13.5))
    art += "".join(f'<path d="M{c + dx - 1.3:g}-26q1.300-10 2.600 0z" fill="#fff"/>' for dx in (-18, 18))
    out += p.on_front(a, f, 0, art)
    for i in range(3):
        out += p.solid(a + 0.25, b - 0.25, f - 0.12 * (3 - i), f, 0, 1.2 * (i + 1), ("#d9cbb2", "#a8987c", "#e9dcc4"))
    x, y = p.pos((a + b) / 2, f + 0.1, 39)
    return out + flag(x, y) + p.tree(2.65, 1.9) + p.tree(2.65, 1.1) + p.tree(2.65, 0.3, 0.8)


def palace(p):
    """Independence Palace behind its round lawn. 5 blocks."""
    wall, shade, dark = "#f4f2ea", "#aeb2ae", "#56606b"
    out = p.floor(0.05, 4.95, 0, 2.55, "#35594a") + "".join(p.tree(s, 2.4, 1.1) for s in (0.3, 0.9, 4.1, 4.7))
    s0, s1, t0, t1 = 0.45, 4.55, 1.25, 2.15
    out += p.solid(s0, s1, t0, t1, 0, 28, (dark, "#48515b", "#c9cbc4"))
    w, d = (s1 - s0) * 24, (t1 - t0) * 24
    slabs = "".join(f"M-2{-z:g}H{{0:g}}v-2.600H-2z" for z in (0, 9, 18, 27))
    bays = "".join(f'<path d="M{i * 7.03 + 1.6:g}{-z - 2.6:g}h4.800v-6.200h-4.800z" fill="{LIT if (i * 5 + z) % 7 else "#8a7a5c"}"/>' for z in (0, 9, 18) for i in range(14))
    fins = "".join(f'<path d="M{i * 7.03:g} 0V-28" stroke="{wall}" stroke-width="1.300"/>' for i in range(15))
    out += p.on_side(s1, t0, 0, f'<path d="{slabs.format(d + 1)}" fill="{shade}"/>' + "".join(f'<path d="M{i * 7:g} 0V-28" stroke="{shade}" stroke-width="1.300"/>' for i in range(4)))
    out += p.on_front(s0, t0, 0, bays + fins + f'<path d="{slabs.format(w + 1)}" fill="{wall}"/>')
    # raised centre with the entrance
    a, b = 1.95, 3.05
    out += p.solid(a, b, t0 - 0.14, t0 + 0.35, 0, 31, (wall, shade, "#d9dad3"))
    c = (b - a) * 24
    out += p.on_front(a, t0 - 0.14, 0, f'<path d="M3 0V-8H{c - 3:g}V0z" fill="#7a4a33"/><path d="M5 0V-7H{c - 5:g}V0z" fill="{LIT}"/>' + "".join(f'<path d="M{4 + i * 4:g}-11V-28" stroke="#8f9690" stroke-width="2"/>' for i in range(6)))
    out += p.solid(a + 0.1, b - 0.1, t0 + 0.1, t0 + 0.6, 31, 38, ("#e6e4da", "#a3a7a2", "#c9cbc4"))
    x, y = p.pos(2.5, t0 + 0.3, 38)
    out += flag(x, y)
    # lawn, drive and fountain
    x, y = p.pos(2.5, 0.55)
    turn = f'transform="matrix(24 12 -24 12 {x:g} {y:g})"'
    out += f'<ellipse {turn} rx="1.500" ry=".500" fill="#7b838c"/><ellipse {turn} rx="1.300" ry=".360" fill="#4b8a5a"/><ellipse {turn} rx=".300" ry=".200" fill="#4a90b8"/>'
    out += f'<path class="w" d="M{x:g} {y:g}q-4-16-8-1M{x:g} {y:g}q4-16 8-1M{x:g} {y:g}v-13" fill="none" stroke="#cfeaff" stroke-width="1"/>'
    return out + "".join(p.tree(s, 0.25, 0.85) for s in (0.3, 0.75, 4.3, 4.75))


def ben_thanh(p):
    """Ben Thanh market with its clock tower. 3 blocks."""
    wall, shade, trim, red = "#f0cd8c", "#b08f55", "#fff3d4", ("#b5533f", "#85392b")
    out = p.floor(0.05, 2.95, 0, 2.5, "#666e79")
    for t0, t1 in ((1.45, 2.3), (0.55, 1.45)):
        out += p.solid(0.2, 2.8, t0, t1, 0, 15, (wall, shade, red[1])) + p.hip(0.14, 2.86, t0 - 0.06, t1 + 0.03, 15, 26, 0.12, red)
    out += p.on_front(0.2, 0.55, 0, "".join(f'<path d="M{i * 7.7 + 1:g} 0v-9h5.700v9z" fill="{LIT}"/><path d="M{i * 7.7 + .4:g}-9l1-3h5l1 3z" fill="{c}"/>' for i, c in enumerate(["#4f9a68", "#e4574f", "#4fa3e4", "", "", "#f0c24a", "#4f9a68", "#e4574f"]) if c))
    a, b, f = 1.13, 1.87, 0.34
    out += p.solid(a, b, f, f + 0.74, 0, 44, (wall, shade, trim))
    w = (b - a) * 24
    art = f'<path d="M0-20H{w:g}v-2H0zM0-42H{w:g}v-2.500H0z" fill="{trim}"/>' + arch(w / 2 - 5.5, 11, 17, trim) + arch(w / 2 - 4.3, 8.6, 15.5, "#6b4630") + f'<circle cx="{w / 2:g}" cy="-32" r="6.200" fill="{trim}"/><circle cx="{w / 2:g}" cy="-32" r="5" fill="#fff"/><path d="M{w / 2:g}-35.500v3.500l2.800 1.500" stroke="#26303c" stroke-width="1.100" fill="none"/>'
    out += p.on_front(a, f, 0, art) + p.on_side(b, f, 0, f'<circle cx="{w / 2:g}" cy="-32" r="5" fill="#e9e2d0"/><path d="M{w / 2:g}-35v3l-2.500 1" stroke="#26303c" stroke-width="1" fill="none"/><path d="M0-42H{w:g}v-2.500H0z" fill="#cbb98f"/>')
    out += p.spire(a - 0.08, b + 0.08, f - 0.08, f + 0.82, 44.5, 58, red)
    return out + p.tree(0.35, 0.15, 0.8) + p.tree(2.7, 0.15, 0.8)


def dragon_wharf(p):
    """Nha Rong wharf, with two dragons on the roof. 3 blocks."""
    wall, shade, trim, tile = "#c9705a", "#8f4a3a", "#f6e6c8", ("#96503c", "#6b3529")
    out = p.floor(0.05, 2.95, 0, 2.5, "#4b6a55") + p.tree(0.3, 2.3) + p.tree(1, 2.4)
    s0, s1, t0, t1 = 0.3, 2.7, 0.6, 1.9
    out += p.solid(s0, s1, t0, t1, 0, 24, (wall, shade, tile[1]))
    w, d = (s1 - s0) * 24, (t1 - t0) * 24
    out += p.on_front(s0, t0, 0, "".join(arch(i * 8.1 + 1.6, 5.4, 9.5, "#6b3326" if i != 3 else LIT) + arch(i * 8.1 + 1.9, 4.8, 8.5, LIT, -12.5) for i in range(7)) + f'<path d="M0-10.500H{w:g}v-1.800H0zM0-22.500H{w:g}v-1.800H0z" fill="{trim}"/>')
    out += p.on_side(s1, t0, 0, "".join(arch(i * 9 + 3, 5, 9, "#57281d") + arch(i * 9 + 3, 5, 8.5, LIT, -12.5) for i in range(3)) + f'<path d="M0-10.500H{d:g}v-1.800H0zM0-22.500H{d:g}v-1.800H0z" fill="#cbb594"/>')
    out += p.hip(s0 - 0.1, s1 + 0.1, t0 - 0.1, t1 + 0.05, 24, 39, 0.5, tile)
    ridge = 0.5 * (t0 + t1) - 0.02
    length = (s1 - s0 + 0.2 - 1.0) * 24
    wave = "M1-1q3-7 6-2t6-1t5 0"
    dragons = f'<path d="M0 0H{length:g}" stroke="{trim}" stroke-width="2"/><g fill="none" stroke="#7fd0a0" stroke-width="2.200" stroke-linecap="round"><path d="{wave}"/><path transform="translate({length:g} 0) scale(-1 1)" d="{wave}"/></g><circle cx="{length / 2:g}" cy="-4" r="2.600" fill="#ffcf5a"/>'
    out += p.on_front(s0 + 0.4, ridge, 39, dragons)
    x, y = p.pos(0.55, 0.25)
    return out + flag(x, y) + p.tree(1.2, 0.2, 0.8) + p.tree(1.9, 0.2, 0.8) + p.tree(2.6, 0.2, 0.8)


# letter in saigon.STREET: (drawing, blocks along the street)
LANDMARKS = {
    "X": (bitexco, 2),
    "D": (cathedral, 3),
    "O": (post_office, 4),
    "S": (opera, 3),
    "I": (palace, 5),
    "M": (ben_thanh, 3),
    "R": (dragon_wharf, 3),
}
