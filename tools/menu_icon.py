#!/usr/bin/env python3
"""Draws the 63 x 54 icons (white outline, transparent) in front of our Media/Radio rows: src/menu_icon.png, the gear of "CarPlay Advanced
Settings" (v2.2), and src/menu_icon_home.png, the house of "CarPlay Home" (v2.4). v2.4: as the stock icons beside them, about 39 px and
thin lines (the gear was 51 px with 4.2 px lines).
Needs cairocffi (a developer tool; build.sh only zips the finished PNG). Usage: python3 tools/menu_icon.py"""
import math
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


LINE = 2.7


def canvas():
    s = c.ImageSurface(c.FORMAT_ARGB32, W, H)
    x = c.Context(s)
    x.set_source_rgb(1, 1, 1)
    x.set_line_width(LINE)
    x.set_line_join(c.LINE_JOIN_ROUND)
    x.set_line_cap(c.LINE_CAP_ROUND)
    return s, x


def gear():
    s, x = canvas()
    gear_path(x, W / 2, H / 2, 18.4, 13.8, 6, .17, .30)
    x.stroke()
    x.arc(W / 2, H / 2, 6.2, 0, 2 * math.pi)
    x.stroke()
    return s


def house():
    s, x = canvas()
    cx = W / 2
    x.move_to(cx - 18, 27)  # the roof, over the walls
    x.line_to(cx, 10.5)
    x.line_to(cx + 18, 27)
    x.stroke()
    x.move_to(cx - 13.2, 23.5)
    x.line_to(cx - 13.2, 43.5)
    x.line_to(cx + 13.2, 43.5)
    x.line_to(cx + 13.2, 23.5)
    x.stroke()
    x.move_to(cx - 4.6, 43.5)  # the door
    x.line_to(cx - 4.6, 32)
    x.line_to(cx + 4.6, 32)
    x.line_to(cx + 4.6, 43.5)
    x.stroke()
    return s


if __name__ == '__main__':
    gear().write_to_png('src/menu_icon.png')
    house().write_to_png('src/menu_icon_home.png')
