"""Small helpers for drawing 2:1 isometric shapes as SVG paths."""
import base64
import os
import re


def poly(points, fill):
    return f'<path d="M{"L".join(f"{x:g} {y:g}" for x, y in points)}z" fill="{fill}"/>'


def panel(x, y, side, width, height, fill, extra=""):
    """A flat shape on a wall. It starts at (x, y) and runs away from the front corner."""
    return f'<path d="M{x:g} {y:g}l{side * width:g} {-width / 2:g}v{-height:g}l{-side * width:g} {width / 2:g}z" fill="{fill}"{extra}/>'


def block(x, y, left, right, height, colors, roof="#3a424e"):
    """A building whose front corner stands at (x, y), with its own width on each side."""
    top = y - height
    return (
        panel(x, y, -1, left, height, colors[0])
        + panel(x, y, 1, right, height, colors[1])
        + poly([(x, top), (x - left, top - left / 2), (x - left + right, top - (left + right) / 2), (x + right, top - right / 2)], roof)
    )


def box(x, y, half, height, colors, roof="#3a424e"):
    return block(x, y, half, half, height, colors, roof)


def flat(x, y, half, fill):
    """A horizontal diamond whose front corner is (x, y)."""
    return poly([(x - half, y - half / 2), (x, y - half), (x + half, y - half / 2), (x, y)], fill)


def on_left_wall(x, y, art):
    """Flat artwork on a left-facing wall. Its origin is (x, y), x runs along the wall."""
    return f'<g transform="matrix(1 .5 0 1 {x:g} {y:g})">{art}</g>'


def sign(x, y, width, height, text, background, color, extra=""):
    """A lettered board facing the street. (x, y) is its lower left corner."""
    return on_left_wall(
        x,
        y,
        f'<path d="M0 0V{-height:g}H{width:g}V0z" fill="{background}"/>'
        f'<text x="{width / 2:g}" y="{-height * 0.22:g}" font-size="{height * 0.82:g}" textLength="{width - 4:g}" '
        f'lengthAdjust="spacingAndGlyphs" class="t" fill="{color}"{extra}>{text}</text>',
    )


def art(name):
    """The contents of a drawing in the art folder."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", name), encoding="utf-8") as f:
        return re.search(r"<svg[^>]*>(.*)</svg>", f.read(), re.S)[1].strip()


def picture(name):
    """A WebP picture from the art folder as a data address, because an SVG inside a README cannot load other files."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", name), "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode()
