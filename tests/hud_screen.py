"""A head-up display for the tests of v2.4's extended bitmap: it keeps what the harness's calls to 82/02 leave in cells 44, 45 and 39 and
draws them together. Coordinates are cell 44's; a cell's picture goes where its C05 position says and covers what was there."""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools' / 'art'))
import bm_test  # noqa: E402

ORIGIN = {0x2c: (0, 0), 0x2d: (0, 0), 0x27: (-66, -27), 0x28: (-66, -27)}


class Screen:
    def __init__(self, x0=-66, y0=0, w=250, h=89):
        self.box = (x0, y0, w, h)
        self.cell = {c: Image.new('RGBA', (700, 400)) for c in ORIGIN}   # (0, 0) of the cell at (200, 100)
        self.on = {c: False for c in ORIGIN}
        self.parts, self.sizes, self.last = {}, [], None   # sizes: (cell, x, y, w, h, bytes) of every picture put in

    def feed(self, out):
        """the harness's output lines, in order; -> self"""
        for l in out.splitlines():
            t = l.split()
            if l.startswith('C05F '):
                self.c05(bytes.fromhex(t[1]))
            elif len(t) > 5 and t[1:3] == ['82', '02'] and t[3] in ('204', '220'):
                c = int(t[4] + t[5], 16)
                if c in self.on:
                    if t[3] == '204':
                        self.on[c] = t[6] == '01'
                    else:
                        self.cell[c] = Image.new('RGBA', (700, 400))
        return self

    def c05(self, d):
        c, k, n = d[0] << 8 | d[1], d[7], d[8]
        if c not in self.cell:
            return
        self.parts[c] = d[10:] if k == 1 else self.parts[c] + d[10:]
        if k < n:
            return
        x, y = [v - 65536 if v > 32767 else v for v in (d[2] << 8 | d[3], d[4] << 8 | d[5])]
        im = bm_test.unrle32(self.parts[c])
        self.cell[c].paste(im, (200 + x, 100 + y))
        self.sizes.append((c, x, y, im.width, im.height, len(self.parts[c])))

    def picture(self):
        x0, y0, w, h = self.box
        o = Image.new('RGBA', (w, h))
        for c in (0x2d, 0x2c, 0x27, 0x28):
            if self.on[c]:
                cx, cy = ORIGIN[c]
                a = 200 + x0 - cx, 100 + y0 - cy
                o.alpha_composite(self.cell[c].crop((a[0], a[1], a[0] + w, a[1] + h)))
        return o
