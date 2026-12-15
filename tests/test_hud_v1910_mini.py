"""v1.9.10 MINI port (shinjy0720/MINI-Custom-App-Installer, by permission): src/hud.h with car type "MINI" and a 120 x 72 picture
buffer (miniHud): the turn picture at the HUD's own pixels in the middle of the buffer, the lanes in the lane cells 9 / 10 (y 73..90,
squeezed into rows 1..16), the distance bar 0x16 within 500 m (229 once, then 227 with ending byte 02), the compass's card and tape,
the position screen on (not the route's texts), another client's text over ours seen (the copy of one of ours not). "MINI + HUD" and
a MINI with another picture size: none of it. Built for the computer with the DSI stream stubbed (the harness of test_hud_issue45)."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARNESS = r'''
#include <cstdio>
#include <cstdlib>
#include <cstring>
extern "C" {
int open(const char *, int, ...);
long read(int, void *, unsigned long);
long write(int, const void *, unsigned long);
int close(int);
int unlink(const char *);
int usleep(unsigned) { return 0; }
}
#include "src/hud.h"
using namespace hud;
static unsigned g_id;
unsigned char g_lastTxt[64]; unsigned g_lastTxtN;
// 1 an F54-like terminal: answers with 0 (sizes in the [h] form: 120 x 72 for 5..8), refuses 4 with code 41
// 5 silent with 0 (the call comes back on MOST, no answer at all), answers with 4 (as model 1)
// 6 silent with 0 and with 4 (the F56 of issue #41 drew with 4 and answered nothing)
// 7 answers the size question with 0, silent for the drawing calls with 0; answers 4
static int g_model = 1;
static int g_noEcho;  // our calls do not come back (no proof that they went out)
static void inject(unsigned tx, unsigned char fb, unsigned char inst, unsigned short src, unsigned short dst, unsigned short fkt,
                   unsigned char op, const unsigned char *d, unsigned n, unsigned vt = 2, unsigned vv = 0) {
  static unsigned char m[400];
  memset(m, 0, sizeof m);
  m[0] = (unsigned char)tx;
  m[4] = (unsigned char)vt;
  m[8] = (unsigned char)vv;
  m[12] = (unsigned char)dst; m[13] = (unsigned char)(dst >> 8);
  m[14] = (unsigned char)src; m[15] = (unsigned char)(src >> 8);
  m[16] = fb; m[17] = inst; m[18] = (unsigned char)fkt; m[19] = (unsigned char)(fkt >> 8); m[20] = op;
  m[28] = (unsigned char)n; m[29] = (unsigned char)(n >> 8);
  memcpy(m + 32, d, n);
  static char is[0x50];
  memset(is, 0, sizeof is);
  *(unsigned *)(is + 0x48) = kInfoMessage;
  *(unsigned *)(is + 0x08) = 32 + n;
  *(const unsigned char **)(is + 0x10) = m;
  onData(0, is);
}
// the MOST registry: HUDTerminal 82/00 and 82/02 at the devices given (0: not there)
static void registry(unsigned short d0, unsigned short d2) {
  static unsigned char m[64];
  memset(m, 0, sizeof m);
  unsigned cnt = 0;
  unsigned char *e = m + 4;
  if (d0) { e[0] = (unsigned char)d0; e[1] = (unsigned char)(d0 >> 8); e[2] = 0x00; e[3] = 0x82; e += 4; cnt++; }
  if (d2) { e[0] = (unsigned char)d2; e[1] = (unsigned char)(d2 >> 8); e[2] = 0x02; e[3] = 0x82; e += 4; cnt++; }
  m[0] = (unsigned char)cnt;
  static char is[0x50];
  memset(is, 0, sizeof is);
  *(unsigned *)(is + 0x48) = kAttrRegistry;
  *(unsigned *)(is + 0x08) = (unsigned)(e - m);
  *(const unsigned char **)(is + 0x10) = m;
  onData(0, is);
}
static void sCtor(void *, void *, void *, int, unsigned, unsigned, unsigned id, const void *, const void *, int) { g_id = id; }
static void sWrite(void *, const void *pv, unsigned n) {
  const unsigned char *p = (const unsigned char *)pv;
  if (g_id != kReqProcessMessage || n < 36) return;
  unsigned tx = p[4] | p[5] << 8;
  unsigned short dst = p[16] | p[17] << 8;
  unsigned char fb = p[20], inst = p[21];
  unsigned short fkt = p[22] | p[23] << 8;
  unsigned dn = p[32] | p[33] << 8 | p[34] << 16 | (unsigned)p[35] << 24;
  const unsigned char *d = p + 36;
  if (fkt == 0x210 && dn < 64) { memcpy(g_lastTxt, d, dn); g_lastTxtN = dn; }
  printf("%u %02x %02x %03x", tx, fb, inst, fkt);
  for (unsigned i = 0; i < dn && 36 + i < n; i++) printf(" %02x", d[i]);
  printf("\n");
  if (fb != 0x82) return;
  if (!g_noEcho)
    inject(0, 0x82, inst, 0x2000, dst, fkt, 6, d, dn);  // the call itself, back to every subscriber with the head unit's address
  unsigned h = dn >= 2 ? (unsigned)(d[0] << 8 | d[1]) : 0;
  bool silent = (g_model == 5 && tx == 0) || g_model == 6 || (g_model == 7 && tx == 0 && fkt != 0xC04);
  if (silent) return;
  if (g_model == 1 && tx == 4) {
    const unsigned char e[3] = { d[0], d[1], 0x41 };
    inject(0, 0x82, inst, dst, g_self, fkt, 9, e, 3);
    return;
  }
  if (fkt == 0xC04) {
    if (dn == 3) {
      const unsigned char e[3] = { d[0], d[1], 0x05 };  // the [h][01] form: invalid length, as the F54
      inject(0, 0x82, inst, dst, g_self, fkt, 9, e, 3);
      return;
    }
    unsigned w = h >= 5 && h <= 8 ? 120 : 0, ht = h >= 5 && h <= 8 ? 72 : 0;
    const unsigned char a[6] = { d[0], d[1], (unsigned char)(w >> 8), (unsigned char)w, (unsigned char)(ht >> 8), (unsigned char)ht };
    inject(0, 0x82, inst, dst, g_self, fkt, 0xD, a, 6);
    return;
  }
  inject(0, 0x82, inst, dst, g_self, fkt, 0xD, d, dn < 8 ? dn : 8);
}
static int sSend(void *, int) { return 0; }
static void sDtor(void *) {}
static void logLine(const char *m) { printf("# %s\n", m); }
static void state() {
  printf("STATE tx %u fixed %d switches %u taken %u t41 %u other %u echoes %u car %d box %d inst %u host %u mirror %d mfixed %d "
         "ifixed %d mhost %u\n", g_tx, g_txFixed, g_txSwitches, g_txTaken, g_tx41, g_txOther, g_echoes, g_car, g_boxMode, g_inst,
         g_host, g_mirror, g_mirrorFixed, g_instFixed, mirrorHost());
}
int main() {
  g_log = logLine;
  S.streamCtor = sCtor; S.streamWrite = sWrite; S.streamSend = sSend; S.streamDtor = sDtor;
  static char cli[0x400];
  g_cli = cli; g_attached = 1; g_registered = 1; g_client = 7; g_self = 0x205b;
  g_amHost = 0x0100;
  g_concave = true;
  char line[256];
  while (fgets(line, sizeof line, stdin)) {
    line[strcspn(line, "\n")] = 0;
    char cmd[16] = ""; unsigned a = 0, b = 0;
    sscanf(line, "%15s %x %x", cmd, &a, &b);
    if (!strcmp(cmd, "clock")) g_fakeMs = (unsigned)strtoul(line + 6, 0, 10);
    else if (!strcmp(cmd, "model")) g_model = (int)a;
    else if (!strcmp(cmd, "noecho")) g_noEcho = 1;
    else if (!strcmp(cmd, "debug")) g_hudDebug = 1;
    else if (!strcmp(cmd, "registry")) { registry((unsigned short)a, (unsigned short)b); state(); }
    else if (!strcmp(cmd, "switches")) { chooseBox(); state(); }
    else if (!strcmp(cmd, "probeclear")) { readCar(); readInst(); readTx(); loadKept(); state(); }  // probe.cpp clearMost's steps
    else if (!strcmp(cmd, "clear")) { drawClear(); state(); }
    else if (!strcmp(cmd, "detect")) { detectLayout(); state(); }
    else if (!strcmp(cmd, "measure")) { measureBox(); state(); }
    else if (!strcmp(cmd, "first")) g_firstDone = true;
    else if (!strcmp(cmd, "silence")) { printf("SWITCHED %d\n", txSilence()); state(); }
    else if (!strcmp(cmd, "rule")) { printf("SWITCHED %d\n", txRule()); state(); }
    else if (!strcmp(cmd, "keep")) { txKeep(); state(); }
    else if (!strcmp(cmd, "status")) {  // a message of ours with a send status (variant value 5), seen with HUD debug log
      const unsigned char d[2] = { 0, 5 };
      inject(0, 0x82, 0, 0x2000, 0x0101, 0x220, 6, d, 2, 2, 5);
    } else if (!strcmp(cmd, "draw")) {
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = 3;
      copyS(g.road, sizeof g.road, "Main St");
      drawManeuver(g, "170", "m");
      state();
    } else if (!strcmp(cmd, "fit")) {
      fitBox(a, b);
      printf("MINI %d\n", miniHud());
    } else if (!strcmp(cmd, "lanes")) {  // a right turn 300 m ahead with the five-lane set
      static Guide g; pbLaneSet(g, 1); g.active = true; g.type = 2; g.dist = 300; g.index = 1;
      copyS(g.road, sizeof g.road, "Main St");
      drawManeuver(g, "300", "m");
      miniBar(g);
      state();
    } else if (!strcmp(cmd, "nolanes")) {
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = 1; g.dist = 900; g.index = 2;
      drawManeuver(g, "900", "m");
      miniBar(g);
      state();
    } else if (!strcmp(cmd, "compass")) {
      printf("SENT %u\n", cmpDraw(4, false, false));
    } else if (!strcmp(cmd, "addr")) {
      printf("ADDR %d ROUTETEXT %d\n", addrOn(), routeTextOn());
    } else if (!strcmp(cmd, "othertext")) {  // another client's street text: the answer to 200d
      const unsigned char d[6] = { 0, (unsigned char)hStreet, 0, 0x41, 0, 0 };
      inject(0, 0x82, 0, 0x0101, 0x200d, 0x210, 0xD, d, 6);
      printf("COVER %u\n", g_coverMs ? 1u : 0u);
    } else if (!strcmp(cmd, "ourcopy")) {  // the copy of the answer to one of our texts
      setText(hStreet, "Elm");
      g_coverMs = 0;
      unsigned char d[64]; unsigned n = 0;
      d[n++] = 0; d[n++] = (unsigned char)hStreet;
      // as setText builds it: the cell, then the text (whatever form): take the last 0x210 we sent
      extern unsigned char g_lastTxt[64]; extern unsigned g_lastTxtN;
      inject(0, 0x82, 0, 0x0101, 0x200d, 0x210, 0xD, g_lastTxt, g_lastTxtN);
      printf("COVER %u\n", g_coverMs ? 1u : 0u);
    }
    fflush(stdout);
  }
}
'''


class HudV1910Mini(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-1910-')
        cls.dir = Path(cls.tmp.name)
        (cls.dir / 'h.cpp').write_text(HARNESS)
        cls.exe = cls.dir / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % cls.dir,
                        '-DHUD_PPS="%s/routeguidance"' % cls.dir, '-DHUD_CMD="%s/hudcmd"' % cls.dir, '-I', str(ROOT), '-I',
                        str(ROOT / 'src'), '-o', str(cls.exe), str(cls.dir / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        for f in ('hud_tx', 'hud_car', 'hud_inst', 'hud_handles', 'hud_handles_2', 'hudcmd', 'hud_mini_lanes'):
            (self.dir / f).unlink(missing_ok=True)
        (self.dir / 'hud_tx_found').write_text('')

    def run_h(self, *cmds):
        r = subprocess.run([str(self.exe)], input='\n'.join(cmds) + '\n', capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    @staticmethod
    def calls(out, start=0):
        res = []
        for l in out[start:]:
            p = l.split()
            if len(p) >= 4 and p[0].isdigit() and len(p[1]) == 2 and len(p[2]) == 2 and len(p[3]) == 3:
                res.append((int(p[3], 16), bytes(int(x, 16) for x in p[4:])))
        return res

    def car(self, word):
        (self.dir / 'hud_car').write_text(word + '\n')

    @staticmethod
    def polys(calls, h):
        out = []
        for f, d in calls:
            if f == 0x21D and len(d) >= 6 and (d[0] << 8 | d[1]) == h:
                k = d[5]
                out.append([(d[6 + 4 * i] << 8 | d[7 + 4 * i], d[8 + 4 * i] << 8 | d[9 + 4 * i]) for i in range(k)])
        return out

    def drawn(self, out, after):
        i = max(n for n, l in enumerate(out) if l.startswith(after))
        return self.calls(out, i + 1)

    def test_mini_hud_pictures_lanes_bar(self):
        self.car('mini')
        out = self.run_h('switches', 'registry 0101 0', 'fit 50 30', 'fit 78 48', 'lanes')  # (hex) 80 x 48, then 120 x 72
        self.assertEqual([l for l in out if l.startswith('MINI ')], ['MINI 0', 'MINI 1'])
        c = self.calls(out, out.index('MINI 1'))
        pic = self.polys(c, 5) + self.polys(c, 6)
        self.assertTrue(pic)
        xs = [x for p in pic for x, _ in p]
        self.assertGreaterEqual(min(xs), 24)
        self.assertLessEqual(max(xs), 96)                      # the 72 px picture in the middle of 120
        lanes = self.polys(c, 9) + self.polys(c, 10)
        self.assertTrue(lanes)
        ys = [y for p in lanes for _, y in p]
        self.assertGreaterEqual(min(ys), 74)                   # row 1 of the cell (73 + 1): squeezed
        self.assertLessEqual(max(ys), 90)
        self.assertFalse([p for p in pic if min(y for _, y in p) >= 60])  # no lanes in the picture
        self.assertTrue([d for f, d in c if f == 0x229 and d[:2] == b'\x00\x16'])
        bar = [d for f, d in c if f == 0x227]
        self.assertEqual(bar[-1], bytes([0, 0x16, 0, 0, 0x01, 0x2C, 0x02]))  # 300 m, ours
        out = self.run_h('switches', 'registry 0101 0', 'fit 78 48', 'lanes', 'nolanes')
        st = [n for n, l in enumerate(out) if l.startswith('STATE ')]
        c = self.calls(out[:st[-1]], st[-2] + 1)               # the calls of "nolanes"
        self.assertTrue([f for f, d in c if f == 0x204 and d[:2] == b'\x00\x16' and d[2] == 0])  # 900 m: the bar hidden

    def test_v1911_no_size_answer_is_enough(self):
        # v1.9.11 (the owner, as shinjy0720's build): the car type MINI alone, without a size answer; 0 x 0 (no instance) too
        self.car('mini')
        out = self.run_h('switches', 'registry 0101 0', 'lanes', 'fit 0 0', 'addr')
        c = self.calls(out)
        self.assertTrue(self.polys(c, 9) + self.polys(c, 10))
        self.assertIn('ADDR 1 ROUTETEXT 0', out)

    def test_compass_and_position_screen(self):
        self.car('mini')
        out = self.run_h('switches', 'registry 0101 0', 'fit 78 48', 'addr', 'compass')
        self.assertIn('ADDR 1 ROUTETEXT 0', out)
        c = self.calls(out, [n for n, l in enumerate(out) if l.startswith('ADDR')][0])
        card = self.polys(c, 5) + self.polys(c, 6)
        tape = self.polys(c, 9) + self.polys(c, 10)
        self.assertTrue(card and tape)
        self.assertGreaterEqual(min(y for p in tape for _, y in p), 73)

    def test_other_text_seen_our_copy_not(self):
        self.car('mini')
        out = self.run_h('switches', 'registry 0101 0', 'fit 78 48', 'othertext', 'ourcopy')
        self.assertEqual([l for l in out if l.startswith('COVER')], ['COVER 1', 'COVER 0'])

    def test_not_for_mini_hud_or_another_size(self):
        for word, fit in (('mini_hud', '78 48'), ('mini', '50 30'), ('6wb', '78 48')):  # sizes in hex: 120 x 72, 80 x 48
            self.car(word)
            out = self.run_h('switches', 'registry 0101 0101', 'fit ' + fit.replace(' ', ' '), 'lanes', 'addr', 'othertext')
            c = self.calls(out)
            self.assertFalse(self.polys(c, 9) + self.polys(c, 10), word)
            self.assertIn('MINI 0', out)
            self.assertFalse([d for f, d in c if f == 0x227 and d[:2] == b'\x00\x16'], word)
            self.assertIn('COVER 0', out)


if __name__ == '__main__':
    unittest.main()
