// ---- CPA_own v1.9.16: the HUD's guidance as one bitmap (the owner, 2026-12-14 15:05-18:55; the project's hud-184x89-ideas,
// lane-rules, bitmap-apply-plan, hud-compass-ideas, hud-more-info-ideas) ----
// Included by hud.h inside namespace hud, after the bitmap tests (it uses their cell coding: g_cv, cvPix, cvCode).
// With Setup > "HUD bitmap guidance" (switch file hud_bitmap, off by default) on a 6WB with copies to the HUD (82/02), the HUD
// gets no copies of our picture and lane cells (31/32, 35/36: call()'s copies and the lane-cell loops skip them, bgPolyOff) and
// shows instead one picture of 184 x 89 in its junction-view cell 44/45 (frame 38; car 2026-12-14, v1.9.15), in full colour:
//   main screen (x 31..90, rows 0..59): the turn, 60 px; sky blue at the turn ("now")
//   side screen (x 99..183, centre 141): far from the turn ARRIVAL hh:mm / DISTANCE to the destination; near it THEN + the turn
//     after it, small, and its distance; at a roundabout with an exit number EXIT n
//   bottom (rows 63..88): the lanes, 26 rows (7 lanes 25, 8 lanes 22), as the app sends them: recommended sky blue, can white,
//     not grey, a lane's other ways grey (lane-rules, 17:08)
//   the top left (x 0..30, rows 0..29) stays empty: the distance text's unit comes into the cell there (v1.9.15 R1: "m" x 2..15)
// Stages by the app's maneuver state (0x5201 field 2; Naver's logs: prepare from about 600 m, execute from about 80..90 m): 0 / 1
// far, 2 near, 3 now; an app that never sends 2 or 3: 600 m / 90 m. Without a route (Setup's position / compass options):
// DRIVE TIME and DISTANCE (the drive's metres by the GPS speed, from the ignition, kept over CarPlay reconnections in
// /dev/shmem/carplaymenu-odo) and a compass tape (32 rows, 1.6 px a degree); the HUD's distance text is empty then (the cluster
// keeps the driving time). Colours by day and by the night colour chosen (Setup > HUD night colours: 1 day colours dimmed, 2 the
// stock night look, 3 orange with sky blue for now / recommended, the default; file hud_night_col).
// A picture goes when what it shows changes: into the hidden cell (RemoveAll, then its C05 calls, each answered), then shown
// without waiting (the old one hidden first, swapped, the new one shown: v1.9.16-plan B3, before its test says otherwise). During a
// speed camera warning or the BMW navigation's guidance our cell is hidden and drawn again after.
// g_bgOn: in use (bgCheck); g_bgDirty: draw again even if nothing changed; g_bgFrameOk: frame 38 shown and its texts emptied
// since something may have hidden it (declared at the top of hud.h)
volatile u16 g_bgShown;  // the cell shown (0x2c / 0x2d), 0 none
volatile u32 g_bgKey, g_bgSentMs, g_bgPics, g_bgFails, g_bgLen;
// v1.9.17 (the 2026-12-14 19:45 drive): a picture not taken is not sent again at once: kBgRetryMs later; kBgGiveUp in a row turn the
// bitmap off for this connection (mm-ipod starts anew with the next one), the HUD gets our polygons again
volatile u32 g_bgFailRow, g_bgRetryAt;
volatile bool g_bgGaveUp;
const u32 kBgRetryMs = 10000, kBgGiveUp = 3;
const u16 kBgFrame = 0x26, kBgA = 0x2c, kBgB = 0x2d;
u8 g_bgPic[24576];
enum {
  cArrow,
  cNow,
  cSide,
  cSmall,
  cLabel,
  cValue,
  cUnit,
  cLine,
  cRec,
  cCan,
  cNot,
  cMaj,
  cMin,
  cTick,
  cPtr,
  cExit,
  cBgN
};
struct BgRgb {
  u8 r, g, b;
};
const BgRgb kBgPal[4][cBgN] = {
  // day
  { { 250, 250, 250 },
    { 70, 185, 255 },
    { 120, 135, 155 },
    { 215, 215, 215 },
    { 165, 165, 165 },
    { 250, 250, 250 },
    { 165, 165, 165 },
    { 70, 70, 70 },
    { 70, 185, 255 },
    { 250, 250, 250 },
    { 95, 95, 95 },
    { 250, 250, 250 },
    { 165, 165, 165 },
    { 130, 130, 130 },
    { 70, 185, 255 },
    { 70, 185, 255 } },
  // night 1: the day's colours dimmed
  { { 215, 215, 215 },
    { 60, 160, 240 },
    { 90, 100, 115 },
    { 185, 185, 185 },
    { 150, 150, 150 },
    { 215, 215, 215 },
    { 150, 150, 150 },
    { 60, 60, 60 },
    { 60, 160, 240 },
    { 215, 215, 215 },
    { 75, 75, 75 },
    { 215, 215, 215 },
    { 150, 150, 150 },
    { 110, 110, 110 },
    { 60, 160, 240 },
    { 60, 160, 240 } },
  // night 2: the stock night look (orange, white where the way goes)
  { { 251, 116, 59 },
    { 230, 230, 225 },
    { 149, 39, 27 },
    { 220, 100, 50 },
    { 190, 90, 45 },
    { 251, 116, 59 },
    { 190, 90, 45 },
    { 90, 40, 30 },
    { 230, 230, 225 },
    { 251, 116, 59 },
    { 149, 39, 27 },
    { 251, 116, 59 },
    { 190, 90, 45 },
    { 150, 60, 35 },
    { 230, 230, 225 },
    { 230, 230, 225 } },
  // night 3: orange, sky blue for now and the recommended lanes (default)
  { { 251, 116, 59 },
    { 60, 160, 240 },
    { 149, 39, 27 },
    { 220, 100, 50 },
    { 190, 90, 45 },
    { 251, 116, 59 },
    { 190, 90, 45 },
    { 90, 40, 30 },
    { 60, 160, 240 },
    { 251, 116, 59 },
    { 149, 39, 27 },
    { 251, 116, 59 },
    { 190, 90, 45 },
    { 150, 60, 35 },
    { 60, 160, 240 },
    { 60, 160, 240 } },
};
int bgPalOf() {
  if (g_night != 1)
    return 0;
  int k = g_bgNightCol;
  return k < 1 || k > 3 ? 3 : k;
}
const BgRgb &bgC(int pal, int c) {
  return kBgPal[pal][c];
}
// a pixel of colour c at coverage a (0..255), alpha scaled by f/256
void bgPix(int x, int y, const BgRgb &c, u32 a) {
  if (!a)
    return;
  u8 s[4] = { (u8)a, c.b, c.g, c.r };
  cvPix(x, y, s);
}
// a piece put with its offset from (x, y); mir: mirrored inside a square of mw px whose left edge is x
void bgPut(u32 i, int x, int y, const BgRgb &c, bool mir = false, int mw = 0, u32 fade = 256) {
  if (i >= sizeof bg::kPc / sizeof bg::kPc[0])
    return;
  const bg::Pc &p = bg::kPc[i];
  const u8 *d = bg::kData + p.at, *e = d + p.n;
  u32 w = p.w, h = p.h, col = 0, row = 0;
  while (d < e && row < h) {
    u8 cc = *d++;
    u32 run = cc >= 0x80 ? cc - 0x7fu : cc + 1u;
    for (u32 q = 0; q < run && row < h; q++) {
      u8 v = cc >= 0x80 ? *d : d[q];
      if (v) {
        int px = p.dx + (int)col;
        bgPix(mir ? x + mw - 1 - px : x + px, y + p.dy + (int)row, c, fade >= 256 ? v : (v * fade) >> 8);
      }
      if (++col == w)
        col = 0, row++;
    }
    d += cc >= 0x80 ? 1 : run;
  }
}
int bgAdv(u32 i) {
  return i < sizeof bg::kPc / sizeof bg::kPc[0] ? bg::kPc[i].adv : 0;
}
// digits ':' '.' at size z (0: 23 px, 1: 18 px, 2: 36 px, 3: 11 px), and a unit after them (uz 0: 10 px, 1: 9 px; unit -1: none),
// centred on cx at the baseline y
int bgGlyph(int z, char ch) {
  return ch >= '0' && ch <= '9' ? bg::kNum[z][ch - '0'] : ch == ':' ? bg::kNum[z][10] : ch == '.' ? bg::kNum[z][11] : -1;
}
void bgValue(int cx, int y, const char *s, int z, int unit, int uz, const BgRgb &cv, const BgRgb &cu) {
  int w = 0;
  for (const char *q = s; *q; q++) {
    int g = bgGlyph(z, *q);
    if (g >= 0)
      w += bgAdv((u32)g);
  }
  int uw = unit >= 0 && unit < 5 ? 2 + bgAdv(bg::kUnit[uz][unit]) : 0;
  int x = cx - ((w + uw) >> 1);
  for (const char *q = s; *q; q++) {
    int g = bgGlyph(z, *q);
    if (g < 0)
      continue;
    bgPut((u32)g, x, y, cv);
    x += bgAdv((u32)g);
  }
  if (uw)
    bgPut(bg::kUnit[uz][unit], x + 2, y, cu);
}
void bgWord(int cx, int y, int word, const BgRgb &c) {
  u32 i = bg::kWord[word];
  bgPut(i, cx - (bgAdv(i) >> 1), y, c);
}
void bgRect(int x0, int y0, int x1, int y1, const BgRgb &c, u32 a = 255) {
  for (int y = y0; y <= y1; y++)
    for (int x = x0; x <= x1; x++)
      bgPix(x, y, c, a);
}
// the turn picture of type t (exit angle a, side 1 = left-hand traffic) in a square of size z (0: 60 px, 1: 30 px) at (x, y)
void bgTurn(const Guide &g, u32 t, int a, u32 side, int z, int x, int y, const BgRgb &route, const BgRgb &sideC, bool number) {
  bool lht = side == 1;
  if (t == 6 || t == 7 || t == 19 || (t >= 28 && t <= 46)) {
    int ga = lht ? -a : a;
    int aa = t == 19 ? -140 : ga < -150 ? -150 : ga > 150 ? 150 : ga;
    int best = 0, bd = 1000;
    for (int i = 0; i < art::kRbN; i++) {
      if (art::kRbAngle[i] == -140 && t != 19)
        continue;
      int dd = art::kRbAngle[i] - aa;
      dd = dd < 0 ? -dd : dd;
      if (dd < bd)
        bd = dd, best = i;
    }
    int S = bg::kArrowPx[z];
    bgPut(bg::kRb[z][best][1], x, y, sideC, lht, S);
    bgPut(bg::kRb[z][best][0], x, y, route, lht, S);
    if (number && z == 0 && t >= 28) {  // the exit number in the ring (never mirrored), 11 px
      char nb[4];
      snprintf(nb, sizeof nb, "%u", t - 27);
      int cx = x + bg::kRbCentre[best][lht ? 2 : 0], cy = y + bg::kRbCentre[best][1];
      bgValue(cx, cy + 4, nb, 3, -1, 0, route, route);
    }
    return;
  }
  u32 tt = t < 54 ? t : 0;
  Guide m = g;
  m.type = tt;
  m.angle = a;
  m.side = side;
  bool mir = (bg::kTurnOf[tt][1] != 0) != artMirror(m);
  int S = bg::kArrowPx[z];
  u32 k = bg::kTurnOf[tt][0];
  bgPut(bg::kTurn[z][k][1], x, y, sideC, mir, S);
  bgPut(bg::kTurn[z][k][0], x, y, route, mir, S);
}
// the lanes in the bottom rows, centred; recommended / can / not by the app's status (lane-rules 17:08)
void bgLanes(const Guide &g, int pal) {
  u32 nl = g.nl > 8 ? 8 : g.nl;
  if (!nl)
    return;
  int z = nl <= 6 ? 0 : nl == 7 ? 1 : 2, gap = nl <= 6 ? 3 : 2;
  int w = bg::kLaneW[z], h = bg::kLaneH[z];
  int span = (int)nl * w + ((int)nl - 1) * gap, x0 = (184 - span) >> 1;
  bool lht = g.side == 1;
  for (u32 i = 0; i < nl; i++) {
    const Lane &L = g.lanes[i];
    int cell = laneCellOf(L, lht);
    if (cell < 0 || cell >= art::kLaneCellN)
      continue;
    int x = x0 + (int)i * (w + gap), y = 89 - h;
    const BgRgb &way = bgC(pal, L.status >= 2 ? cRec : L.status == 1 ? cCan : cNot);
    bgPut(bg::kLane[z][cell][1], x, y, bgC(pal, cNot), lht, w);
    bgPut(bg::kLane[z][cell][0], x, y, way, lht, w);
  }
}
// "450 m" -> "450" and the unit's index (km 0, mi 1, m 2, yd 3, ft 4), -1 when none
int bgSplit(const char *s, char *num, u32 cap) {
  u32 k = 0;
  const char *q = s;
  while (*q == ' ')
    q++;
  while (*q && *q != ' ' && k + 1 < cap) {
    char c = *q++ == ',' ? '.' : q[-1];
    if ((c >= '0' && c <= '9') || c == '.' || c == ':')
      num[k++] = c;
  }
  num[k] = 0;
  while (*q == ' ')
    q++;
  if (q[0] == 'k' && q[1] == 'm')
    return 0;
  if (q[0] == 'm' && q[1] == 'i')
    return 1;
  if (q[0] == 'm')
    return 2;
  if (q[0] == 'y')
    return 3;
  if (q[0] == 'f')
    return 4;
  return -1;
}
// the arrival time in the car's time ("14:32"), "" when not known
void bgEta(u32 eta, char *o, u32 cap) {
  o[0] = 0;
  if (!eta)
    return;
  int tz = g_carTzMin;
  if (tz == 0x7fffffff)
    tz = 540;  // the car's clock not seen yet: Korean time (as usb.sh)
  u32 loc = sod86400((u32)((int)eta + tz * 60 + 86400 * 4));
  u32 m = div60(loc / 60u);
  snprintf(o, cap, "%u:%02u", m, loc / 60u - m * 60);
}
// stage: 0 far, 1 near, 2 now
bool g_bgMsSeen;  // the app has sent a maneuver state of 2 or 3 this session
u32 bgStage(const Guide &g) {
  if (g.ms >= 3)
    g_bgMsSeen = true;
  if (g_bgMsSeen)
    return g.ms == 4 ? 2 : g.ms == 3 ? 1 : 0;
  return g.dist <= 90 ? 2 : g.dist <= 600 ? 1 : 0;
}
bool bgRbType(u32 t) {
  return t == 6 || t == 7 || t == 19 || (t >= 28 && t <= 46);
}
bool bgPin(u32 t) {  // the start marker and the arrivals: no side screen of a turn after
  return t == 10 || t == 11 || t == 12 || t == 24 || t == 25 || t == 27;
}
// the route's picture; returns its key (what it shows) in *key
void bgRouteCv(const Guide &g, u32 stage) {
  int pal = bgPalOf();
  memset(g_cv, 0, sizeof g_cv);
  bgTurn(g, g.type, g.angle, g.side, 0, 31, 0, bgC(pal, stage == 2 ? cNow : cArrow), bgC(pal, cSide), true);
  bgRect(95, 6, 95, 53, bgC(pal, cLine));
  const int cx = 141;
  bool exitNo = bgRbType(g.type) && g.type >= 28 && stage >= 1;
  if (exitNo) {
    bgWord(cx, 11, bg::kWExit, bgC(pal, cLabel));
    char nb[4];
    snprintf(nb, sizeof nb, "%u", g.type - 27);
    bgValue(cx, 50, nb, 2, -1, 0, bgC(pal, cExit), bgC(pal, cExit));
  } else if (stage >= 1 && g.hasNext && !bgPin(g.type) && !bgPin(g.nType)) {
    bgWord(cx, 11, bg::kWThen, bgC(pal, cLabel));
    bgTurn(g, g.nType, g.nAngle, g.nSide, 1, 103, 18, bgC(pal, cSmall), bgC(pal, cSide), false);
    char nb[16];
    int u = bgSplit(g.nStr, nb, sizeof nb);
    bgValue(159, 42, nb, 1, u, 1, bgC(pal, cValue), bgC(pal, cUnit));
  } else if (g.type != 10 && g.type != 12 && g.type != 24 && g.type != 25 && g.type != 27) {
    char t[8], rn[16];
    bgEta(g.eta, t, sizeof t);
    if (t[0]) {
      bgWord(cx, 11, bg::kWArrival, bgC(pal, cLabel));
      bgValue(cx, 29, t, 1, -1, 1, bgC(pal, cValue), bgC(pal, cUnit));
    }
    if (g.remS[0]) {
      int u = g.remUnits <= 4 ? (int)g.remUnits : -1;
      u32 k = 0;
      for (const char *q = g.remS; *q && k + 1 < sizeof rn; q++)
        if ((*q >= '0' && *q <= '9') || *q == '.' || *q == ',')
          rn[k++] = *q == ',' ? '.' : *q;
      rn[k] = 0;
      bgWord(cx, 41, bg::kWDistance, bgC(pal, cLabel));
      bgValue(cx, 58, rn, 1, u, 1, bgC(pal, cValue), bgC(pal, cUnit));
    }
  }
  bgLanes(g, pal);
}
// the compass tape: 32 rows from y0, the heading in tenths of a degree, 1.6 px a degree; grey when the GPS is lost
void bgTape(int y0, u32 hdg10, bool lost, int pal) {
  const BgRgb &maj = bgC(pal, lost ? cNot : cMaj), &mn = bgC(pal, lost ? cNot : cMin), &tick = bgC(pal, lost ? cNot : cTick);
  const int cx = 92;
  // every 5 degrees within +-60 of the heading: x = cx + (a * 10 - hdg10) * 16 / 100
  int h = (int)hdg10;
  int a0 = (h - 600 + 7200) / 50 * 5 - 720;  // a multiple of 5 degrees at or below the heading - 60 (may be below 0)
  for (int a = a0; a <= a0 + 125; a += 5) {
    int off = a * 10 - h;  // tenths of a degree from the heading
    int x = cx + (off >= 0 ? (off * 16 + 50) / 100 : -((-off * 16 + 50) / 100));
    if (x < 0 || x > 183)
      continue;
    int ed = x < 92 ? x : 183 - x;  // the ends fade over 33 px
    u32 f = ed >= 33 ? 256 : (u32)(ed * 256 / 33);
    int aa = ((a % 360) + 360) % 360;
    bool card = aa % 90 == 0, half = aa % 45 == 0;
    int len = half ? 6 : aa % 15 == 0 ? 4 : 2;
    const BgRgb &tc = card ? maj : half ? mn : tick;
    for (int y = y0 + 8; y < y0 + 8 + len; y++) {
      bgPix(x, y, tc, (255 * f) >> 8);
      if (half)
        bgPix(x + 1, y, tc, (255 * f) >> 8);
    }
    if (half) {
      u32 di = (u32)(aa / 45);
      u32 i = bg::kDir[di & 7];
      bgPut(i, x + 1 - (bgAdv(i) >> 1), y0 + 30, card ? maj : mn, false, 0, f);
    }
  }
  bgPut(bg::kPointer, cx + 1, y0, bgC(pal, lost ? cNot : cPtr));
}
// the drive's metres: the GPS speed summed (g_odoCm) from the ignition; kept in /dev/shmem over a CarPlay reconnection
#define HUD_ODO "/dev/shmem/carplaymenu-odo"
volatile u32 g_bgOdoBase, g_bgOdoAdd;
volatile bool g_bgOdoRead;
u32 bgDriveM() {
  if (!g_bgOdoRead) {
    g_bgOdoRead = true;
    int fd = open(HUD_ODO, 0);
    if (fd >= 0) {
      char b[24];
      long n = read(fd, b, sizeof b - 1);
      close(fd);
      if (n > 0) {
        b[n] = 0;
        g_bgOdoAdd = num(b);  // metres of this drive before this process
      }
    }
  }
  u32 m = div100(g_odoCm);
  return g_bgOdoAdd + (m > g_bgOdoBase ? m - g_bgOdoBase : 0);
}
void bgOdoSave() {
  static u32 last;
  u32 m = bgDriveM();
  if (m == last)
    return;
  last = m;
  int fd = open(HUD_ODO, 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
  if (fd >= 0) {
    char b[16];
    int n = snprintf(b, sizeof b, "%u\n", m);
    long w = write(fd, b, (unsigned long)n);
    (void)w;
    close(fd);
  }
}
void bgIgnitionOn() {  // ignSeen: the driving time starts again, and so does the distance
  g_bgOdoAdd = 0;
  g_bgOdoBase = div100(g_odoCm);
  g_bgOdoRead = true;
  bgOdoSave();
}
void bgOffCv(bool trip, bool tape) {
  int pal = bgPalOf();
  memset(g_cv, 0, sizeof g_cv);
  if (trip) {
    char t[12], d[16];
    driveText(t, sizeof t);
    u32 m = bgDriveM(), hm = div100(m);  // tenths of a km
    u32 km = hm / 10u;
    if (km >= 1000)
      snprintf(d, sizeof d, "%u", km);
    else
      snprintf(d, sizeof d, "%u.%u", km, hm - km * 10);
    bgWord(46, 20, bg::kWDriveTime, bgC(pal, cLabel));
    bgValue(46, 44, t, 0, -1, 0, bgC(pal, cValue), bgC(pal, cUnit));
    bgWord(138, 20, bg::kWDistance, bgC(pal, cLabel));
    bgValue(138, 44, d, 0, 0, 0, bgC(pal, cValue), bgC(pal, cUnit));
    bgRect(91, 9, 91, 44, bgC(pal, cLine));
  }
  if (tape)
    bgTape(57, g_gpsHdg, !gpsLive() || g_gpsFix != 4, pal);
}
// ---- sending ----
// to the HUD, waited for: 1 taken, -1 refused, 0 no answer. v1.9.17: C05 goes as type 1 (MOST High), in one call, as the bitmap
// tests that showed (v1.9.13: type 1 at once the fastest; the control channel, type 0, takes about 200 bytes a call). v1.9.16 sent it
// with the drawing's type 0: the HUD refused every picture (0c 02, then 0c 01 for each of its parts) and, sent again each tick, the
// refusals filled the MOST control channel (2026-12-14: CarPlay's sound broke, the head unit's screen went to "no signal"). C05 is
// judged by C05's own answers (g_c05Ack / g_c05Err), the other calls by any answer of the HUD as before.
int bgCall(u16 fkt, const u8 *d, u32 n, u32 waitMs = 1500) {
  u16 host = g_hostOf[1];
  if (!host)
    return 0;
  bool pic = fkt == 0xC05;
  volatile u32 *ack = pic ? &g_c05Ack : &g_bmAck, *err = pic ? &g_c05Err : &g_bmErr;
  u32 a0 = *ack, e0 = *err, t0 = nowMs();
  noteSent(fkt, d, n);
  if (!send(host, kFBlock, 2, fkt, kOpStartResultAck, d, n, pic ? 1 : g_tx))
    return 0;
  while (nowMs() - t0 < waitMs) {
    if (*ack != a0)
      return 1;
    if (*err != e0)
      return -1;
    usleep(1000);
  }
  return 0;
}
bool bgWaiting() {  // after a picture not taken, until g_bgRetryAt
  return g_bgRetryAt && (int)(nowMs() - g_bgRetryAt) < 0;
}
void bgText(u16 h, const char *s) {  // a HUD text, ISO-8859-15
  u8 d[48];
  u32 n = 0;
  d[n++] = (u8)(h >> 8);
  d[n++] = (u8)h;
  d[n++] = 1;
  for (const char *q = s; *q && n < 44; q++)
    d[n++] = (u8)*q;
  d[n++] = 0;
  tSend(2, kSetText, d, n);
}
// the HUD's picture and lane cells hidden (ours are not copied there while the bitmap is on)
void bgPolyOff() {
  u16 a = mirrorHandle(hBufA), b = mirrorHandle(hBufB);
  tHB(2, kSetVisibility, a, 0);
  tHB(2, kSetVisibility, b, 0);
  tHB(2, kRemoveAll, kLaneA, 0);
  tHB(2, kRemoveAll, kLaneB, 0);
  tHB(2, kSetVisibility, kLaneA, 0);
  tHB(2, kSetVisibility, kLaneB, 0);
  g_laneShown[1] = 0;
}
// our cell hidden (a warning, the BMW navigation, no route and nothing to show); frame too: when the bitmap is turned off
void bgHide(bool frame) {
  if (g_bgShown) {
    tHB(2, kSetVisibility, g_bgShown, 0);
    tHB(2, kRemoveAll, g_bgShown, 0);
    g_bgShown = 0;
  }
  if (frame) {
    tHB(2, kSetVisibility, kBgFrame, 0);
    g_bgFrameOk = false;
  }
  g_bgKey = 0;
}
bool bgSend(const char *what) {
  u32 len = cvCode(g_bgPic, sizeof g_bgPic);
  g_bgLen = len;
  if (!len) {
    g_bgFails++;
    return false;
  }
  u32 t0 = nowMs();
  u16 next = g_bgShown == kBgA ? kBgB : kBgA, old = g_bgShown;
  u8 rm[2] = { (u8)(next >> 8), (u8)next };
  bgCall(kRemoveAll, rm, 2);
  const u32 seg = kBmSegMax;
  u32 segs = 0;
  for (u32 o = 0; o < len; o += seg)
    segs++;
  for (u32 k = 0, o = 0; k < segs; k++, o += seg) {
    u32 part = len - o < seg ? len - o : seg;
    u8 *m = g_bmMsg;
    m[0] = (u8)(next >> 8), m[1] = (u8)next, m[2] = m[3] = m[4] = m[5] = 0;
    m[6] = 0x81, m[7] = (u8)(k + 1), m[8] = (u8)segs, m[9] = 0;
    memcpy(m + 10, g_bgPic + o, part);
    int r = bgCall(0xC05, m, 10 + part, 3000);
    if (r <= 0) {
      g_bgFails++;
      g_bgFailRow++;
      g_bgRetryAt = (nowMs() + kBgRetryMs) | 1;
      if (g_bgFailRow >= kBgGiveUp)
        g_bgGaveUp = true;  // bgCheck turns it off
      if (g_bgFails <= 20 && g_log) {
        char e[200];
        snprintf(e, sizeof e,
                 "CarPlayMenu: HUD: v1.9.17 bitmap guidance: the picture was not taken (%u bytes, %s %02x %02x), %u in a row: %s", len,
                 r < 0 ? "refused" : "no answer in 3 s", r < 0 ? g_c05ErrCode : 0, r < 0 ? g_c05ErrInfo : 0, g_bgFailRow,
                 g_bgGaveUp ? "the bitmap off for this connection" : "again in 10 s");
        logT(e);
      }
      return false;
    }
  }
  g_bgFailRow = 0;
  g_bgRetryAt = 0;
  if (!g_bgFrameOk) {  // frame 38 shown, its own texts emptied (v1.9.15)
    bgText(0x29, "");
    bgText(0x2a, "");
    bgText(0x2b, "");
    g_bgFrameOk = true;
  }
  tHB(2, kSetVisibility, kBgFrame, 1);
  if (old) {  // B3: the old one hidden, swapped, the new one shown, no waiting
    tHB(2, kSetVisibility, old, 0);
    u8 sw[4] = { (u8)(old >> 8), (u8)old, (u8)(next >> 8), (u8)next };
    tSend(2, kSwitchVisibility, sw, 4);
  }
  tHB(2, kSetVisibility, next, 1);
  g_bgShown = next;
  g_bgSentMs = nowMs() ? nowMs() : 1;
  g_bgPics++;
  if ((g_bgPics <= 40 || verbose()) && g_log) {
    char m[200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.9.16 bitmap guidance: %s: %u bytes in %u ms", what, len, nowMs() - t0);
    logT(m);
  }
  return true;
}
u32 bgMix(u32 h, u32 v) {
  return (h ^ v) * 16777619u;
}
// the route's step (worker, every tick with a route)
void bgRoute(const Guide &g) {
  if (!g_bgOn)
    return;
  bgOdoSave();
  if (held()) {
    if (g_bgShown)
      bgHide(false);
    g_bgDirty = true;
    return;
  }
  if (bgWaiting() || g_bmOn)  // v1.9.17: also while a bitmap test runs (it uses the same message buffer)
    return;
  u32 st = bgStage(g);
  u32 h = 2166136261u;
  h = bgMix(h, 1);
  h = bgMix(h, g.type), h = bgMix(h, (u32)g.angle), h = bgMix(h, g.side), h = bgMix(h, st), h = bgMix(h, (u32)bgPalOf());
  h = bgMix(h, g.hasNext ? g.nType * 1000u + (u32)(g.nAngle + 500) : 0), h = bgMix(h, g.nSide);
  for (const char *q = g.nStr; *q; q++)
    h = bgMix(h, (u8)*q);
  char t[8];
  bgEta(g.eta, t, sizeof t);
  for (const char *q = t; *q; q++)
    h = bgMix(h, (u8)*q);
  for (const char *q = g.remS; *q; q++)
    h = bgMix(h, (u8)*q);
  h = bgMix(h, g.remUnits);
  for (u32 i = 0; i < g.nl && i < 8; i++) {
    const Lane &L = g.lanes[i];
    h = bgMix(h, L.status * 7919u + (u32)(L.hl + 2000));
    for (u32 j = 0; j < L.na && j < 4; j++)
      h = bgMix(h, (u32)(L.ang[j] + 2000));
  }
  h = bgMix(h, g.nl);
  if (!h)
    h = 1;
  if (h == g_bgKey && !g_bgDirty)
    return;
  // a change of the far screen's numbers alone (arrival minute, remaining distance) waits 5 s after the last picture
  static u32 farKey;
  u32 fk = bgMix(bgMix(bgMix(g.type, (u32)g.angle), st), g.nl);
  if (!g_bgDirty && st == 0 && fk == farKey && g_bgSentMs && nowMs() - g_bgSentMs < 5000)
    return;
  bgRouteCv(g, st);
  char m[120];
  snprintf(m, sizeof m, "route, maneuver %u type %u, %s, %u lanes, %s", g.index, g.type,
           st == 2   ? "now"
           : st == 1 ? "near"
                     : "far",
           g.nl, bgPalOf() ? "night" : "day");
  if (bgSend(m)) {
    g_bgKey = h;
    farKey = fk;
    g_bgDirty = false;
  }
}
// without a route (worker, with the position or compass options); nothing to show: hidden
void bgOffRoute(bool trip, bool tape) {
  if (!g_bgOn)
    return;
  bgOdoSave();
  if (held()) {
    if (g_bgShown)
      bgHide(false);
    g_bgDirty = true;
    return;
  }
  if (!trip && !tape) {
    if (g_bgShown)
      bgHide(false);
    return;
  }
  if (bgWaiting() || g_bmOn)  // v1.9.17: also while a bitmap test runs (it uses the same message buffer)
    return;
  bool lost = !gpsLive() || g_gpsFix != 4;
  u32 h = 2166136261u;
  h = bgMix(h, 2);
  h = bgMix(h, trip), h = bgMix(h, tape), h = bgMix(h, lost), h = bgMix(h, (u32)bgPalOf());
  if (tape && !lost)
    h = bgMix(h, g_gpsHdg / 14u);  // the car's own step (1.4 degrees)
  if (trip) {
    char t[12];
    driveText(t, sizeof t);
    for (const char *q = t; *q; q++)
      h = bgMix(h, (u8)*q);
    h = bgMix(h, div100(bgDriveM()));
  }
  if (!h)
    h = 1;
  if (h == g_bgKey && !g_bgDirty)
    return;
  if (!g_bgDirty && g_bgSentMs && nowMs() - g_bgSentMs < 900)  // at most a picture a second (the heading comes once a second)
    return;
  bgOffCv(trip, tape);
  if (bgSend("no route: drive time, distance, compass")) {
    g_bgKey = h;
    g_bgDirty = false;
  }
}
// worker, every tick: the switch and the night colour (optRead), the HUD there; on <-> off
bool bgWanted() {
  return g_optBitmap && !g_bgGaveUp && g_6wb && g_mirror && g_hostOf[1] && !miniHud() && fixedHandles();
}
void bgCheck() {
  bool want = bgWanted();
  if (want == g_bgOn)
    return;
  g_bgOn = want;
  if (want) {
    logT("CarPlayMenu: HUD: v1.9.16 bitmap guidance on: the HUD shows cell 44/45 (frame 38), our polygons only on the cluster");
    bgPolyOff();
    g_bgFrameOk = false;
    g_bgDirty = true;
  } else {
    bgHide(true);
    tHB(2, kRemoveAll, kBgA, 0);
    tHB(2, kRemoveAll, kBgB, 0);
    logT(g_bgGaveUp ? "CarPlayMenu: HUD: v1.9.17 bitmap guidance off for this connection: 3 pictures in a row not taken; the HUD gets "
                      "our polygons again"
                    : "CarPlayMenu: HUD: v1.9.16 bitmap guidance off: the HUD gets our polygons again");
  }
  redrawSoon();
}
// the HUD's distance text without a route: empty while the bitmap shows the drive's time and distance (call()'s copies)
bool bgNoDistText() {
  return g_bgOn && !g_onScreen && g_optAddr;
}
