"""v1.8.01 (CPA_own): the BMW navigation's position (52/00 fkt 27b) and the position shown without a route (hud.h posSeen,
addrStep), the owner's Test: street texts (streettest) and rghook's iAP2 message lines, on test_hud_6wb_path.py's fake cluster."""
import importlib.util
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p6', ROOT / 'tests' / 'test_hud_6wb_path.py')
p6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p6)
EXTRA = r"""
    else if (!strcmp(cmd, "car6")) { g_car = kCar6wbHud; g_hostOf[1] = 0x0102; g_mirror = 1; use6wb("test"); }
    else if (!strcmp(cmd, "mark")) printf("MARK\n");
    else if (!strcmp(cmd, "pos")) {  // pos <hex bytes>: a 27b status from 52/00 (200d) to the HMI (2022)
      unsigned char d[200]; unsigned n = 0; const char *q = line + 3;
      while (*q && n < sizeof d) { unsigned v; int k; if (sscanf(q, " %x%n", &v, &k) != 1) break; d[n++] = (unsigned char)v; q += k; }
      inject(0x52, 0, 0x200d, 0x2022, 0x27b, 0xC, d, n);
    }
    else if (!strcmp(cmd, "addr")) { addrStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "cdraw")) { Guide g = scGuide(1, false); drawManeuver(g, "650", "m", 0); printf("SCENE\n"); }
    else if (!strcmp(cmd, "cclr")) { drawClear(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "chold")) { g_barMs = nowMs() ? nowMs() : 1; }
    else if (!strcmp(cmd, "cunhold")) { g_barMs = 0; g_tailFrom = 0; }
    else if (!strcmp(cmd, "redo")) redrawSoon();
    else if (!strcmp(cmd, "own")) g_posOwn = a != 0;
    else if (!strcmp(cmd, "listen")) g_listenOnly = a != 0;
    else if (!strcmp(cmd, "forget")) { memset(&g_pos, 0, sizeof g_pos); g_posSeq = 0; }
    else if (!strcmp(cmd, "navdev")) g_navDev = 0x200d;
    else if (!strcmp(cmd, "sttask")) { g_scKind = 6; g_scStep = 0; g_scAt = 1; scriptStep(); printf("SCENE\n"); }
    else if (!strcmp(cmd, "scstep")) { u32 s0 = g_scStep, a0 = g_scAt; bool r = scriptStep(); if (g_scStep != s0 || (a0 && !g_scAt)) printf("SCENE\n"); printf("RUN %d\n", r); }
"""
F, STREET, DIST, UNIT = 0x17, 0x1A, 0x1B, 0x1C
DOT = ' · '


def pos_bytes(*fields):
    return '02 ' + ' '.join('%02x' % b for b in '\n'.join(fields).encode()) + ' 00'


def text_of(d):
    """a SetText's text (codings 00 UTF-16BE, 01 ISO-8859-15, 02 UTF-8)"""
    c, b = d[2], bytes(d[3:])
    if c == 0:
        b = b[:-2] if b.endswith(b'\0\0') else b
        return b.decode('utf-16-be')
    b = b.rstrip(b'\0')
    return b.decode('utf-8') if c == 2 else b.decode('latin-1')


class HudV1801(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-v1801-')
        d = Path(cls.tmp.name)
        cls.posfile = d / 'pos'
        h = p6.HARNESS
        anchor = '    else if (!strcmp(cmd, "shown"))'
        assert anchor in h
        (d / 'h.cpp').write_text(h.replace(anchor, EXTRA + anchor, 1).replace('char line[256]', 'char line[1024]'))
        cls.exe = d / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % d, '-DHUD_PPS="%s/routeguidance"' % d,
                        '-DHUD_POS="%s"' % cls.posfile, '-I', str(ROOT), '-I', str(ROOT / 'src'), '-o', str(cls.exe), str(d / 'h.cpp')],
                       check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        if self.posfile.exists():
            self.posfile.unlink()

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input='\n'.join(cmds) + '\n', capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def scenes(self, *cmds):
        out = self.run_h('clock 20000', 'car6', 'mark', *cmds)
        out = out[out.index('MARK') + 1:]
        parts, cur = [], []
        for l in out:
            if l == 'SCENE':
                parts.append([(i, f, d) for _, i, f, d in p6.Hud6wbPath.calls(cur)])
                cur = []
            elif not l.startswith('RUN'):
                cur.append(l)
        return parts, out

    @staticmethod
    def texts(calls, inst, h):
        return [text_of(d) for i, f, d in calls if f == 0x210 and i == inst and d[1] == h]

    def test_position_line_and_file(self):
        """a 27b: one readable line (always), the fields kept; the file written by the menu's listener only"""
        _, out = self.scenes('pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로12번길'))
        self.assertFalse(self.posfile.exists())  # mm-ipod's worker: not written
        _, out = self.scenes('listen 1', 'pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로12번길'))
        lines = [l for l in out if 'v1.8.01 BMW position' in l]
        self.assertEqual(len(lines), 1, out)
        self.assertIn('가나 | 가나구 | 가나다동 | 가나로12번길', lines[0])
        self.assertEqual(self.posfile.read_text(), 'pos1\n가나\n가나구\n가나다동\n가나로12번길\n.\n')
        _, out = self.scenes('listen 1', 'pos 02 00')
        self.assertIn('(empty)', [l for l in out if 'BMW position' in l][0])
        self.assertEqual(self.posfile.read_text(), 'pos1\n.\n')

    def test_shown_without_route(self):
        """dong · road in the street line on both terminals, the panel shown, c07 and the texts again (the HUD's shift), the
        distance and unit empty; a new road: the street line only; no road: the dong alone; empty: the panel hidden"""
        sc, out = self.scenes('pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로12번길'), 'addr',
                              'pos ' + pos_bytes('가나', '가나구', '가나다동', '다라로'), 'addr', 'addr',
                              'pos ' + pos_bytes('가나', '가나구', '가나다동'), 'addr',
                              'pos 02 00', 'addr')
        first = sc[0]
        for inst in (0, 2):
            self.assertIn('가나다동' + DOT + '가나로12번길', self.texts(first, inst, STREET))
            self.assertIn('', self.texts(first, inst, DIST))
            self.assertIn((F, 1), [(d[1], d[2]) for i, f, d in first if f == 0x204 and i == inst])
        c07 = [k for k, (i, f, d) in enumerate(first) if f == 0xC07]
        self.assertEqual([(first[k][0], bytes(first[k][2])) for k in c07], [(2, b'\x00\x26\x00\x17\x02')])
        self.assertEqual([d[1] for i, f, d in first[c07[0]:] if f == 0x210 and i == 2], [STREET, UNIT, DIST])
        self.assertFalse([1 for i, f, d in first if f == 0x21D])  # no picture
        # a new road: one text, no c07
        self.assertEqual([(i, f, d[1]) for i, f, d in sc[1]], [(0, 0x210, STREET), (2, 0x210, STREET)])
        self.assertEqual(self.texts(sc[1], 2, STREET), ['가나다동' + DOT + '다라로'])
        self.assertEqual(sc[2], [])  # nothing new: nothing sent
        self.assertEqual(self.texts(sc[3], 0, STREET), ['가나다동'])
        self.assertIn((F, 0), [(d[1], d[2]) for i, f, d in sc[4] if f == 0x204 and i == 0])
        self.assertIn('position hidden', '\n'.join(out))

    def test_from_the_file_until_its_own(self):
        """before a 27b of its own, the worker shows the other process's (the menu's listener, from the boot)"""
        self.posfile.write_text('pos1\n가나\n가나구\n가나다동\n가나로\n.\n')
        sc, _ = self.scenes('forget', 'own 0', 'addr')
        self.assertIn('가나다동' + DOT + '가나로', self.texts(sc[0], 0, STREET))
        self.posfile.write_text('pos1\n가나\n')  # being written: not whole, not used
        sc, _ = self.scenes('forget', 'own 0', 'addr')
        self.assertEqual(sc[0], [])

    def test_route_takes_over_and_back(self):
        """a CarPlay route's first picture replaces it (with its own c07 fix); after the route's clear it is shown again"""
        sc, _ = self.scenes('pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로'), 'addr', 'cdraw', 'cclr', 'addr')
        self.assertEqual(len([1 for i, f, d in sc[1] if f == 0xC07]), 1)
        self.assertTrue([1 for i, f, d in sc[1] if f == 0x21D])
        self.assertIn('가나다동' + DOT + '가나로', self.texts(sc[3], 2, STREET))
        self.assertEqual(len([1 for i, f, d in sc[3] if f == 0xC07]), 1)

    def test_camera_warning(self):
        """during a warning: the cluster only, no c07; when it is over (redrawSoon): all again on both"""
        sc, _ = self.scenes('pos ' + pos_bytes('가나', '가나구', '가나다동', '가나로'), 'chold', 'addr',
                            'pos ' + pos_bytes('가나', '가나구', '가나다동', '다라로'), 'addr', 'cunhold', 'redo', 'addr')
        self.assertFalse([1 for i, f, d in sc[0] + sc[1] if i == 2])
        self.assertFalse([1 for i, f, d in sc[0] if f == 0xC07])
        self.assertIn('가나다동' + DOT + '다라로', self.texts(sc[2], 2, STREET))
        self.assertEqual(len([1 for i, f, d in sc[2] if f == 0xC07]), 1)

    def test_street_texts(self):
        """Test: street texts: 39 numbered scenes on both terminals, Get 52/00 27b at the end, then cleared"""
        src = (ROOT / 'src' / 'hud.h').read_text()
        body = re.search(r'const StScene kSt\[\] = \{(.*?)\n\};', src, re.S).group(1)
        labels = [int(x) for x in re.findall(r'^\s*\{(\d+), \d', body, re.M)]
        self.assertEqual(labels, list(range(1, 40)))
        cmds, t = ['navdev', 'sttask'], 20000
        for k in range(len(labels)):
            t += 7000
            cmds += ['clock %d' % t, 'scstep']
        sc, out = self.scenes(*cmds)
        text = '\n'.join(out)
        self.assertIn('test street texts: over', text)
        self.assertIn('step 33: street "가나 가나구 가나다동 · 가나로12번길"', text)
        self.assertIn('step 34: street "가나구 가나다동 · 가나로12번길"', text)
        for inst in (0, 2):
            self.assertIn((F, 1), [(d[1], d[2]) for i, f, d in sc[0] if f == 0x204 and i == inst])
        self.assertIn('ABC', self.texts(sc[1], 0, DIST))  # step 2
        self.assertIn('동', self.texts(sc[9], 2, UNIT))  # step 10
        get = [(i, f, d) for i, f, d in sc[38] if f == 0x27B]
        self.assertEqual(len(get), 1)
        self.assertIn('Get 52/00 fkt 27b sent to device 200d: 1', text)


class RghookIap2Lines(unittest.TestCase):
    def test_source(self):
        """every control message with debug_log, its time, 10 MB cap; the first 3 of each id with 64 bytes"""
        src = (ROOT / 'src' / 'rghook.c').read_text()
        self.assertIn('#define kMidMax (10ul << 20)', src)
        self.assertNotIn('nlogged >= 400', src)
        self.assertIn('"%u.%03u iap2 %s %04x len %u"', src)
        self.assertIn('u32 m = ml < 64 ? ml : 64;', src)
        self.assertIn('shown < 3', src)


if __name__ == '__main__':
    unittest.main()
