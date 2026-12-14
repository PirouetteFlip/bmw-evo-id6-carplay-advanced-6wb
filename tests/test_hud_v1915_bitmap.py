"""v1.9.14 / v1.9.15 bitmap tests (hud.h bmThread; the owner 2026-12-14 11:25-12:27, the project's v1.9.14-plan): on a fake 6WB that, as the
car, answers a C05 on every cell (not with type 4):
- the HUD test (bmtest): the rulers in 44 (the one at (-194,-49) with those coordinates in its C05 head), the cells 35 / 33 / 29, the
  layers and alpha, the compose times, the guidance and compass (polygons, then bitmaps), three swaps, the frame rate, every cell
  hidden at the end and 5 s with nothing of the test; nothing longer than one MOST High block a call;
- the cluster test (bmtestk): the small picture on 33 29 35 48 50, rulers up to 412 x 329 (one call: about 37 KB), nothing to the HUD;
- the headlights test (bmtestn): the bitmap lanes again in night colours when CarPlay's night mode comes, in day colours when it
  goes; without it, said after 30 s;
- an active route: nothing done;
- v1.9.15: the HUD tests show frame 38 (0x26, the frame of 44/45) before their first picture; the cluster's rulers end with 24; the
  HUD's own C01 status (82/00, bit 0x40) going 0 -> 1 draws everything of ours again 1.5 s later, not at once and not on 1 -> 1;
- the pictures put together on the head unit are byte for byte tools/art/bm14.py's (scenes by day and night, the compass), the ruler
  decodes to its marks. The harness of test_hud_v1910_mini (the clock moves with usleep)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools' / 'art'))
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
int usleep(unsigned);
}
#include "src/hud.h"
using namespace hud;
static unsigned g_nightOn, g_nightOff;  // the fake clock's times for CarPlay's night mode on and off (0: never)
extern "C" int usleep(unsigned us) {
  g_fakeMs += us / 1000 + 1;
  if (g_nightOn && g_fakeMs >= g_nightOn && (!g_nightOff || g_fakeMs < g_nightOff)) g_night = 1;
  if (g_nightOff && g_fakeMs >= g_nightOff) g_night = 0;
  return 0;
}
static unsigned g_id;
unsigned char g_lastTxt[64]; unsigned g_lastTxtN;
unsigned g_c05, g_c05Max;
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
  for (unsigned i = 0; i < dn && i < 16 && 36 + i < n; i++) printf(" %02x", d[i]);
  printf("\n");
  if (fb != 0x82) return;
  if (!g_noEcho)
    inject(0, 0x82, inst, 0x2000, dst, fkt, 6, d, dn < 300 ? dn : 300);  // the call itself, back with the head unit's address
  unsigned h = dn >= 2 ? (unsigned)(d[0] << 8 | d[1]) : 0;
  if (fkt == 0xC05) { g_c05++; if (dn > g_c05Max) g_c05Max = dn; }
  if (g_model == 9) {  // Test: bitmap's 6WB: the HUD takes C05 on 24/25 and 44/45 (not with type 4), refuses it on 31/32 and 39/40,
                       // does not answer it on 19/20; the cluster takes it on 24/25 only
    if (fkt == 0xC04 && dn == 3) {
      unsigned w = 0, ht = 0;
      if (h == 0x1f || h == 0x20) w = inst ? 120 : 221, ht = inst ? 72 : 158;
      if (inst && (h == 0x2c || h == 0x2d)) w = 184, ht = 89;
      if (h == 0x23 || h == 0x24) w = inst ? 184 : 283, ht = inst ? 17 : 40;
      if (!inst && (h == 0x18 || h == 0x19)) w = 305, ht = 44;
      const unsigned char a[7] = { d[0], d[1], 1, (unsigned char)(w >> 8), (unsigned char)w, (unsigned char)(ht >> 8), (unsigned char)ht };
      inject(0, 0x82, inst, dst, g_self, fkt, 0xD, a, 7);
      return;
    }
    if (fkt == 0xC05 && tx == 4) {
      const unsigned char e[3] = { d[0], d[1], 0x03 };
      inject(0, 0x82, inst, dst, g_self, fkt, 9, e, 3);
      return;
    }
    inject(0, 0x82, inst, dst, g_self, fkt, 0xD, d, dn < 8 ? dn : 8);
    return;
  }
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
    } else if (!strcmp(cmd, "bm") || !strcmp(cmd, "bmk") || !strcmp(cmd, "bmn")) {
      g_bmMode = cmd[2] == 'k' ? 1 : cmd[2] == 'n' ? 2 : 0;
      bmThread(0);
      printf("BM run %d scAt %u c05 %u max %u\n", g_bmRun, g_scAt, g_c05, g_c05Max);
    } else if (!strcmp(cmd, "hudc01")) {  // 82/00 C01 status to the HMI (first byte hex)
      const unsigned char d[2] = { (unsigned char)strtoul(line + 7, 0, 16), 0x78 };
      inject(0, 0x82, 0, 0x0101, 0x2022, 0xC01, 0xC, d, 2);
      printf("BACKAT %u\n", g_hudBackAt ? 1u : 0u);
    } else if (!strcmp(cmd, "backstep")) {  // decimal fake ms later, then the worker's step
      g_shown = true;
      g_fakeMs += (unsigned)strtoul(line + 9, 0, 10);
      hudBackStep();
      printf("SHOWN %d BACKAT %u\n", g_shown ? 1 : 0, g_hudBackAt ? 1u : 0u);
    } else if (!strcmp(cmd, "nightat")) {  // decimal: on and off after this many fake ms from now
      unsigned on = 0, off = 0;
      sscanf(line + 8, "%u %u", &on, &off);
      g_nightOn = g_fakeMs + on; g_nightOff = off ? g_fakeMs + off : 0; g_night = 0;
    } else if (!strcmp(cmd, "scene") || !strcmp(cmd, "compass14") || !strcmp(cmd, "ruler") || !strcmp(cmd, "counter")) {
      static unsigned char out[150000];
      unsigned n = 0;
      if (cmd[0] == 's') n = bmScene((int)a, (int)b, out, sizeof out);
      else if (cmd[0] == 'c' && cmd[1] == 'o' && cmd[2] == 'm') n = bmCompass(a, out, sizeof out);
      else if (cmd[0] == 'c') n = bmCounter(a, b != 0, out, sizeof out);
      else {
        unsigned w, h, cw, ch; int ox, oy;
        sscanf(line + 6, "%u %u %d %d %u %u", &w, &h, &ox, &oy, &cw, &ch);
        n = bmRuler(w, h, ox, oy, cw, ch, out, sizeof out);
      }
      printf("PIC %u ", n);
      for (unsigned i = 0; i < n; i++) printf("%02x", out[i]);
      printf("\n");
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


class HudV1915Bitmap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-1915-')
        cls.dir = Path(cls.tmp.name)
        (cls.dir / 'h.cpp').write_text(HARNESS)
        cls.exe = cls.dir / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % cls.dir,
                        '-DHUD_PPS="%s/routeguidance"' % cls.dir, '-DHUD_CMD="%s/hudcmd"' % cls.dir, '-I', str(ROOT), '-I',
                        str(ROOT / 'src'), '-o', str(cls.exe), str(cls.dir / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_h(self, cmds, route=False):
        for f in self.dir.glob('hud_*'):
            f.unlink()
        (self.dir / 'hud_car').write_text('6wb_hud')
        rg = self.dir / 'routeguidance'
        if route:
            rg.write_text('@routeguidance\nroute_state:n:1\nmaneuver_state:n:0\ndist_to_maneuver:n:300\nmaneuver_index:n:1\n'
                          'maneuver_type:n:2\n')
        elif rg.exists():
            rg.unlink()
        return subprocess.run([str(self.exe)], input='model 9\nswitches\nregistry 101 101\n%s\n' % cmds, capture_output=True,
                              text=True, timeout=300).stdout

    @staticmethod
    def log(out):
        return '\n'.join(l for l in out.splitlines() if 'bitmap test' in l)

    @staticmethod
    def sent(out):
        return [l for l in out.splitlines() if l[:1].isdigit()]

    def test_hud(self):
        out = self.run_h('bm')
        text = self.log(out)
        self.assertIn('v1.9.14 bitmap test: start: the HUD (82/02)', text)
        for k, (w, h, x, y) in enumerate(((184, 89, 0, 0), (250, 116, 0, 0), (482, 211, -194, -49))):
            self.assertRegex(text, r'R%d cell 4[45]: ruler %d x %d at \(%d,%d\), \d+ bytes, with our polygons \(31, 35\): taken'
                             % (k + 1, w, h, x, y))
        sent = self.sent(out)
        self.assertTrue([l for l in sent if l.split()[3] == 'c05' and l.split()[6:10] == ['ff', '3e', 'ff', 'cf']])
        # v1.9.15: frame 38 shown on the HUD before the first picture
        f38 = [i for i, l in enumerate(sent) if l.split()[1:7] == ['82', '02', '204', '00', '26', '01']]
        c05 = [i for i, l in enumerate(sent) if l.split()[3] == 'c05']
        self.assertTrue(f38 and c05 and f38[0] < c05[0], (f38[:1], c05[:1]))
        self.assertRegex(text, r'K1 82/02 cell 35: size 184 x 17; five lanes 184 x 17 at \(0,0\): taken')
        self.assertRegex(text, r'K2 82/02 cell 35: .* at \(0,73\): taken')
        self.assertRegex(text, r'K3 82/02 cell 33: .*the small picture')
        self.assertRegex(text, r'K4 82/02 cell 29: .*the small picture')
        self.assertRegex(text, r'A cell 4[45]: a red frame round a window .*: taken')
        self.assertRegex(text, r'B cell 4[45]: white and blue at alpha .*: taken')
        self.assertRegex(text, r'E put together and coded 20 times: scene 0 \d+ ms \(\d+ bytes\), scene 1 \d+ ms')
        for r in range(1, 5):
            self.assertRegex(text, r'G%d cell 4[45]: scene %d \(day\), put together and coded in \d+ ms' % (r, (r - 1) & 1))
        self.assertIn('C cell', text)
        self.assertRegex(text, r'C cell 4[45]: compass 315 degrees')
        for m in ('S1 on, swap, off: 6 swaps', 'S2 off, swap, on: 6 swaps', 'S3 swap alone: 6 swaps'):
            self.assertIn(m, text)
        self.assertRegex(text, r'F small: \d+ pictures in \d+ ms')
        self.assertRegex(text, r'F heavy: \d+ pictures in \d+ ms \(the last [6-9]\d{3} bytes\)')
        self.assertIn('over:', text)
        # the polygons drawn for G poly and C poly; swaps alone (20E without 204) in S3
        self.assertTrue([l for l in sent if l.split()[3] == '21d' and l.split()[2] == '02'])
        texts = [bytes.fromhex(''.join(l.split()[7:])).split(b'\0')[0] for l in sent if l.split()[3] == '210' and l.split()[4:6] == ['00', '1a']]
        self.assertIn(b'End check 5 s', texts)
        # at the end every cell of the test hidden on the HUD, frame 38 and 47 off, 23 on
        tail = sent[-80:]
        for c in ('2c', '2d', '23', '24', '21', '22', '1d', '1e', '1f', '20'):
            self.assertIn('0 82 02 204 00 %s 00' % c, tail)
        for f, v in (('26', '00'), ('2f', '00'), ('17', '01')):
            self.assertIn('0 82 02 204 00 %s %s' % (f, v), tail)
        m = [l for l in out.splitlines() if l.startswith('BM ')][0].split()
        self.assertEqual(m[2], '0')
        self.assertLessEqual(int(m[8]), 57344 + 10)
        self.assertFalse([l for l in sent if l.split()[3] in ('c05', 'c04') and l.split()[2] != '02'])

    def test_cluster(self):
        out = self.run_h('bmk')
        text = self.log(out)
        self.assertIn('start: the cluster (82/00)', text)
        for k, c in enumerate((33, 29, 35, 48, 50)):
            self.assertRegex(text, r'Kk%d 82/00 cell %d \(frame \d+\): size \d+ x \d+; the small picture: taken' % (k + 1, c))
        self.assertRegex(text, r'Rk 82/00 cell 24 \(frame 23, size answered 305 x 44\): ruler 305 x 44')
        self.assertRegex(text, r'Rk 82/00 cell 44 \(frame 38, size answered 0 x 0\): ruler 412 x 329, \d+ bytes: taken, 1 calls')
        self.assertNotRegex(text, r'Rk 82/00 cell 44 .*ruler 0 x 0')
        self.assertRegex(text, r'Rk 82/00 cell 35 .*ruler 283 x 40')
        sent = self.sent(out)
        self.assertFalse([l for l in sent if l.split()[3] in ('c05', 'c04') and l.split()[2] != '00'])
        self.assertIn('over:', text)

    def test_headlights(self):
        out = self.run_h('nightat 3000 40000\nbmn')
        text = self.log(out)
        self.assertIn('start: the headlights (82/02)', text)
        self.assertRegex(text, r'N1 night seen after \d+ ms; the bitmap in night colours \d+ ms later')
        self.assertRegex(text, r'N cell 4[45]: the bitmap lanes in night colours: taken')
        self.assertRegex(text, r'N3 day seen after \d+ ms; the bitmap in day colours')
        self.assertIn('N5 the HUD off and on again', text)
        self.assertIn('N7 everything sent again', text)
        self.assertIn('over:', text)
        out = self.run_h('bmn')
        self.assertIn('N1 night not seen in 30 s', self.log(out))

    def test_route_active_nothing_done(self):
        out = self.run_h('bm', route=True)
        self.assertIn('a route is active: the test needs none', out)
        self.assertIn('BM run 0 scAt 0 c05 0', out)

    def test_pictures_as_the_generator(self):
        import bm14
        import bm_test
        cmds = ['scene 0 0', 'scene 0 1', 'scene 1 0', 'scene 1 1'] + ['compass14 %d' % k for k in range(8)]
        out = self.run_h('\n'.join(cmds))
        pics = [bytes.fromhex(l.split()[2]) for l in out.splitlines() if l.startswith('PIC ')]
        self.assertEqual(len(pics), 12)
        want = [bm_test.rle32(bm14.norm(bm14.scene(k, t))) for k in (0, 1) for t in ('day', 'night')]
        want += [bm_test.rle32(bm14.norm(bm14.compass(h))) for h in bm14.HEADINGS]
        for i, (a, b) in enumerate(zip(pics, want)):
            self.assertEqual(a, b, cmds[i])

    def test_ruler(self):
        import bm_test
        out = self.run_h('ruler 482 211 -194 -49 184 89\nruler 412 329 0 0 0 0\ncounter 123 1')
        pics = [bytes.fromhex(l.split()[2]) for l in out.splitlines() if l.startswith('PIC ')]
        im = bm_test.unrle32(pics[0])
        self.assertEqual(im.size, (482, 211))
        px = im.load()
        self.assertEqual(px[194 + 3, 49 + 3], (255, 0, 0, 255))        # the cell's (0,0): red
        self.assertEqual(px[194 + 183, 49 + 40], (255, 0, 255, 255))   # its far edge: magenta
        self.assertEqual(px[194 + 100, 49 + 30], (0, 200, 255, 255))   # x = 100: a cyan line
        self.assertEqual(px[0, 0], (255, 255, 255, 255))               # the border
        self.assertEqual(px[481, 3], (0, 80, 255, 255))                # top right: blue
        self.assertLess(len(pics[1]), 135540)                          # the cluster's 412 x 329 fits a cell's buffer
        self.assertEqual(bm_test.unrle32(pics[1]).size, (412, 329))
        self.assertTrue(6000 <= len(pics[2]) <= 12000, len(pics[2]))   # the heavy counter: about 8 KB


if __name__ == '__main__':
    unittest.main()


class HudV1915Back(HudV1915Bitmap):
    def test_cluster_24_last(self):
        out = self.run_h('bmk')
        rk = [l for l in self.log(out).splitlines() if ' Rk 82/00 cell ' in l]
        self.assertTrue(rk)
        self.assertIn('cell 44 ', rk[0])
        self.assertIn('cell 24 ', rk[-1])

    def test_hud_back(self):
        out = self.run_h('hudc01 7c\nhudc01 3c\nhudc01 7c\nbackstep 100\nbackstep 1500')
        self.assertIn('v1.9.15 the HUD hidden by its button (82/00 C01 3c)', out)
        self.assertIn('v1.9.15 the HUD shown (82/00 C01 7c)', out)
        backs = [l for l in out.splitlines() if l.startswith('BACKAT')]
        self.assertEqual(backs, ['BACKAT 0', 'BACKAT 0', 'BACKAT 1'])  # the first 7c: no earlier state, nothing to redo
        steps = [l for l in out.splitlines() if l.startswith('SHOWN')]
        self.assertEqual(steps, ['SHOWN 1 BACKAT 1', 'SHOWN 0 BACKAT 0'])
        self.assertIn('v1.9.15 the HUD came back: everything of ours drawn again', out)
