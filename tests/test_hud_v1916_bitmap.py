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
  decodes to its marks. The harness of test_hud_v1910_mini (the clock moves with usleep).
v1.9.16 (hudbg.h; the owner 2026-12-14): the HUD test is now B1..B4 (four ways to swap two different pictures) and U (the distance's
unit over a ruler); the bitmap guidance: on only with hud_bitmap, the HUD's picture and lane cells hidden and never copied while it
is on, its picture in 44/45 (frame 38 shown, its texts emptied) by stage (far: ARRIVAL and DISTANCE, near: THEN and the next turn,
now: the arrow green, a roundabout's exit: EXIT n), lanes by the app's status (recommended green, can white, not grey), the
fall-back by distance when the app sends no maneuver state; without a route DRIVE TIME, DISTANCE and the tape, the HUD's distance
text empty; nothing again while nothing changed; hidden during a warning; night colours 1..3; the cluster's lanes: a lane that can
be taken bright with a recommended one."""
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
#include <fcntl.h>
// v2.0: QNX's open flags (0x301: O_WRONLY | O_CREAT | O_TRUNC there) as this system's, so the files hud.h writes are written here
static int qnxOpen(const char *p, int f, int m = 0) {
  return (open)(p, f == 0x301 ? O_WRONLY | O_CREAT | O_TRUNC : f, m);
}
#define open qnxOpen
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
static int g_distNow = -1;
static int g_full, g_noNum;  // v2.4: C05 calls printed whole; cell 39 refuses pictures (1) or has another size (2)
static int g_bigCells, g_refuseBig;  // v2.3: the HUD's 44/45 answer 286 x 115 (1) or 120 x 72 (2); a C05 picture not 184 wide refused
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
  if (g_full && fkt == 0xC05) {  // v2.4: the whole call, for the tests' HUD
    printf("C05F ");
    for (unsigned i = 0; i < dn && 36 + i < n; i++) printf("%02x", d[i]);
    printf("\n");
  }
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
      if (inst && (h == 0x2c || h == 0x2d)) w = g_bigCells == 1 ? 286 : g_bigCells == 2 ? 120 : 184, ht = g_bigCells == 1 ? 115 : g_bigCells == 2 ? 72 : 89;
      if (inst && h == 0x27) w = g_bigCells == 1 ? 286 : g_noNum == 2 ? 200 : 250, ht = g_bigCells == 1 ? 42 : 31;  // v2.4
      if (inst && h == 0x28) w = 250, ht = 31;  // v3.0
      if (h == 0x23 || h == 0x24) w = inst ? 184 : 283, ht = inst ? 17 : 40;
      if (!inst && (h == 0x18 || h == 0x19)) w = 305, ht = 44;
      const unsigned char a[7] = { d[0], d[1], 1, (unsigned char)(w >> 8), (unsigned char)w, (unsigned char)(ht >> 8), (unsigned char)ht };
      inject(0, 0x82, inst, dst, g_self, fkt, 0xD, a, 7);
      return;
    }
    if (fkt == 0xC05 && g_refuseBig && dn > 14 && (d[10] << 8 | d[11]) != 184) {  // v2.3: only 184 x 89 taken
      const unsigned char e[3] = { d[0], d[1], 0x0c };
      inject(0, 0x82, inst, dst, g_self, fkt, 9, e, 3);
      return;
    }
    if (fkt == 0xC05 && g_noNum == 1 && h == 0x27) {
      const unsigned char e[3] = { d[0], d[1], 0x0c };
      inject(0, 0x82, inst, dst, g_self, fkt, 9, e, 3);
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
    else if (!strcmp(cmd, "bigcells")) g_bigCells = (int)a;  // v2.3
    else if (!strcmp(cmd, "refusebig")) g_refuseBig = 1;
    else if (!strcmp(cmd, "full")) g_full = 1;  // v2.4
    else if (!strcmp(cmd, "nonum")) g_noNum = (int)a;
    else if (!strcmp(cmd, "dist")) {  // v2.4: another distance (decimal) in the route file's place
      g_distNow = atoi(line + 5);
    }
    else if (!strcmp(cmd, "dtext")) { setText(hDist, "300"); setText(hUnit, "m"); }  // v2.3: the distance written while the picture shows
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
    } else if (!strcmp(cmd, "bgon")) {  // v1.9.16: the switch read, the bitmap guidance checked
      optRead(); bgCheck();
      printf("BGON %d\n", g_bgOn ? 1 : 0);
    } else if (!strcmp(cmd, "bgroute") || !strcmp(cmd, "bgoff") || !strcmp(cmd, "bgstart") || !strcmp(cmd, "bgdep") ||
               !strcmp(cmd, "bgarrive")) {
      unsigned before = g_bgPics;
      static Guide g;
      if (cmd[2] == 'o') bgOffRoute(a != 0, b != 0);
      else {
        readGuide(g); g.active = true;
        if (g_distNow >= 0) { g.dist = (unsigned)g_distNow; snprintf(g.distS, sizeof g.distS, "%d m", g_distNow); }  // v2.4
        if (cmd[2] == 's') routeFirst(g);                            // v1.9.18: the start marker before the first turn
        if (cmd[2] == 'd') g_departAt = g_fakeMs ? g_fakeMs : 1;     // v1.9.18: the first kDepartMs of a route loaded here
        if (cmd[2] == 'a') { g.type = 10; g.index = 0xfffeu; g.nl = 0; g.hasNext = false; }  // the destination flag
        bgRoute(g);
      }
      printf("BGPIC %u %u ", g_bgPics - before, g_bgShown);
      if (g_bgPics != before) for (unsigned i = 0; i < g_bgLen; i++) printf("%02x", g_bgPic[i]);
      printf("\n");
    } else if (!strcmp(cmd, "odo")) {  // v1.9.18: the GPS distance (hex metres)
      g_odoCm = a * 100;
    } else if (!strcmp(cmd, "utc")) {  // v1.9.18: the head unit's clock (hex seconds)
      g_fakeUtc = a;
    } else if (!strcmp(cmd, "gps")) {  // heading in tenths (hex), fix
      g_gpsMs = g_fakeMs ? g_fakeMs : 1; g_gpsHdg = a; g_gpsFix = b; g_gpsSpd = 1000;
    } else if (!strcmp(cmd, "spd")) {  // v2.0: the GPS speed (hex cm/s)
      g_gpsSpd = a;
    } else if (!strcmp(cmd, "lang")) {  // v2.0: a street name seen (the rest of the line)
      langSeen(line + 5);
      printf("LANG %d %s\n", (int)g_lang, langArrived());
    } else if (!strcmp(cmd, "demo")) {  // v2.0 Test: sample screens from now
      g_demoAt = g_fakeMs ? g_fakeMs : 1;
    } else if (!strcmp(cmd, "demoguide")) {
      const char *d = demoGuide();
      printf("DEMO %d %s\n", demoScene(), d ? "made-up" : "real");
      if (d) { static Guide g; readGuide(g); printf("DEMOG active %d type %u dist %u ms %u nl %u road %s rem %s\n", g.active ? 1 : 0,
                 g.type, g.dist, g.ms, g.nl, g.road, g.remS); }
    } else if (!strcmp(cmd, "cmpopt")) {  // v2.1: the no-route arrow's step (the day's picture first, without the bitmap)
      cmpStepOpt(false);
      printf("CMPOPT day %d dir %d\n", g_dayShown ? 1 : 0, g_cmpDir);
    } else if (!strcmp(cmd, "caltext")) {  // v2.0: the street line of the day's picture
      const char *t = calText();
      printf("CALTEXT %s\n", t ? t : "-");
    } else if (!strcmp(cmd, "tz")) {  // v2.0: the car's time zone seen (hex minutes)
      g_carTzMin = (int)a;
    } else if (!strcmp(cmd, "night")) {
      g_night = (int)a;
    } else if (!strcmp(cmd, "hold")) {
      g_barMs = a ? (g_fakeMs ? g_fakeMs : 1) : 0;
      printf("HELD %d\n", held() ? 1 : 0);
    } else if (!strcmp(cmd, "disttext")) {
      setText(hDist, "0:42");
    } else if (!strcmp(cmd, "lanecell")) {  // the cluster's lanes: statuses a b c (left, straight, right lanes)
      static Guide g; memset(&g, 0, sizeof g); g.active = true; g.type = 2; g.dist = 300; g.nl = 3;
      unsigned st[3] = { a >> 8 & 0xf, a >> 4 & 0xf, a & 0xf };
      int ang[3] = { -90, 0, 90 };
      for (int i = 0; i < 3; i++) { g.lanes[i].status = st[i]; g.lanes[i].hl = ang[i]; g.lanes[i].na = 1; g.lanes[i].ang[0] = ang[i]; }
      laneCellDraw(g);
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
        self.assertIn('bitmap test: start (v1.9.16): the HUD (82/02): B1..B4 swaps, U the distance\'s unit', text)
        for k, name in enumerate(('show, swap, hide (waited)', 'show, swap, hide', 'hide, swap, show', 'swap alone')):
            self.assertIn('B%d %s: 3 swaps' % (k + 1, name), text)
            for i in range(1, 4):
                self.assertRegex(text, r'B%d swap %d: picture \d+ ms' % (k + 1, i))
        sent = self.sent(out)
        # two different pictures in turn (v1.9.15's S step sent the same one): the C05s to the hidden cell alternate in size
        c05 = [l for l in sent if l.split()[3] == 'c05']
        self.assertGreaterEqual(len(c05), 13)
        f38 = [i for i, l in enumerate(sent) if l.split()[1:7] == ['82', '02', '204', '00', '26', '01']]
        c05i = [i for i, l in enumerate(sent) if l.split()[3] == 'c05']
        self.assertTrue(f38 and f38[0] < c05i[0])
        # B4: a swap (20E) with no 204 between it and the next picture
        for u, unit in enumerate(('5 m', '300 m', '1.2 km', '12.5 km', '999 m')):
            self.assertIn('U%d %s' % (u + 1, unit), text)
        texts = [bytes.fromhex(''.join(l.split()[7:])).split(b'\0')[0] for l in sent if l.split()[3] == '210' and l.split()[4:6] == ['00', '1c']]
        self.assertIn(b'km', texts)
        texts = [bytes.fromhex(''.join(l.split()[7:])).split(b'\0')[0] for l in sent if l.split()[3] == '210' and l.split()[4:6] == ['00', '1a']]
        self.assertIn(b'End check 3 s', texts)
        self.assertIn('over:', text)
        m = [l for l in out.splitlines() if l.startswith('BM ')][0].split()
        self.assertEqual(m[2], '0')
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


ROUTE = ('@routeguidance\nroute_state:n:1\nmaneuver_state:n:%(ms)d\ndist_to_maneuver:n:%(dist)d\ndist_to_maneuver_string::%(dist)d\n'
         'dist_to_maneuver_units:n:2\ndistance_remaining:n:12300\ndistance_remaining_string::12.3\ndistance_remaining_units:n:0\n'
         'eta:n:1765704720\nmaneuver_index:n:3\nmaneuver_type:n:%(type)d\nmaneuver_road::Main St\nlanes::%(lanes)s\n'
         'next_maneuver_index:n:4\nnext_maneuver_type:n:1\nnext_maneuver_exit_angle:n:-90\nnext_maneuver_driving_side:n:0\n'
         'next_maneuver_step_length:n:120\nnext_maneuver_step_string::120 m\n')


class HudV1916Guide(HudV1915Bitmap):
    """v1.9.16: the HUD's bitmap guidance (hudbg.h)"""

    def run_g(self, cmds, bitmap=True, route=None, night_col=None, ext=False):
        for f in self.dir.glob('hud_*'):
            f.unlink()
        (self.dir / 'hud_car').write_text('6wb_hud')
        if not bitmap:
            (self.dir / 'hud_polygon').write_text('1')  # v2.3: on unless hud_polygon (v2.1-v2.2: only with hud_bitmap_beta)
        elif not ext:
            (self.dir / 'hud_bitmap_basic').write_text('1')  # v2.4: the standard picture; without it the extended one (test_v24.py)
        if night_col:
            (self.dir / 'hud_night_col').write_text(str(night_col))  # v1.9.18: not read any more
        rg = self.dir / 'routeguidance'
        if route is not None:
            d = dict(ms=0, dist=900, type=2, lanes='0/1000/-90;1/1000/0;2/90/0,90')
            d.update(route)
            rg.write_text(ROUTE % d)
        elif rg.exists():
            rg.unlink()
        return subprocess.run([str(self.exe)], input='model 9\nswitches\nregistry 101 101\ndetect\nclock 100000\n%s\n' % cmds,
                              capture_output=True, text=True, timeout=300).stdout

    @staticmethod
    def pics(out):
        return [l.split() for l in out.splitlines() if l.startswith('BGPIC ')]

    @staticmethod
    def image(p):
        import bm_test
        return bm_test.unrle32(bytes.fromhex(p[3]))

    @staticmethod
    def count(im, box, near, tol=40):
        px = im.load()
        n = 0
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                r, g, b, a = px[x, y]
                if a > 200 and all(abs(c - w) <= tol for c, w in zip((r, g, b), near)):
                    n += 1
        return n

    def test_off_without_the_switch(self):
        out = self.run_g('bgon\nbgroute', bitmap=False, route={})
        self.assertIn('BGON 0', out)
        self.assertEqual(self.pics(out)[0][1], '0')

    def test_route_far(self):
        out = self.run_g('bgon\nbgroute\nbgroute', route={})
        self.assertIn('BGON 1', out)
        self.assertIn('v1.9.16 bitmap guidance on', out)
        p = self.pics(out)
        self.assertEqual(p[0][1], '1')
        self.assertEqual(p[1][1], '0')  # nothing changed: nothing sent
        im = self.image(p[0])
        self.assertEqual(im.size, (184, 89))
        self.assertGreater(self.count(im, (31, 0, 91, 60), (250, 250, 250)), 300)   # the arrow white (far)
        self.assertEqual(self.count(im, (31, 0, 91, 60), (70, 230, 140)), 0)
        self.assertGreater(self.count(im, (99, 0, 184, 60), (250, 250, 250), 60), 40)  # ARRIVAL hh:mm, DISTANCE 12.3 km
        self.assertEqual(self.count(im, (0, 0, 30, 30), (250, 250, 250), 255), 0)     # the unit's corner empty
        # lanes: not grey, can white, recommended green
        self.assertGreater(self.count(im, (60, 63, 184, 89), (70, 230, 140)), 30)
        self.assertGreater(self.count(im, (60, 63, 184, 89), (250, 250, 250)), 30)
        self.assertGreater(self.count(im, (0, 63, 184, 89), (95, 95, 95), 20), 30)
        sent = self.sent(out)
        self.assertTrue([l for l in sent if l.split()[1:7] == ['82', '02', '204', '00', '26', '01']])
        self.assertTrue([l for l in sent if l.split()[1:4] == ['82', '02', 'c05'] and l.split()[4:6] in (['00', '2c'], ['00', '2d'])])
        # the HUD's polygon cells hidden when it went on
        for c in ('1f', '20', '23', '24'):
            self.assertIn('0 82 02 204 00 %s 00' % c, sent)

    def test_route_stages(self):
        near = self.image(self.pics(self.run_g('bgon\nbgroute', route=dict(ms=2, dist=400)))[0])
        self.assertGreater(self.count(near, (99, 0, 184, 60), (215, 215, 215), 30), 40)  # THEN, the small arrow
        self.assertGreater(self.count(near, (31, 0, 91, 60), (250, 250, 250)), 300)
        now = self.image(self.pics(self.run_g('bgon\nbgroute', route=dict(ms=3, dist=80)))[0])
        self.assertGreater(self.count(now, (31, 0, 91, 60), (70, 230, 140)), 300)      # the arrow green now
        rb = self.image(self.pics(self.run_g('bgon\nbgroute', route=dict(ms=2, dist=300, type=30)))[0])
        self.assertGreater(self.count(rb, (110, 15, 175, 55), (70, 230, 140)), 60)     # EXIT 3 in green
        # an app without a maneuver state: by distance
        nd = self.image(self.pics(self.run_g('bgon\nbgroute', route=dict(ms=0, dist=60)))[0])
        self.assertGreater(self.count(nd, (31, 0, 91, 60), (70, 230, 140)), 300)

    def test_night_colours(self):
        n3 = self.image(self.pics(self.run_g('night 1\nbgon\nbgroute', route={}))[0])
        self.assertGreater(self.count(n3, (31, 0, 91, 60), (251, 116, 59)), 300)        # orange arrow
        self.assertGreater(self.count(n3, (60, 63, 184, 89), (70, 230, 140)), 30)       # recommended green
        # v1.9.18: the night colours' choice is gone (orange and green, its default); an old hud_night_col changes nothing
        n2 = self.image(self.pics(self.run_g('night 1\nbgon\nbgroute', route={}, night_col=2))[0])
        self.assertGreater(self.count(n2, (60, 63, 184, 89), (70, 230, 140)), 30)
        self.assertGreater(self.count(n2, (31, 0, 91, 60), (251, 116, 59)), 300)

    def test_no_copies_of_our_polygons(self):
        out = self.run_g('bgon\nlanes\ncompass')
        sent = self.sent(out)
        i = [k for k, l in enumerate(sent) if 'v1.9.16' in l]
        tail = [l for l in sent if l.split()[2] == '02' and l.split()[3] == '21d']
        self.assertFalse(tail, tail[:3])
        self.assertTrue([l for l in sent if l.split()[2] == '00' and l.split()[3] == '21d'])  # the cluster still gets them

    def test_without_a_route(self):
        out = self.run_g('bgon\ngps 1c2 4\nbgoff 1 1\nbgoff 1 1\ngps 384 4\nclock 200000\nbgoff 1 1\ndisttext')
        p = self.pics(out)
        self.assertEqual([x[1] for x in p], ['1', '0', '1'])
        im = self.image(p[0])
        self.assertGreater(self.count(im, (0, 0, 184, 50), (250, 250, 250), 60), 100)   # DRIVE TIME, DISTANCE, the numbers
        self.assertGreater(self.count(im, (0, 70, 184, 89), (200, 200, 200), 60), 15)   # the tape's letters
        self.assertGreater(self.count(im, (85, 57, 100, 66), (70, 230, 140)), 10)      # its pointer
        sent = self.sent(out)
        # the distance text: the cluster gets the driving time, the HUD an empty text
        d0 = [l for l in sent if l.split()[1:6] == ['82', '00', '210', '00', '1b']]
        d2 = [l for l in sent if l.split()[1:6] == ['82', '02', '210', '00', '1b']]
        self.assertTrue(d0 and d2)
        self.assertNotEqual(d0[-1].split()[6:], d2[-1].split()[6:])
        self.assertEqual(d2[-1].split()[7:], ['00'] if d2[-1].split()[6] != '00' else ['00', '00'])
        lost = self.image(self.pics(self.run_g('bgon\nbgoff 0 1'))[0])                  # no GPS: grey, no blue pointer
        self.assertEqual(self.count(lost, (85, 57, 100, 66), (70, 230, 140)), 0)

    def test_warning_hides(self):
        out = self.run_g('bgon\nbgroute\nhold 1\nbgroute\nhold 0\nbgroute', route={})
        p = self.pics(out)
        self.assertEqual(p[0][1], '1')
        self.assertEqual(p[1][1:3], ['0', '0'])  # hidden, nothing sent
        self.assertEqual(p[2][1], '1')            # drawn again after it

    def test_cluster_lanes_can_bright(self):
        def colour4(code):
            out = self.run_h('detect\nlanecell %x' % code)
            sent = self.sent(out)
            n, col = 0, None
            for l in sent:
                f = l.split()
                if f[2] != '00':
                    continue
                if f[3] == '21b':
                    col = f[6]
                elif f[3] == '21d' and f[5] in ('23', '24'):
                    n += col == '04'
            return n
        # left not, straight can, right recommended: the straight lane bright as the recommended one (v1.9.16)
        self.assertEqual(colour4(0x012), colour4(0x022))
        self.assertGreater(colour4(0x012), colour4(0x002))
