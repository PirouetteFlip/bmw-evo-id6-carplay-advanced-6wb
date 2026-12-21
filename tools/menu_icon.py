#!/usr/bin/env python3
"""Draws src/menu_icon.png: the 63 x 54 gear (white outline, transparent) in front of the "CarPlay Advanced Settings" row (v2.2).
Needs cairocffi (a developer tool; build.sh only zips the finished PNG). Usage: python3 tools/menu_icon.py [out.png]"""
import math, sys
import cairocffi as c

W, H = 63, 54


def gear_path(ctx, cx, cy, big, small, teeth, tip, base):
    """A gear with `teeth` flat-topped teeth: tip / base are the tooth's half-angles (radians) at the outer / inner radius."""
    step = 2 * math.pi / teeth
    for k in range(teeth):
        a = k * step - math.pi / 2
        pts = ((a - base, small), (a - tip, big), (a + tip, big), (a + base, small))
        for i, (ang, rad) in enumerate(pts):
            (ctx.move_to if (k == 0 and i == 0) else ctx.line_to)(cx + rad * math.cos(ang), cy + rad * math.sin(ang))
        nxt = (k + 1) * step - math.pi / 2 - base
        ctx.arc(cx, cy, small, a + base, nxt)
    ctx.close_path()


def draw():
    s = c.ImageSurface(c.FORMAT_ARGB32, W, H)
    x = c.Context(s)
    x.set_source_rgb(1, 1, 1)
    x.set_line_width(4.2)
    x.set_line_join(c.LINE_JOIN_ROUND)
    gear_path(x, W / 2, H / 2, 23.5, 17.5, 6, .17, .30)
    x.stroke()
    x.arc(W / 2, H / 2, 8, 0, 2 * math.pi)
    x.stroke()
    return s


if __name__ == '__main__':
    draw().write_to_png(sys.argv[1] if len(sys.argv) > 1 else 'src/menu_icon.png')
