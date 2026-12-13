"""v1.9.12 Test: bitmap (hud.h bmThread, the owner 2026-12-14): C05 pictures (format 0x81) on a fake 6WB HUD and cluster: the cells
asked and tried in order, frame 38's levels (c07 to the HUD only), B-G on the first cell taken in frame 23 and in frame 38, type 4
refused and logged with its code, a 19 that does not answer skipped after its wait, every cell cleared, frame 38 off and c07 back at
the end, nothing longer than one MOST High block; an active route: nothing done. v1.9.13: the cluster's cells (A') a test of its
own ("bmtestk"): the cluster alone, no c07, nothing sent to the HUD. The harness of
test_hud_v1910_mini (the clock moves with usleep)."""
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
int usleep(unsigned);
}
#include "src/hud.h"
using namespace hud;
extern "C" int usleep(unsigned us) { g_fakeMs += us / 1000 + 1; return 0; }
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
      const unsigned char a[7] = { d[0], d[1], 1, (unsigned char)(w >> 8), (unsigned char)w, (unsigned char)(ht >> 8), (unsigned char)ht };
      inject(0, 0x82, inst, dst, g_self, fkt, 0xD, a, 7);
      return;
    }
    if (fkt == 0xC05) {
      bool take = inst ? (h == 0x18 || h == 0x19 || h == 0x2c || h == 0x2d) && tx != 4 : (h == 0x18 || h == 0x19);
      if (inst && (h == 0x13 || h == 0x14)) return;
      if (!take) {
        const unsigned char e[3] = { d[0], d[1], (unsigned char)(tx == 4 ? 0x03 : 0x07) };
        inject(0, 0x82, inst, dst, g_self, fkt, 9, e, 3);
        return;
      }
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
    } else if (!strcmp(cmd, "bm") || !strcmp(cmd, "bmk")) {
      g_bmMode = cmd[2] == 'k';
      bmThread(0);
      printf("BM run %d scAt %u c05 %u max %u\n", g_bmRun, g_scAt, g_c05, g_c05Max);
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


class HudV1912Bitmap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('clang++'):
            raise unittest.SkipTest('clang++ not found')
        cls.tmp = tempfile.TemporaryDirectory(prefix='hud-1912-')
        cls.dir = Path(cls.tmp.name)
        (cls.dir / 'h.cpp').write_text(HARNESS)
        cls.exe = cls.dir / 'h'
        subprocess.run(['clang++', '-std=c++11', '-w', '-DHUD_FAKE_CLOCK', '-DHUD_SWITCHES="%s/"' % cls.dir,
                        '-DHUD_PPS="%s/routeguidance"' % cls.dir, '-DHUD_CMD="%s/hudcmd"' % cls.dir, '-I', str(ROOT), '-I',
                        str(ROOT / 'src'), '-o', str(cls.exe), str(cls.dir / 'h.cpp')], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_h(self, route=False, cmd='bm'):
        for f in self.dir.glob('hud_*'):
            f.unlink()
        (self.dir / 'hud_car').write_text('6wb_hud')
        rg = self.dir / 'routeguidance'
        if route:
            rg.write_text('@routeguidance\nroute_state:n:1\nmaneuver_state:n:0\ndist_to_maneuver:n:300\nmaneuver_index:n:1\n'
                          'maneuver_type:n:2\n')
        elif rg.exists():
            rg.unlink()
        out = subprocess.run([str(self.exe)], input='model 9\nswitches\nregistry 101 101\n%s\n' % cmd, capture_output=True, text=True,
                             timeout=120).stdout
        return out

    def test_cells_steps_and_clean_up(self):
        out = self.run_h()
        log = [l for l in out.splitlines() if 'bitmap test' in l]
        text = '\n'.join(log)
        self.assertIn('82/02 cell 31 (pair 32, frame 23): size answered 120 x 72', text)
        self.assertRegex(text, r'82/02 cell 31 .*small picture: refused, 1 calls .*code 07 to fkt c05')
        self.assertRegex(text, r'82/02 cell 24 .*small picture: taken')
        self.assertRegex(text, r'82/02 cell 44 .*size answered 184 x 89.*small picture: taken')
        self.assertRegex(text, r'82/02 cell 19 .*small picture: not answered')
        self.assertIn('cells for B-G: frame 23 1, frame 38 2', text)
        self.assertIn('A3 c44 L4', text)
        self.assertNotIn('A2 c24 L2', text)  # frame 23's cells: level 1 only
        self.assertRegex(text, r'B cell 24 summary type 4 \(390 B calls\): median \d+ ms, \d+ calls, 3 of 3 not taken')
        self.assertRegex(text, r'B cell 24 summary type 1 \(one call\): median \d+ ms, 3 calls, 0 of 3 not taken')
        self.assertRegex(text, r'B cell 4[45] summary type 0 \(200 B calls\): median \d+ ms, \d+ calls, 0 of 3 not taken')
        self.assertIn('C cell 25 bands: taken', text)
        self.assertRegex(text, r'D round 3 bitmap colour on cell 25: taken')
        self.assertRegex(text, r'E cell 24: 10 swaps at every 250 ms')
        self.assertRegex(text, r'G cell 25: 120 x 72, 4 rows drawn, \d+ bytes in one call: taken')
        self.assertRegex(text, r'G cell 4[45]: 184 x 89, 7[0-9] rows drawn, 5[0-9]{4} bytes in one call: taken')
        self.assertNotIn("82/00 cell", text)
        self.assertIn('summary 82/02: cells 31 refused', text)
        self.assertNotIn('summary 82/00', text)
        self.assertIn('over:', text)
        sent = [l for l in out.splitlines() if l[:1].isdigit()]
        # c07 to the HUD only: the level 4 and back; never to the cluster
        c07 = [l for l in sent if l.split()[3] == 'c07']
        self.assertTrue(c07 and all(l.split()[2] == '02' for l in c07), c07)
        self.assertEqual(c07[-1].split()[4:], ['00', '26', '00', '17', '02'])
        # at the end: every cell cleared and hidden on both terminals, frame 38 off, frame 23 on
        tail = sent[-60:]
        for inst in ('02',):
            for c in ('1f', '20', '18', '19', '2c', '2d', '27', '28', '13', '14'):
                self.assertIn('0 82 %s 204 00 %s 00' % (inst, c), tail)
            self.assertIn('0 82 %s 204 00 26 00' % inst, tail)
        m = [l for l in out.splitlines() if l.startswith('BM ')][0].split()
        self.assertEqual(m[2], '0')  # not running
        self.assertLessEqual(int(m[8]), 57344 + 10)
        self.assertGreater(int(m[6]), 50)

    def test_cluster_cells_alone(self):
        out = self.run_h(cmd='bmk')
        text = '\n'.join(l for l in out.splitlines() if 'bitmap test' in l)
        self.assertIn('start: the cluster (82/00), cells only', text)
        self.assertRegex(text, r'82/00 cell 31 .*size answered 221 x 158.*small picture: refused')
        self.assertRegex(text, r'82/00 cell 24 .*small picture: taken')
        self.assertIn('summary 82/00: cells 31 refused', text)
        self.assertNotIn('82/02 cell', text)
        self.assertNotIn('B cell', text)
        self.assertIn('over:', text)
        sent = [l for l in out.splitlines() if l[:1].isdigit()]
        bm = [l for l in sent if l.split()[3] in ('c05', 'c07', 'c04')]
        self.assertTrue(bm and all(l.split()[2] == '00' for l in bm if l.split()[3] != 'c07'), bm[:5])
        # no c07 of the test (the HUD's own c07 before a connection's first texts may come from the drawing code)
        self.assertFalse([l for l in sent if l.split()[3] == 'c07' and (l.split()[2] == '00' or l.split()[4:] == ['00', '17', '00', '26', '02'])])
        tail = sent[-60:]
        for c in ('1f', '20', '18', '19', '2c', '2d', '27', '28', '13', '14'):
            self.assertIn('0 82 00 204 00 %s 00' % c, tail)
        self.assertIn('0 82 00 204 00 26 00', tail)

    def test_route_active_nothing_done(self):
        out = self.run_h(route=True)
        self.assertIn('a route is active: the test needs none', out)
        self.assertIn('BM run 0 scAt 0 c05 0', out)


if __name__ == '__main__':
    unittest.main()
