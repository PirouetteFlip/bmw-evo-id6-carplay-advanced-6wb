// ---- CPA_own v1.9.16: the HUD's guidance as one bitmap (the owner, 2026-12-14 15:05-18:55; the project's hud-184x89-ideas,
// lane-rules, bitmap-apply-plan, hud-compass-ideas, hud-more-info-ideas) ----
// Included by hud.h inside namespace hud, after the bitmap tests (it uses their cell coding: g_cv, cvPix, cvCode).
// v2.4: Setup > "HUD guidance picture" has three choices: the extended bitmap (hudbgx.h, the default), this one ("Standard bitmap",
// switch file hud_bitmap_basic) and the polygons (hud_polygon). The arrow is green from 150 m in both bitmaps.
// With Setup > "HUD bitmap guidance" (v2.3: on unless the switch file hud_polygon; v2.1-v2.2: "(beta)", off by default, switch
// file hud_bitmap_beta; v1.9.18-v2.0: on unless hud_bitmap_off; v1.9.16-17: hud_bitmap) on
// a 6WB with copies to the HUD (82/02), the HUD
// gets no copies of our picture and lane cells (31/32, 35/36: call()'s copies and the lane-cell loops skip them, bgPolyOff) and
// shows instead one picture of 184 x 89 in its junction-view cell 44/45 (frame 38; car 2026-12-14, v1.9.15), in full colour:
//   main screen (x 31..90, rows 0..59): the turn, 60 px; green at the turn ("now")
//   side screen (x 99..183, centre 141): far from the turn the time left (Setup > HUD: arrival time instead of time left, hud_eta:
//     the arrival time) over the distance left to the destination; near it the turn after it (36 px) over its distance (22 px: the
//     stock distance's digit height); at a roundabout with an exit number that number. v1.9.18 (the owner, 2026-12-14 21:48-22:43):
//     no labels (DRIVE TIME, ARRIVAL, THEN, EXIT were 8 px, unreadable on the HUD), Inter Display ExtraBold, the two lines 28 px,
//     left-aligned, centred on the divider (3 px, 94..96, rows 6..53). The departure screen (a route loaded here: the start marker
//     until the first turn, else the turn, for kDepartMs) has the time and distance left whatever the stage; the arrival screen
//     (the destination flag at the route's end, kBgArriveMs) the trip's time and distance since the route started
//   bottom (rows 63..88): the lanes, 26 rows (7 lanes 25, 8 lanes 22), as the app sends them: recommended green, can white,
//     not grey, a lane's other ways grey (lane-rules, 17:08)
//   the top left (x 0..30, rows 0..29) stays empty: the distance text's unit comes into the cell there (v1.9.15 R1: "m" x 2..15)
// Stages by the app's maneuver state (0x5201 field 2; Naver's logs: prepare from about 600 m, execute from about 80..90 m): 0 / 1
// far, 2 near, 3 now; an app that never sends 2 or 3: 600 m / 90 m. Without a route (Setup's position / compass options), v1.9.18:
// the north mark (a navigation arrow pointing to the north, 32 directions) in the left half, the drive's time over its distance
// (the drive's metres by the GPS speed, from the head unit's start, kept over CarPlay reconnections in /dev/shmem/carplaymenu-odo) in the
// right half, the divider on column 92 under the tape's pointer, and the compass tape in the lanes' rows (16 points, 1.4 px a
// degree, N E S W / NE SE SW NW in the tick row between 3 x 16 px ticks); the HUD's distance text is empty then (the cluster keeps
// the driving time). Colours by day and at night orange with green for now / recommended (v1.9.18: the night colours' choice
// is gone, this was its default).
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
u8 g_bgPic[65536];  // v2.3: room for the large cells' picture (24 KB before)
// ---- v2.3 (issue #13 by Dragonhaptic, an F10 LCI's HUD: cells 44 and 45 answered 286 x 115 and the HUD's own distance came over
// our arrow; the layout and sizes are the ones tried there): the HUD is asked the size of 44 / 45 when the bitmap turns on. 184 x 89 or
// no answer: as before. Both 286 x 115, or both at most 256 x 116 and not under 184 x 89: the picture is drawn at 184 x 89 in the
// large cells' layout (the distance under the arrow, the right column centred), scaled as large as fits with its proportions kept,
// and put at the bottom centre of the cell by the C05 position; the HUD's own distance and unit are emptied while it shows. A cell
// smaller than 184 x 89: no bitmap (the polygons). A large picture not taken: 184 x 89 for this connection.
const u32 kBigMaxW = 286, kBigMaxH = 116;
// v2.4: the layout used: 0 the picture of 184 x 89 below ("Standard bitmap": the switch file hud_bitmap_basic, or cells of another
// size), 1 the extended one for 184 x 89 cells, 2 for 286 x 115 (hudbgx.h)
bool g_bgExtBad;  // the extended picture not taken: the standard one for this connection
u8 g_cvBig[kBigMaxW * kBigMaxH * 4];
u32 g_bgSw, g_bgSh, g_bgX0, g_bgY0;
bool g_bgSmallCell;  // a cell answered less than 184 x 89
bool bgBigHidesDist() {
  return g_bgOn && (g_bgBig || g_bgExt) && g_bgShown;
}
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
  cNorth,  // v1.9.18: the tape's N
  cLong,   // v2.0: the tape's 45-degree bars
  cShort,  // v2.0: the tape's 22.5-degree bars
  cBgN
};
struct BgRgb {
  u8 r, g, b;
};
const BgRgb kBgPal[2][cBgN] = {
  // day
  { { 250, 250, 250 },
    { 70, 230, 140 },
    { 120, 135, 155 },
    { 215, 215, 215 },
    { 165, 165, 165 },
    { 250, 250, 250 },
    { 250, 250, 250 },  // v1.9.18: the units as the numbers (165 before)
    { 165, 165, 165 },  // v1.9.18: the divider brighter (70 before: hardly seen)
    { 70, 230, 140 },
    { 250, 250, 250 },
    { 95, 95, 95 },
    { 250, 250, 250 },
    { 165, 165, 165 },
    { 130, 130, 130 },
    { 70, 230, 140 },
    { 70, 230, 140 },
    { 255, 25, 25 },  // v2.0: a vivid red, day and night (the owner 10:29; 240, 70, 50 before: at night too near the orange)
    { 165, 165, 165 },
    { 95, 95, 95 } },
  // night: orange, green for now and the recommended lanes (v2.1: the accent green by day and at night, green before)
  { { 251, 116, 59 },
    { 70, 230, 140 },
    { 149, 39, 27 },
    { 220, 100, 50 },
    { 190, 90, 45 },
    { 251, 116, 59 },
    { 251, 116, 59 },
    { 190, 90, 45 },
    { 70, 230, 140 },
    { 251, 116, 59 },
    { 149, 39, 27 },
    { 251, 116, 59 },
    { 190, 90, 45 },
    { 150, 60, 35 },
    { 70, 230, 140 },
    { 70, 230, 140 },
    { 255, 25, 25 },
    { 190, 90, 45 },  // v2.0: as the cluster's tape at night (the owner 10:27, "A")
    { 149, 39, 27 } },
};
int bgPalOf() {
  if (g_bgWa && !g_optNightOrange)  // v3.0: a 6WA's HUD is white at night too
    return 0;
  return g_night == 1 ? 1 : 0;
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
// digits ':' '.' at size z (v1.9.18: 0 28 px, 1 22 px, 2 36 px, 3 11 px; each its own advance) and a unit after them (uz 0: 13 px,
// 1: 11 px; unit -1: none), at the baseline y
int bgGlyph(int z, char ch) {
  return ch >= '0' && ch <= '9' ? bg::kNum[z][ch - '0'] : ch == ':' ? bg::kNum[z][10] : ch == '.' ? bg::kNum[z][11] : -1;
}
int bgValW(const char *s, int z, int unit, int uz) {
  int w = 0;
  for (const char *q = s; *q; q++) {
    int g = bgGlyph(z, *q);
    if (g >= 0)
      w += bgAdv((u32)g);
  }
  return w + (unit >= 0 && unit < 5 && s[0] ? 2 + bgAdv(bg::kUnit[uz][unit]) : 0);
}
void bgValueAt(int x, int y, const char *s, int z, int unit, int uz, const BgRgb &cv, const BgRgb &cu) {  // left end at x
  for (const char *q = s; *q; q++) {
    int g = bgGlyph(z, *q);
    if (g < 0)
      continue;
    bgPut((u32)g, x, y, cv);
    x += bgAdv((u32)g);
  }
  if (unit >= 0 && unit < 5 && s[0])
    bgPut(bg::kUnit[uz][unit], x + 2, y, cu);
}
void bgValue(int cx, int y, const char *s, int z, int unit, int uz, const BgRgb &cv, const BgRgb &cu) {  // centred on cx
  bgValueAt(cx - (bgValW(s, z, unit, uz) >> 1), y, s, z, unit, uz, cv, cu);
}
// v2.3 (issue #13's layout for large cells): a value with its unit centred on cx, the largest of five sizes that is at most 84 px
void bgFitValue(int cx, int baseline, const char *s, int unit, int pal) {
  if (!s[0])
    return;
  static const int kSz[5][2] = { { 0, 0 }, { 0, 1 }, { 1, 0 }, { 1, 1 }, { 3, 1 } };
  for (int i = 0; i < 5; i++)
    if (bgValW(s, kSz[i][0], unit, kSz[i][1]) <= 84 || i == 4) {
      bgValue(cx, baseline, s, kSz[i][0], unit, kSz[i][1], bgC(pal, cValue), bgC(pal, cUnit));
      return;
    }
}
// v1.9.18: two 28 px lines (a and b, each with its unit or -1), left-aligned, the block centred on cx; baselines 27 and 55: the
// digits on rows 5..54, centred on the divider's rows 6..53 (the owner 22:18)
// v1.9.19: two lines left-aligned at a fixed gap (8 px) after the divider (91..93): the far stage, departure, arrival, no route
// v2.3: large cells: each line centred on cx (bgFitValue)
void bgTwoLines(int cx, const char *a, int ua, const char *b, int ub, int pal) {
  if (g_bgBig) {
    bgFitValue(cx, 27, a, ua, pal);
    bgFitValue(cx, 55, b, ub, pal);
    return;
  }
  bgValueAt(102, 27, a, 0, ua, 0, bgC(pal, cValue), bgC(pal, cUnit));
  bgValueAt(102, 55, b, 0, ub, 0, bgC(pal, cValue), bgC(pal, cUnit));
}
// metres as km: "8.7" below 10 km, "123" from 10 km (v1.9.18: no tenths from 10 km); v3.0: in miles the same way (1 mile = 1609.344 m).
// Returns the unit: 0 km, 1 mi
int bgKm(u32 m, char *o, u32 cap) {
  u32 hm = milesOn() ? (u32)(((unsigned long long)m * 26687689ull) >> 32) : div100(m), km = hm / 10u;
  if (km >= 10)
    snprintf(o, cap, "%u", km);
  else
    snprintf(o, cap, "%u.%u", km, hm - km * 10);
  return milesOn() ? 1 : 0;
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
    if (number && S >= 60 && t >= 28) {  // the exit number in the ring (never mirrored), 11 px (v2.4: 14 px from 72 px)
      char nb[4];
      snprintf(nb, sizeof nb, "%u", t - 27);
      int cx = x + (bg::kRbCentre[best][lht ? 2 : 0] * S + 30) / 60, cy = y + (bg::kRbCentre[best][1] * S + 30) / 60;
      bgValue(cx, cy + (S < 72 ? 4 : 5), nb, S < 72 ? 3 : 15, -1, 0, route, route);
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
  if (g_bgBig) {  // v2.3 (issue #13): few lanes spread wider, eight with room at both ends
    static const int kGap[9] = { 0, 0, 30, 20, 16, 11, 5, 2, 2 };
    gap = kGap[nl];
  }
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
// v2.0 (the owner, 2026-12-15 11:17-11:23): from 10 km no tenths, rounded down (12.8 -> 12), as the drive's distance without a
// route: the distance left and the next turn's
void bgNoTenths(char *o, u32 cap) {
  (void)cap;
  u32 v = 0;
  char *q = o;
  for (; *q >= '0' && *q <= '9'; q++)
    v = v * 10u + (u32)(*q - '0');
  if (*q == '.' && v >= 10)
    *q = 0;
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
  bgNoTenths(num, cap);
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
  // v2.1: over 600 m it is far, whatever the app says (TMAP says "prepare" from a step's start, kilometres out: the exit number
  // and the near screen's redraws came that early)
  if (g.dist > 600)
    return 0;
  if (g_bgMsSeen)
    return g.ms == 4 ? 2 : g.ms == 3 ? 1 : 0;
  return g.dist <= 90 ? 2 : 1;
}
bool bgRbType(u32 t) {
  return t == 6 || t == 7 || t == 19 || (t >= 28 && t <= 46);
}
bool bgPin(u32 t) {  // the start marker and the arrivals: no side screen of a turn after
  return t == 10 || t == 11 || t == 12 || t == 24 || t == 25 || t == 27;
}
// v1.9.18: the trip since the route started (the arrival screen) and the arrival screen's state. The start: the first tick of a
// route (a new route_load_ms, or after a cancel / an arrival); a route seen again with the same route_load_ms after a gap (a CarPlay
// reconnection) goes on with its start.
u32 g_bgTripAt, g_bgTripOdo, g_bgTripLoad;
bool g_bgTripEnded;
volatile u32 g_bgArriveAt;  // the arrival screen's start (0: none)
u32 g_bgArrMin, g_bgArrM;
bool g_bgArrKnown;  // the trip's start was seen
Guide g_bgArrG;  // the route's last guide (the flag's picture)
const u32 kBgArriveMs = 30000;
bool bgArriving() {
  return g_bgArriveAt && nowMs() - g_bgArriveAt < kBgArriveMs;
}
void bgTripEnd() {  // hud.h: the route stopped away from the destination (no arrival screen)
  g_bgTripEnded = true;
}
void bgTripTick(const Guide &g) {
  bool fresh = !g_bgTripAt || (g.loadMs && g.loadMs != g_bgTripLoad) || (g_bgTripEnded && !g.loadMs);
  if (!fresh) {
    g_bgTripEnded = false;
    return;
  }
  u32 t = nowMs();
  g_bgTripAt = t ? t : 1;
  g_bgTripOdo = g_odoCm;
  g_bgTripLoad = g.loadMs;
  g_bgTripEnded = false;
  if (g_log)
    logf1("CarPlayMenu: HUD: v1.9.18 bitmap guidance: a route's trip starts (route_load_ms %u)", g.loadMs);
}
void bgArriveStart(const Guide &g) {  // the destination flag: the trip's time and distance kept for kBgArriveMs
  u32 t = nowMs();
  g_bgArriveAt = t ? t : 1;
  g_bgArrG = g;
  g_bgArrKnown = g_bgTripAt != 0;
  g_bgArrMin = g_bgTripAt ? (t - g_bgTripAt) / 60000u : 0;
  g_bgArrM = g_bgTripAt && g_odoCm > g_bgTripOdo ? div100(g_odoCm - g_bgTripOdo) : 0;
  g_bgTripAt = 0;
  g_bgTripEnded = false;
  if (g_log) {
    char m[160];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.9.18 bitmap guidance: arrived: the trip %u min, %u m on the HUD for %u s", g_bgArrMin,
             g_bgArrM, kBgArriveMs / 1000);
    logT(m);
  }
}
bool bgDeparting(const Guide &g) {  // the departure screen: the start marker before the first turn, or the first kDepartMs
  return g.index == 0xfffdu || (g_departAt && nowMs() - g_departAt < kDepartMs);
}
// the side screen's time: the time left ("1:05", minutes rounded down as Naver), or with hud_eta the arrival time; "" unknown
void bgTimeText(const Guide &g, char *o, u32 cap) {
  o[0] = 0;
  if (g_optEta) {
    bgEta(g.eta, o, cap);
    return;
  }
  u32 m = minutesShown(g);
  if (m != ~0u)
    hmText(m, o, cap);
}
void bgRemText(const Guide &g, char *o, u32 cap) {  // the distance left without its unit: "12.5"
  u32 k = 0;
  for (const char *q = g.remS; *q && k + 1 < cap; q++)
    if ((*q >= '0' && *q <= '9') || *q == '.' || *q == ',')
      o[k++] = *q == ',' ? '.' : *q;
  o[k] = 0;
  bgNoTenths(o, cap);
}
void bgxRouteCv(const Guide &g, u32 stage, bool dep);  // v2.4 (hudbgx.h)
void bgxOffCv(bool trip, bool tape);
void waRouteCv(const Guide &g, u32 stage, bool dep);  // v2.6 (hudwa.h)
void waOffCv(bool trip, bool tape);
bool bgxGreen(const Guide &g, bool dep);
// the route's picture (stage: 0 far, 1 near, 2 now; dep: the departure screen)
void bgRouteCv(const Guide &g, u32 stage, bool dep) {
  if (g_bgWa) {
    waRouteCv(g, stage, dep);
    return;
  }
  if (g_bgExt) {
    bgxRouteCv(g, stage, dep);
    return;
  }
  int pal = bgPalOf();
  cvSize(kCvW, kCvH, 0, 0);
  bool arrive = g.index == 0xfffeu;
  // v2.3 (issue #13's layout for large cells): the turn in the left half's centre (x 45) with its distance under it (the HUD's own is
  // emptied); with lanes the arrow 36 px and the distance's baseline 60, without them 60 px and 86 (the divider down to row 80);
  // the start marker and the arrival as before, centred on x 45
  bool bigTurn = g_bgBig && !arrive && g.type != 11, tall = bigTurn && !g.nl;
  const BgRgb &route = bgC(pal, bgxGreen(g, dep) ? cNow : cArrow);  // v2.4: green from 150 m, whatever stage the app says
  if (bigTurn) {
    int z = tall ? 0 : 1;
    bgTurn(g, g.type, g.angle, g.side, z, 45 - (bg::kArrowPx[z] >> 1), 0, route, bgC(pal, cSide), false);
    char dn[9], du[8], ds[24], v[16];
    splitDist(g, dn, du);
    snprintf(ds, sizeof ds, "%s %s", dn, du);
    int u = bgSplit(ds, v, sizeof v);
    if (u < 0 || !v[0]) {  // no unit or a localised text: from the metres sent
      if (g.dist >= 1000)
        u = bgKm(g.dist, v, sizeof v);
      else
        snprintf(v, sizeof v, "%u", g.dist), u = 2;
    }
    bgFitValue(45, tall ? 86 : 60, v, u, pal);
  } else
    bgTurn(g, g.type, g.angle, g.side, 0, g_bgBig ? 15 : 29, 0, route, bgC(pal, cSide), true);
  bgRect(91, 6, 93, tall ? 80 : 53, bgC(pal, cLine));
  const int cx = 139;
  bool exitNo = !arrive && bgRbType(g.type) && g.type >= 28 && (bigTurn || (!dep && stage >= 1));  // v2.3: large cells at any stage
  if (arrive) {  // the trip: its time over its distance (nothing when its start was not seen)
    if (!g_bgArrKnown)
      return;
    char t[12], d[16];
    hmText(g_bgArrMin, t, sizeof t);
    int un = bgKm(g_bgArrM, d, sizeof d);
    bgTwoLines(cx, t, -1, d, un, pal);
  } else if (exitNo) {  // the exit number, 36 px, centred on the divider
    char nb[4];
    snprintf(nb, sizeof nb, "%u", g.type - 27);
    bgValue(cx, 43, nb, 2, -1, 0, bgC(pal, cExit), bgC(pal, cExit));
  } else if (!dep && stage >= 1 && g.hasNext && !bgPin(g.type) && !bgPin(g.nType)) {  // the turn after: 36 px over its distance
    bgTurn(g, g.nType, g.nAngle, g.nSide, 1, cx - (bg::kArrowPx[1] >> 1), tall ? 12 : 1, bgC(pal, cSmall), bgC(pal, cSide), false);
    char nb[16];
    int u = bgSplit(g.nStr, nb, sizeof nb);
    if (g_bgBig)
      bgFitValue(cx, tall ? 86 : 60, nb, u, pal);
    else
      bgValue(cx, 55, nb, 1, u, 1, bgC(pal, cValue), bgC(pal, cUnit));
  } else if (dep || (g.type != 10 && g.type != 12 && g.type != 24 && g.type != 25 && g.type != 27)) {
    char t[12], rn[16];
    bgTimeText(g, t, sizeof t);
    bgRemText(g, rn, sizeof rn);
    int u = g.remUnits <= 4 ? (int)g.remUnits : -1;
    bgTwoLines(cx, t, -1, rn, u, pal);
  }
  if (!arrive)
    bgLanes(g, pal);
}
// v1.9.18 (the owner 22:07-22:15): the compass tape in the lanes' rows, the pointer (13 x 8) on column 92 above, the ends fading
// over 30 px; grey when the GPS is lost. v2.0 (the owner, 2026-12-15 10:14-10:29): as the cluster's tape: the letters N E S W
// alone (23 px, N vivid red), a long bar (3 x 20 px) at 45 degrees, a short one (3 x 12 px) at 22.5, 1 px a degree (about 180
// degrees seen, two letters always), and the heading in 16 steps (cmpPick, as the cluster: a letter or bar under the pointer)
const int kTapeMid = 77, kTapePtr = 59;
void bgTape(u32 hdg10, bool lost, int pal) {
  const BgRgb &maj = bgC(pal, lost ? cNot : cMaj), &nc = bgC(pal, lost ? cNot : cNorth);
  const BgRgb &lc = bgC(pal, lost ? cNot : cLong), &sc = bgC(pal, lost ? cNot : cShort);
  const int cx = 92;
  int h = (int)hdg10;
  int k0 = (h - 1400 + 7200) / 225 - 32;  // the point at or below the heading - 140 degrees
  for (int k = k0; k <= k0 + 13; k++) {
    int a = k * 225, off = a - h;  // tenths of a degree
    int x = cx + (off >= 0 ? (off + 5) / 10 : -((-off + 5) / 10));
    if (x < 1 || x > 182)
      continue;
    int ed = x < 92 ? x : 183 - x;
    u32 f = ed >= 30 ? 256 : (u32)(ed * 256 / 30);
    int aa = ((a % 3600) + 3600) % 3600;
    if (aa % 900 == 0) {
      u32 di = (u32)(aa / 450) & 7;
      if (ed >= 12)  // a letter cut by the cell's edge is left out (its faded half read as a stray mark)
        bgPut(bg::kDir[di], x, kTapeMid, di == 0 ? nc : maj, false, 0, f);
    } else {
      int hh = aa % 450 == 0 ? 10 : 6;
      for (int y = kTapeMid - hh; y < kTapeMid + hh; y++)
        for (int dx = -1; dx <= 1; dx++)
          bgPix(x + dx, y, aa % 450 == 0 ? lc : sc, (255 * f) >> 8);
    }
  }
  bgPut(bg::kPointer, cx, kTapePtr, bgC(pal, lost ? cNot : cPtr));
}
// v2.0: the heading in 16 steps, chosen as the cluster's compass (cmpPick: past a step's edge by 3 degrees, from 5 km/h), so the
// HUD and the cluster turn at the same moment; in tenths of a degree (a multiple of 225)
u32 bgHdg16(bool &lost) {
  cmpPick(lost);
  return (u32)(g_cmpWant < 0 ? 0 : g_cmpWant) * 225u;
}
u32 bgNeedleOf(u32 hdg10) {  // the north mark's direction: clockwise from up, 0..kNeedleN-1
  u32 h = hdg10 % 3600u, rel = (3600u - h) % 3600u;
  return ((rel * (u32)bg::kNeedleN + 1800u) / 3600u) % (u32)bg::kNeedleN;
}
// v2.9: the arrow without a route: to the north as seen from the car, or (Setup, hud_compass_heading) to where the car goes with north up
u32 bgCmpNeedle(u32 hdg10) {
  return bgNeedleOf(g_optCmpHdg ? (3600u - hdg10 % 3600u) % 3600u : hdg10);
}
// the drive's metres: the GPS speed summed (g_odoCm) from the head unit's start; kept in /dev/shmem over a CarPlay reconnection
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
// v1.9.18: without a route: the arrow (v2.9: to the north, or by Setup to where the car goes: bgCmpNeedle) (left half's centre, 46 / 30), the drive's time over its distance (right half, the block
// centred on 139), the divider on column 92 (the tape's pointer), the tape in the lanes' rows
void bgOffCv(bool trip, bool tape) {
  if (g_bgWa) {
    waOffCv(trip, tape);
    return;
  }
  if (g_bgExt) {
    bgxOffCv(trip, tape);
    return;
  }
  int pal = bgPalOf();
  cvSize(kCvW, kCvH, 0, 0);
  bool lost;
  u32 hdg = bgHdg16(lost);
  if (tape)
    bgPut(bg::kNeedle[bgCmpNeedle(hdg)], 46, 30, bgC(pal, lost ? cNot : cValue));
  if (trip) {
    char t[12], d[16];
    driveText(t, sizeof t);
    int un = bgKm(bgDriveM(), d, sizeof d);
    bgTwoLines(139, t, -1, d, un, pal);
  }
  if (trip && tape)
    bgRect(91, 6, 93, 53, bgC(pal, cLine));
  if (tape)
    bgTape(hdg, lost, pal);
}
// v1.9.18: the arrival screen without a route any more (the cluster's flag over after kArriveFlagMs): the flag | the trip
void bgArriveCv() {
  bgRouteCv(g_bgArrG, 0, false);
}
// v3.0: the gear, or for 5 s after a change the driving mode's word, at the trip digits' size: P R N, D / S / M with the gear;
// white, R orange, S and M red. Its left end at x, or centred on x.
const BgRgb kGearR = { 255, 150, 20 }, kGearSM = { 255, 45, 45 };
const BgRgb kModeC[4] = { { 255, 45, 45 }, { 255, 45, 45 }, { 70, 170, 255 }, { 110, 220, 150 } };  // SPT SPT+ ECO CMF
void bgGear(int x, bool left, int baseline, int pal, bool sm = false) {  // sm: v3.0, a 6WA's smaller one
  int k = modeNow();
  if (k >= 0) {
    u32 p = sm ? bg::kModeSm[k] : bg::kMode[k];
    bgPut(p, left ? x : x - (bgAdv(p) >> 1), baseline, kModeC[k]);
    return;
  }
  int l;
  u32 n;
  if (!gearNow(l, n))
    return;
  const BgRgb &c = l == 1 ? kGearR : l == 4 || l == 5 ? kGearSM : bgC(pal, cValue);
  u32 gl = sm ? bg::kGearSm[l] : bg::kGear[l];
  int w = bgAdv(gl), dg = n ? bgGlyph(sm ? 1 : 10, (char)('0' + n)) : -1;  // digits of 26 px (22)
  if (dg >= 0)
    w += 1 + bgAdv((u32)dg);
  int x0 = left ? x : x - (w >> 1);
  bgPut(gl, x0, baseline, c);
  if (dg >= 0)
    bgPut((u32)dg, x0 + bgAdv(gl) + 1, baseline, c);
}
#include "hudbgx.h"  // v2.4: the extended layouts
int bgCall(u16 fkt, const u8 *d, u32 n, u32 waitMs = 1500);
bool bgBusy();
#include "hudwa.h"  // v2.6: the 6WA's colour bitmap
// ---- sending ----
// to the HUD, waited for: 1 taken, -1 refused, 0 no answer. v1.9.17: C05 goes as type 1 (MOST High), in one call, as the bitmap
// tests that showed (v1.9.13: type 1 at once the fastest; the control channel, type 0, takes about 200 bytes a call). v1.9.16 sent it
// with the drawing's type 0: the HUD refused every picture (0c 02, then 0c 01 for each of its parts) and, sent again each tick, the
// refusals filled the MOST control channel (2026-12-14: CarPlay's sound broke, the head unit's screen went to "no signal"). C05 is
// judged by C05's own answers (g_c05Ack / g_c05Err), the other calls by any answer of the HUD as before.
int bgCall(u16 fkt, const u8 *d, u32 n, u32 waitMs) {
  u16 host = g_bgWa ? g_host : g_hostOf[1];  // v2.6: a 6WA's one terminal
  if (!host)
    return 0;
  bool pic = fkt == 0xC05;
  volatile u32 *ack = pic ? &g_c05Ack : &g_bmAck, *err = pic ? &g_c05Err : &g_bmErr;
  u32 a0 = *ack, e0 = *err, t0 = nowMs();
  noteSent(fkt, d, n);
  if (!send(host, kFBlock, g_bgWa ? g_inst : (u8)2, fkt, kOpStartResultAck, d, n, pic && !(g_bgWa && g_waPicOld) ? 1 : g_tx))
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
// our cell hidden (a warning, the BMW navigation, no route and nothing to show); frame too: when the bitmap is turned off.
// v1.9.18: hidden only, not emptied (RemoveAll): the BMW navigation's own camera picture may use cell 44/45 (a guess, the v1.9.14
// plan); the next picture empties its cell before it goes in anyway (bgSend)
void gearCellHide();  // v3.0, below
void bgHide(bool frame) {
  if (g_bgWa) {
    if (held())  // v3.0
      waHold();
    else
      waHide();
    return;
  }
  if (g_xHalves) {  // v2.4: the extended layout's two parts and its number
    tHB(2, kSetVisibility, kBgA, 0);
    tHB(2, kSetVisibility, kBgB, 0);
    if (g_xNumShown)
      tHB(2, kSetVisibility, kXNum, 0);
    g_xHalves = g_xNumShown = false;
    g_bgShown = 0;
  }
  if (g_bgShown) {
    tHB(2, kSetVisibility, g_bgShown, 0);
    g_bgShown = 0;
  }
  if (frame) {
    gearCellHide();  // v3.0
    tHB(2, kSetVisibility, kBgFrame, 0);
    g_bgFrameOk = false;
  }
  g_bgKey = 0;
}
bool bgBusy() {  // a speed camera warning, or the BMW navigation drawing (navSeen's wait)
  u32 n = g_navMs;
  return held() || (n && nowMs() - n < 5000);
}
// v2.0 (the owner, 2026-12-15 10:32-10:36): the picture made smaller before it is coded, looking the same: in each row a pixel
// within 8 of the one before in each of a, b, g, r becomes that one (one run then), and the soft edges' alpha goes to 8 levels
// (no-route picture 15.7 -> 8.6 KB; about 0.5 s less a picture by the 12-15 drive's times, a guess). The merge first: 8 levels
// alone split near-equal edges (176 / 174 / 173 -> 191 / 159: two notches over the tape's E, seen by the owner)
void cvShrinkOf(u8 *cv, u32 W, u32 H) {
  for (u32 j = 0; j < H; j++) {
    u8 *row = cv + j * W * 4, *prev = 0;
    for (u32 i = 0; i < W; i++) {
      u8 *t = row + i * 4;
      if (!t[0]) {
        prev = 0;
        continue;
      }
      bool near = prev != 0;
      for (int c = 0; near && c < 4; c++) {
        int d = (int)t[c] - (int)prev[c];
        near = d >= -8 && d <= 8;
      }
      if (near)
        t[0] = prev[0], t[1] = prev[1], t[2] = prev[2], t[3] = prev[3];
      else
        prev = t;
    }
    for (u32 i = 0; i < W; i++) {
      u8 *t = row + i * 4;
      if (!t[0] || t[0] == 255)
        continue;
      u32 lv = ((u32)t[0] * 16u + 255u) / 510u;  // round(a / 31.875)
      if (!lv)
        t[0] = t[1] = t[2] = t[3] = 0;
      else
        t[0] = (u8)((lv * 510u + 8u) / 16u);  // round(lv * 31.875)
    }
  }
}
// the coded picture g_bgPic (len) into cell `cell`; first its cell emptied: rm 2 (RemoveAll, its answer waited: the way of every
// picture so far), 1 (RemoveAll sent, not waited), 0 (none) (1 and 0: v2.0 Test: picture swap). 1 taken, else the failing C05's result
// v2.3: at (x, y) of the cell (C05's x and y, signed: v2.4's left part starts left of its cell)
int bgUpload(u16 cell, u32 len, int rm, int x = 0, int y = 0) {
  u32 px = (u32)x & 0xffff, py = (u32)y & 0xffff;
  u8 rmd[2] = { (u8)(cell >> 8), (u8)cell };
  if (rm)
    bgCall(kRemoveAll, rmd, 2, rm == 2 ? 1500 : 0);
  const u32 seg = kBmSegMax;
  u32 segs = 0;
  for (u32 o = 0; o < len; o += seg)
    segs++;
  for (u32 k = 0, o = 0; k < segs; k++, o += seg) {
    u32 part = len - o < seg ? len - o : seg;
    u8 *m = g_bmMsg;
    m[0] = (u8)(cell >> 8), m[1] = (u8)cell, m[2] = (u8)(px >> 8), m[3] = (u8)px, m[4] = (u8)(py >> 8), m[5] = (u8)py;
    m[6] = 0x81, m[7] = (u8)(k + 1), m[8] = (u8)segs, m[9] = 0;
    memcpy(m + 10, g_bgPic + o, part);
    int r = bgCall(0xC05, m, 10 + part, 3000);
    if (r <= 0)
      return r;
  }
  return 1;
}
void cvShrink() {
  cvShrinkOf(g_cv, g_cvW, g_cvH);
}
// v2.3: the 184 x 89 canvas into the large one, bilinear on alpha-weighted colours (fixed point, no division by a variable but
// udiv's); a pixel whose four neighbours are the same is copied
void bgScale() {
  memset(g_cvBig, 0, g_bgSw * g_bgSh * 4);
  int stx = udiv(184 << 16, (int)g_bgSw), sty = udiv(89 << 16, (int)g_bgSh);
  for (u32 oy = 0; oy < g_bgSh; oy++) {
    int fy = (((int)oy * 2 + 1) * sty >> 1) - 32768;
    if (fy < 0)
      fy = 0;
    int y0 = fy >> 16, wy = (fy >> 10) & 63, y1 = y0 + 1 < (int)kCvH ? y0 + 1 : y0;
    u8 *orow = g_cvBig + oy * g_bgSw * 4;
    for (u32 ox = 0; ox < g_bgSw; ox++) {
      int fx = (((int)ox * 2 + 1) * stx >> 1) - 32768;
      if (fx < 0)
        fx = 0;
      int x0 = fx >> 16, wx = (fx >> 10) & 63, x1 = x0 + 1 < (int)kCvW ? x0 + 1 : x0;
      const u8 *p[4] = { g_cv + ((u32)y0 * kCvW + (u32)x0) * 4, g_cv + ((u32)y0 * kCvW + (u32)x1) * 4,
                         g_cv + ((u32)y1 * kCvW + (u32)x0) * 4, g_cv + ((u32)y1 * kCvW + (u32)x1) * 4 };
      u8 *o = orow + ox * 4;
      if (pixEq(p[0], p[1]) && pixEq(p[0], p[2]) && pixEq(p[0], p[3])) {
        o[0] = p[0][0], o[1] = p[0][1], o[2] = p[0][2], o[3] = p[0][3];
        continue;
      }
      int w[4] = { (64 - wx) * (64 - wy), wx * (64 - wy), (64 - wx) * wy, wx * wy };
      int sa = 0, sc[3] = { 0, 0, 0 };
      for (int k = 0; k < 4; k++) {
        int wa = w[k] * p[k][0];  // up to 4096 * 255
        sa += wa;
        for (int c = 0; c < 3; c++)
          sc[c] += (wa >> 8) * p[k][c + 1];
      }
      int a = (sa + 2048) >> 12;
      if (a <= 0)
        continue;
      o[0] = (u8)(a > 255 ? 255 : a);
      int d = sa >> 8;
      for (int c = 0; c < 3; c++) {
        int v = d ? udiv(sc[c] + (d >> 1), d) : 0;
        o[c + 1] = (u8)(v > 255 ? 255 : v);
      }
    }
  }
}
// v2.3: the HUD's sizes of cells 44 / 45 (worker, when the bitmap turns on; up to 1.5 s): g_bgBig and the scaled size and place
void bgAskCells() {
  g_bgBig = false;
  g_bgDistBlank = false;
  u16 host = g_hostOf[1];
  if (!host)
    return;
  g_bgCellW[0] = g_bgCellH[0] = g_bgCellW[1] = g_bgCellH[1] = g_bgCellW[2] = g_bgCellH[2] = 0;
  g_gearCellW = g_gearCellH = 0;  // v3.0: asked again by gearCellStep
  for (u32 tx = 0; tx <= 4; tx += 4)
    for (u32 i = 0; i < 3; i++) {
      u16 c = i == 2 ? kXNum : (u16)(kBgA + i);  // v2.4: and cell 39, for the distance's number
      u8 a[3] = { (u8)(c >> 8), (u8)c, 1 };
      send(host, kFBlock, 2, 0xC04, kOpStartResultAck, a, 3, tx);
    }
  for (int i = 0; i < 30 && !(g_bgCellW[0] && g_bgCellW[1] && g_bgCellW[2]); i++)
    usleep(50000);
  g_xNumOk = g_bgCellW[2] == 250 && g_bgCellH[2] == 31;
  u32 aw = g_bgCellW[0], ah = g_bgCellH[0], bw = g_bgCellW[1], bh = g_bgCellH[1];
  g_bgSmallCell = (aw && (aw < 184 || ah < 89)) || (bw && (bw < 184 || bh < 89));
  u32 w = aw < bw ? aw : bw, h = ah < bh ? ah : bh;  // what both cells take
  bool exact = aw == 286 && ah == 115 && bw == 286 && bh == 115;
  const char *why = !aw || !bw ? "not both answered" : g_bgSmallCell ? "a cell under 184 x 89: no bitmap"
                    : w == 184 && h == 89 ? "as drawn"
                    : !exact && (aw > 256 || bw > 256 || ah > 116 || bh > 116) ? "outside the sizes used" : 0;
  if (!why) {
    int s16 = udiv((int)w << 16, 184), sy16 = udiv((int)h << 16, 89);
    if (sy16 < s16)
      s16 = sy16;
    g_bgSw = (184u * (u32)s16 + 32768u) >> 16;
    g_bgSh = (89u * (u32)s16 + 32768u) >> 16;
    if (g_bgSw > w)
      g_bgSw = w;
    if (g_bgSh > h)
      g_bgSh = h;
    g_bgX0 = (w - g_bgSw) >> 1, g_bgY0 = h - g_bgSh;
    g_bgBig = true;
  }
  char m[200];
  if (g_bgBig)
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.3 bitmap guidance: cells 44/45 are %u x %u / %u x %u: the picture %u x %u at "
             "(%u,%u), the distance in it, the HUD's own distance and unit empty", aw, ah, bw, bh, g_bgSw, g_bgSh, g_bgX0, g_bgY0);
  else
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.3 bitmap guidance: cells 44/45 %u x %u / %u x %u (%s): the picture 184 x 89",
             aw, ah, bw, bh, why);
  logT(m);
}
// v2.4: the extended layout for these cells, 0 none (another size, no answer, not chosen, or refused on this connection)
int bgxFits() {
  if (!g_optExt || g_bgExtBad)
    return 0;
  u32 aw = g_bgCellW[0], ah = g_bgCellH[0], bw = g_bgCellW[1], bh = g_bgCellH[1];
  return aw == 184 && ah == 89 && bw == 184 && bh == 89 ? 1 : aw == 286 && ah == 115 && bw == 286 && bh == 115 ? 2 : 0;
}
bool g_xBarOff;  // the HUD's own distance bar still to be hidden (not during a camera warning, which uses it)
void bgxOn() {
  int e = bgxFits();
  if (!e || g_bgExt)
    return;
  bgHide(false);
  g_bgExt = e;
  g_xBarOff = true;
  g_xFails = 0;
  g_bgDistBlank = false;
  g_bgDirty = true;
  if (g_log)
    logT(e == 2 ? "CarPlayMenu: HUD: v2.4 extended bitmap: 286 x 115, one picture"
         : g_xNumOk ? "CarPlayMenu: HUD: v2.4 extended bitmap: 250 x 89 in cells 45 and 44, the distance's number in cell 39"
                    : "CarPlayMenu: HUD: v2.4 extended bitmap: 250 x 89 in cells 45 and 44, the distance's number in the picture");
}
// back to the standard picture; the HUD's own distance, unit and bar again (with large cells its picture has the distance)
void bgxOff(const char *why) {
  if (!g_bgExt)
    return;
  bgHide(false);
  g_bgExt = 0;
  g_xBarOff = false;
  g_bgDistBlank = false;
  g_bgDirty = true;
  cvSize(kCvW, kCvH, 0, 0);
  if (!g_bgBig) {
    memset(g_lastNum, 0xff, sizeof g_lastNum);
    memset(g_lastUnit, 0xff, sizeof g_lastUnit);
  }
  g_rbShown = false;  // set again on both at the next distance (routeBar)
  if (g_log) {
    char m[160];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.4 extended bitmap off: %s", why);
    logT(m);
  }
}
// an extended picture not taken: refused, or twice in a row without an answer: the standard one for this connection, at once
void bgxFail(int r) {
  g_bgDirty = true;
  if (r < 0 || ++g_xFails >= 2) {
    g_bgExtBad = true;
    bgxOff(r < 0 ? "a picture was refused: the standard bitmap for this connection"
                 : "two pictures without an answer: the standard bitmap for this connection");
  }
}
// back to 184 x 89 for this connection; the HUD's distance and unit written again
void bgBigOff(const char *why) {
  if (!g_bgBig)
    return;
  g_bgBig = false;
  memset(g_lastNum, 0xff, sizeof g_lastNum);
  memset(g_lastUnit, 0xff, sizeof g_lastUnit);
  if (g_log) {
    char m[160];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.3 bitmap guidance: %s: the picture 184 x 89 from now on", why);
    logT(m);
  }
}
void bgDistOff() {  // v2.3: the HUD's own distance and unit away under the large picture
  if ((g_bgBig || g_bgExt) && !g_bgDistBlank && g_onScreen) {
    bgText(mirrorHandle(hDist), "");
    bgText(mirrorHandle(hUnit), "");
    g_bgDistBlank = true;
  }
}
u32 bgSumOf(const u8 *d, u32 n) {
  u32 h = 2166136261u ^ n;
  for (u32 i = 0; i < n; i++)
    h = (h ^ d[i]) * 16777619u;
  return h ? h : 1;
}
// v2.4: columns x .. x + w - 1 of the canvas coded into g_bgPic
u32 cvCodeCols(int x, u32 w) {
  BmEnc e;
  encBegin(e, g_bgPic, sizeof g_bgPic, w, g_cvH);
  for (u32 j = 0; j < g_cvH; j++)
    encRow(e, g_cv + (j * g_cvW + (u32)(x - g_cvOx)) * 4, w);
  return encEnd(e);
}
// v2.4: the distance's number (bgxRouteCv kept it) into cell 39, if it changed; drawn in the canvas's first bytes, put back after.
// false: not taken (the numbers go into the picture from now on)
bool bgxNum() {
  if (!g_xNum.s[0]) {
    if (g_xNumShown)
      tHB(2, kSetVisibility, kXNum, 0);
    g_xNumShown = false;
    return true;
  }
  static u8 keep[kXNumW * kXNumH * 4];
  u32 w = g_cvW, h = g_cvH;
  int ox = g_cvOx, oy = g_cvOy, bot = bgxNumBot(), y0 = bot - kXNumH;
  memcpy(keep, g_cv, sizeof keep);
  cvSize(kXNumW, kXNumH, kXNumX, y0);
  bgxDist(kXNumX, true, g_xNum.y, g_xNum.s, g_xNum.unit, g_xNum.unit == 3 ? 36 : 42, 104, g_xNum.pal);
  cvShrink();
  u32 len = cvCode(g_bgPic, sizeof g_bgPic), sum = bgSumOf(g_bgPic, len);
  g_cvW = w, g_cvH = h, g_cvOx = ox, g_cvOy = oy;
  memcpy(g_cv, keep, sizeof keep);
  if (g_xNumShown && !g_bgDirty && sum == g_xNumSum && g_xNumY == bot)
    return true;
  bool moved = !g_xNumShown || g_xNumY != bot;  // another row: the old number's place emptied first
  if (moved && g_xNumShown) {
    tHB(2, kSetVisibility, kXNum, 0);
    g_xNumShown = false;
  }
  int r = len ? bgUpload(kXNum, len, moved ? 2 : 0, kXNumX + kXNumDx, y0 + kXNumDy) : -1;
  if (r <= 0) {
    tHB(2, kSetVisibility, kXNum, 0);
    g_xNumShown = false;
    g_xNumOk = false;
    g_bgDirty = true;
    if (g_log)
      logT("CarPlayMenu: HUD: v2.4 extended bitmap: cell 39 did not take the number: it goes into the picture");
    return false;
  }
  g_xNumSum = sum;
  g_xNumY = bot;
  g_xNumBase = g_xNum.y;
  if (!bgBusy() && !g_xNumShown && g_xHalves) {
    tHB(2, kSetVisibility, kXNum, 1);
    g_xNumShown = true;
  }
  return true;
}
// v2.4: the 250 x 89 picture: only the parts that changed, over the old ones; the first time (or after another picture) both, hidden,
// then all shown together
bool bgxSendHalves(const char *what) {
  u32 t0 = nowMs(), lens[2] = { 0, 0 };
  bool sent[2] = { false, false };
  if (!g_xHalves && g_bgShown)  // a picture of the day in a cell
    bgHide(false);
  bool first = !g_xHalves;
  cvShrink();
  if (!first && !bgxNum())
    return false;
  int r = 1;
  for (int k = 0; k < 2 && r > 0; k++) {
    int x = k ? kXSplit : kXL;
    u32 len = cvCodeCols(x, k ? (u32)(kXR + 1 - kXSplit) : (u32)(kXSplit - kXL));
    lens[k] = len;
    u32 sum = bgSumOf(g_bgPic, len);
    if (!first && !g_bgDirty && sum == g_xSum[k])
      continue;
    r = len ? bgUpload(k ? kBgA : kBgB, len, first ? 2 : 0, x, 0) : -1;
    g_xSum[k] = r > 0 ? sum : 0;
    sent[k] = r > 0;
  }
  g_bgLen = lens[0] + lens[1];
  if (r <= 0) {
    g_bgFails++;
    bgxFail(r);
    return false;
  }
  g_xFails = 0;
  if (first && !bgxNum())
    return false;
  if (bgBusy()) {  // as in bgSendCoded: not shown over a warning that began meanwhile
    bgHide(false);
    g_bgDirty = true;
    if (g_log)
      logT("CarPlayMenu: HUD: v2.4 extended bitmap: a camera warning or the BMW navigation came while the picture went in: not shown, "
           "drawn again after it");
    return false;
  }
  if (!g_bgFrameOk) {
    bgText(0x29, "");
    bgText(0x2a, "");
    bgText(0x2b, "");
    g_bgFrameOk = true;
  }
  tHB(2, kSetVisibility, kBgFrame, 1);
  if (first || g_bgDirty) {  // g_bgDirty: something may have hidden them (the HUD off and on)
    tHB(2, kSetVisibility, kBgB, 1);
    tHB(2, kSetVisibility, kBgA, 1);
    if (g_xNum.s[0]) {
      tHB(2, kSetVisibility, kXNum, 1);
      g_xNumShown = true;
    }
    g_xHalves = true;
    g_bgShown = kBgA;
  }
  bgDistOff();
  g_bgFailRow = 0;
  g_bgRetryAt = 0;
  g_bgSentMs = nowMs() ? nowMs() : 1;
  g_bgPics++;
  if ((g_bgPics <= 40 || verbose()) && g_log) {
    char m[240];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.4 extended bitmap: %s: left %u bytes %s, right %u bytes %s, in %u ms", what, lens[0],
             sent[0] ? "sent" : "the same", lens[1], sent[1] ? "sent" : "the same", nowMs() - t0);
    logT(m);
  }
  return true;
}
bool bgSendCoded(const char *what, u32 len);
bool bgSend(const char *what) {
  if (g_bgWa)
    return waSend(what);
  if (g_bgExt == 1)
    return bgxSendHalves(what);
  if (g_bgBig && !g_bgExt) {
    bgScale();
    cvShrinkOf(g_cvBig, g_bgSw, g_bgSh);
    BmEnc e;
    encBegin(e, g_bgPic, sizeof g_bgPic, g_bgSw, g_bgSh);
    for (u32 j = 0; j < g_bgSh; j++)
      encRow(e, g_cvBig + j * g_bgSw * 4, g_bgSw);
    u32 len = encEnd(e);
    if (len)
      return bgSendCoded(what, len);
    bgBigOff("the large picture too big to code");
  }
  cvShrink();
  u32 len = cvCode(g_bgPic, sizeof g_bgPic);
  return bgSendCoded(what, len);
}
// g_bgPic (len bytes, coded) into the hidden cell, then shown in place of the one on show
bool bgSendCoded(const char *what, u32 len) {
  g_bgLen = len;
  if (!len) {
    g_bgFails++;
    return false;
  }
  u32 t0 = nowMs();
  if (g_xHalves)  // v2.4: a picture of the day after the extended one's two parts
    bgHide(false);
  u16 next = g_bgShown == kBgA ? kBgB : kBgA, old = g_bgShown;
  // the large picture at its place in the cell; v2.4: a picture of 184 x 89 in the middle of a 286 x 115 cell
  u32 pw = (u32)g_bgPic[0] << 8 | g_bgPic[1], ph = (u32)g_bgPic[2] << 8 | g_bgPic[3];
  bool ext = g_bgExt == 2 && pw == 286, scaled = !g_bgExt && g_bgBig && pw == g_bgSw && ph == g_bgSh;
  int r = bgUpload(next, len, 2, scaled ? (int)g_bgX0 : g_bgExt == 2 && !ext ? 51 : 0, scaled ? (int)g_bgY0 : g_bgExt == 2 && !ext ? 13 : 0);
  if (r <= 0) {
    if (ext) {  // v2.4: the standard picture at once (not counted)
      bgxFail(r);
      return false;
    }
    if (scaled) {  // v2.3: the large picture not taken: 184 x 89 again, at once (not counted)
      bgBigOff(r < 0 ? "the large picture was refused" : "the large picture had no answer");
      g_bgDirty = true;
      return false;
    }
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
  g_bgFailRow = 0;
  g_bgRetryAt = 0;
  if (ext)
    g_xFails = 0;
  // v1.9.18 (the 2026-12-14 20:57 drive, 235 s: a camera warning began 0.1 s after a 14 KB picture started; its 1.5 s upload ended
  // in the warning and frame 38 and the picture were shown over it for about 1 s): a warning or the BMW navigation's guidance that
  // began while the picture went in: not shown, drawn again after (the worker hides ours then and draws it when it is over)
  if (bgBusy()) {
    if (g_bgShown)
      bgHide(false);
    g_bgDirty = true;
    if (g_log)
      logT("CarPlayMenu: HUD: v1.9.18 bitmap guidance: a camera warning or the BMW navigation came while the picture went in: not "
           "shown, drawn again after it");
    return false;
  }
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
  bgDistOff();
  g_bgSentMs = nowMs() ? nowMs() : 1;
  g_bgPics++;
  if ((g_bgPics <= 40 || verbose()) && g_log) {
    char m[200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.0 bitmap guidance: %s: %u bytes in %u ms", what, len, nowMs() - t0);
    logT(m);
  }
  return true;
}
u32 bgMix(u32 h, u32 v) {
  return (h ^ v) * 16777619u;
}
// v2.0: the arrival screen's key, the same in bgRoute and bgOffRoute (v1.9.18's differed: the 2026-12-15 08:05 drive sent the same
// arrival picture again 7 s later, 1.4 s for nothing)
u32 bgArrKey() {
  u32 h = bgMix(2166136261u, 3);
  h = bgMix(h, g_bgArrG.type), h = bgMix(h, (u32)g_bgArrG.angle), h = bgMix(h, g_bgArrG.side), h = bgMix(h, (u32)bgPalOf());
  h = bgMix(h, g_bgArrKnown), h = bgMix(h, g_bgArrMin), h = bgMix(h, g_bgArrM);
  return h ? h : 1;
}
// ---- v2.0: a picture of the day (hudcal.h) ----
#include "hudcal.h"
// the day by the head unit's clock in the car's time (Korean time until the cluster's clock is seen, as bgEta): 0..6, -1 none
int calDayOf(u32 utc, u32 &year) {
  int tz = g_carTzMin == 0x7fffffff ? 540 : g_carTzMin;
  u32 z = (u32)(((int)utc + tz * 60) / 86400) + 719468u;  // days, then the civil date (H. Hinnant's days_from_civil, inverted)
  u32 era = z / 146097u, doe = z - era * 146097u;
  u32 yoe = (doe - doe / 1460u + doe / 36524u - doe / 146096u) / 365u;
  u32 doy = doe - (365u * yoe + yoe / 4u - yoe / 100u), mp = (5u * doy + 2u) / 153u;
  u32 d = doy - (153u * mp + 2u) / 5u + 1u, m = mp < 10u ? mp + 3u : mp - 9u;
  year = yoe + era * 400u + (m <= 2u ? 1u : 0u);
  u32 md = m * 100u + d;
  for (int i = 0; i < 7; i++) {
    u32 want = cal::kMd[i];
    if (!want)
      for (u32 k = 0; k < sizeof cal::kLunar / sizeof cal::kLunar[0]; k++)
        if (cal::kLunar[k][0] == year)
          want = cal::kLunar[k][i == 1 ? 1 : 2];
    if (want && want == md)
      return i;
  }
  return -1;
}
volatile int g_calDay = -1;  // -1 not yet looked at, -2 nothing (or over), else the day
u32 g_calYear, g_calAt, g_calLen, g_calNext, g_calFrame, g_calFirstLook;
bool g_calFirst;
bool calKoDay(int d) {  // the days for Korean alone
  return d == 1 || d == 3 || d == 4 || d == 5;
}
// once a connection (v2.1: with the bitmap or without it, hud.h dayStep): today's day? Shown 20 s until it was once shown to its end that
// day, then 10 s a connection, whatever the speed (v2.7); hud_day keeps the day it was shown to its end
char g_calToday[16];
void calKeep() {
  int fd = open(HUD_SWITCHES "hud_day", 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
  if (fd < 0)
    return;
  u32 n = 0;
  while (g_calToday[n])
    n++;
  long w = write(fd, g_calToday, n);
  (void)w;
  close(fd);
}
void calLook() {
  u32 now = nowMs();
  if (!g_calFirstLook)
    g_calFirstLook = now ? now : 1;
  u32 utc = utcSec();
  if (!utc || (g_carTzMin == 0x7fffffff && now - g_calFirstLook < 5000)) {
    if (now - g_calFirstLook > 20000)
      g_calDay = -2;
    return;
  }
  u32 y;
  int d = calDayOf(utc, y);
  langRead();
  if (d < 0 || (calKoDay(d) && g_lang != -1 && g_lang != 1)) {
    g_calDay = -2;
    return;
  }
  char was[16] = { 0 }, *today = g_calToday;
  snprintf(today, sizeof g_calToday, "%u%u", y, (u32)d);
  int fd = open(HUD_SWITCHES "hud_day", 0);
  if (fd >= 0) {
    long n = read(fd, was, sizeof was - 1);
    close(fd);
    if (n < 0)
      n = 0;
    was[n] = 0;
  }
  u32 tl = 0;
  while (today[tl])
    tl++;
  g_calFirst = false;
  for (u32 i = 0; i <= tl; i++)
    if (was[i] != today[i])
      g_calFirst = true;
  g_calYear = y;
  g_calDay = d;
  g_calAt = now ? now : 1;
  g_calLen = g_calFirst ? 20000 : 10000;
  g_calNext = 0;
  g_calFrame = 0;
  logf1("CarPlayMenu: HUD: v2.0 day screen %u s", g_calLen / 1000);
}
bool calOn() {
  int d = g_calDay;
  if (d < 0)
    return false;
  u32 now = nowMs();
  if (now - g_calAt >= g_calLen) {
    if (g_calFirst)
      calKeep();
    g_calDay = -2;
    g_bgKey = 0;
    g_bgDirty = true;
    return false;
  }
  return true;
}
// bgRoute / bgOffRoute: the day's picture while on (true: the step is done)
bool calStep() {
  if (g_bgWa)  // v2.6: the day's pictures are the 6WB's
    return false;
  if (g_calDay == -1)
    calLook();
  if (!calOn())
    return false;
  u32 now = nowMs(), n = cal::kN[g_calDay];
  if (g_calNext && (int)(now - g_calNext) < 0)
    return true;
  if (g_calNext && n == 1)
    return true;  // one picture: sent once
  if (g_calFrame >= n)
    g_calFrame = 0;
  const unsigned *a = cal::kAt[g_calDay][g_calFrame];
  memcpy(g_bgPic, cal::kPic + a[0], a[1]);
  if (bgSendCoded("day screen", a[1]))
    g_calFrame++;
  g_calNext = (nowMs() + 1000) | 1;
  g_bgKey = 0;
  return true;
}
u32 calPut(char *o, u32 k, u32 cap, u32 c) {  // a code point as UTF-8
  if (c < 0x80) {
    if (k + 1 < cap)
      o[k++] = (char)c;
  } else if (c < 0x800) {
    if (k + 2 < cap)
      o[k++] = (char)(0xc0 | c >> 6), o[k++] = (char)(0x80 | (c & 63));
  } else if (k + 3 < cap)
    o[k++] = (char)(0xe0 | c >> 12), o[k++] = (char)(0x80 | (c >> 6 & 63)), o[k++] = (char)(0x80 | (c & 63));
  return k;
}
// the street line while the day's picture shows: its two lines in turn every 2.5 s (worker, as a song's title)
const char *calText() {
  static char line[96];
  int d = g_calDay;
  if (d < 0)  // v2.1: without the bitmap too (hud.h dayStep)
    return 0;
  u32 now = nowMs(), which = ((now - g_calAt) / 2500u) & 1u;
  if (now - g_calAt >= g_calLen)  // v2.9: over, also with a route on the terminals, where nothing asks calOn()
    return 0;
  const unsigned short *t = (g_lang == -1 || g_lang == 1 ? cal::kKo : cal::kEn)[d][which];
  if (!t[0])
    t = cal::kKo[d][which];
  u32 k = 0, y = g_calYear;
  for (; *t; t++) {
    u32 c = *t;
    if (c >= 1 && c <= 4) {
      char nb[8];
      snprintf(nb, sizeof nb, "%u", c == 1 ? y : c == 2 ? y - 1916 : c == 3 ? y - 1945 : y - 1446);
      for (const char *q = nb; *q; q++)
        k = calPut(line, k, sizeof line, (u8)*q);
    } else if (c == 5) {
      k = calPut(line, k, sizeof line, cal::kStem[(y + 6) % 10]);
      k = calPut(line, k, sizeof line, cal::kBranch[(y + 8) % 12]);
    } else
      k = calPut(line, k, sizeof line, c);
  }
  line[k] = 0;
  return line;
}
// the route's step (worker, every tick with a route; also the destination flag, index 0xfffe, for its kArriveFlagMs)
void bgRoute(const Guide &g) {
  if (!g_bgOn)
    return;
  bgOdoSave();
  bool arrive = g.index == 0xfffeu;
  if (arrive) {
    if (!g_bgArriveAt)
      bgArriveStart(g);
  } else {
    if (g_bgArriveAt) {  // a new route during the arrival screen: at once
      g_bgArriveAt = 0;
      g_bgDirty = true;
    }
    bgTripTick(g);
  }
  if (held()) {
    if (g_bgShown)
      bgHide(false);
    g_bgDirty = true;
    return;
  }
  if (bgWaiting() || g_bmOn)  // v1.9.17: also while a bitmap test runs (it uses the same message buffer)
    return;
  if (calStep())
    return;
  bool dep = !arrive && bgDeparting(g);
  u32 st = dep || arrive ? 0 : bgStage(g);
  u32 h = 2166136261u;
  h = bgMix(h, arrive ? 3 : 1);
  h = bgMix(h, g.type), h = bgMix(h, (u32)g.angle), h = bgMix(h, g.side), h = bgMix(h, st), h = bgMix(h, (u32)bgPalOf());
  h = bgMix(h, dep), h = bgMix(h, g_optEta);
  h = bgMix(h, g.hasNext ? g.nType * 1000u + (u32)(g.nAngle + 500) : 0), h = bgMix(h, g.nSide);
  for (const char *q = g.nStr; *q; q++)
    h = bgMix(h, (u8)*q);
  char t[12];
  bgTimeText(g, t, sizeof t);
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
  h = bgMix(h, bgxGreen(g, dep));  // v2.4: green from 150 m
  u32 gk = g_bgExt || g_bgWa ? gearKey() : 0;  // v3.0 (the big cells)
  h = bgMix(h, gk);
  u32 nk = 1, h0 = h;
  if (g_bgBig || g_bgExt || g_bgWa) {  // v2.3: the distance under the arrow (v2.4: beside it); its own key while its number goes apart
    char dn[9], du[8];
    splitDist(g, dn, du);
    u32 k = bgMix(bgMix(2166136261u, 77), dn[0] ? 0 : g.dist);  // the metres only when there is no text (a picture a text change)
    for (const char *q = dn; *q; q++)
      k = bgMix(k, (u8)*q);
    for (const char *q = du; *q; q++)
      k = bgMix(k, (u8)*q);
    if (bgxNumApart())
      nk = k;
    else
      h = bgMix(h, k);
  }
  if (g_bgExt || g_bgWa)
    h = bgMix(h, !bgxHasBar(g, dep) ? 0u : bgxNumApart() ? bgxBarM(g.dist) : 1u);
  if (arrive)
    h = bgArrKey();  // v2.0: as bgOffRoute's
  if (!h)
    h = 1;
  bool big = h != g_bgKey || g_bgDirty;
  if (!big && nk == g_xNumKey)
    return;
  if (g_bgWa && !g_bgDirty && !arrive && h0 == g_waKey0 && g_bgSentMs && nowMs() - g_bgSentMs < 900)
    return;  // v2.6: a 6WA: only the distance changed: at most a picture a second
  // a change of the far screen's numbers alone (time, remaining distance) waits 0.5 s after the last picture (v2.2; was 5 s)
  static u32 farKey;
  u32 fk = bgMix(bgMix(bgMix(bgMix(bgMix(g.type, (u32)g.angle), st), g.nl), dep), gk);  // v3.0: a new gear at once
  bool early = !g_bgDirty && st == 0 && !arrive && fk == farKey && g_bgSentMs && nowMs() - g_bgSentMs < 500;
  if (!big || early) {  // v2.4: only the distance's number changed (or the picture has to wait): the number alone
    if (nk != g_xNumKey && !arrive && g_xHalves && bgxNumApart() && !bgBusy()) {
      bgRouteCv(g, st, dep);
      if (g_xNum.y == g_xNumBase && bgxNum())
        g_xNumKey = nk;
    }
    return;
  }
  bgRouteCv(g, st, dep);
  char m[120];
  snprintf(m, sizeof m, "route, maneuver %u type %u, %s, %u lanes, %s", g.index, g.type,
           arrive  ? "arrival"
           : dep   ? "departure"
           : st == 2 ? "now"
           : st == 1 ? "near"
                     : "far",
           g.nl, bgPalOf() ? "night" : "day");
  if (bgSend(m)) {
    g_bgKey = h;
    g_xNumKey = nk;
    g_waKey0 = h0;
    farKey = fk;
    g_bgDirty = false;
  }
}
// without a route (worker, with the position or compass options or neither); v1.9.18: the arrival screen first, for kBgArriveMs;
// nothing to show: hidden
void bgOffRoute(bool trip, bool tape) {
  if (!g_bgOn)
    return;
  bgOdoSave();
  bool arr = bgArriving();
  if (!arr && g_bgArriveAt) {  // the arrival screen is over
    g_bgArriveAt = 0;
    g_bgDirty = true;
    if (g_log)
      logT("CarPlayMenu: HUD: v1.9.18 bitmap guidance: the arrival screen is over");
  }
  if (held()) {
    if (g_bgShown)
      bgHide(false);
    g_bgDirty = true;
    return;
  }
  if (!bgWaiting() && !g_bmOn && calStep())  // v2.0: the day's picture, also without the position or compass options
    return;
  u32 gk = g_bgExt || g_bgWa ? gearKey() : 0;  // v3.0 (the big cells)
  static u32 sentGear;
  if (!arr && !trip && !tape && !gk) {
    if (g_bgShown)
      bgHide(false);
    return;
  }
  if (bgWaiting() || g_bmOn)  // v1.9.17: also while a bitmap test runs (it uses the same message buffer)
    return;
  bool lost;
  u32 hdg = bgHdg16(lost);
  u32 h = 2166136261u;
  if (arr) {
    h = bgArrKey();
  } else {
    h = bgMix(h, 2);
    h = bgMix(h, trip), h = bgMix(h, tape), h = bgMix(h, lost), h = bgMix(h, (u32)bgPalOf());
    h = bgMix(h, gk);
    if (tape && !lost)
      h = bgMix(h, hdg | (u32)g_optCmpHdg << 16);  // v2.0: the 16 steps (a degree before: nearly every second a new picture while driving)
    if (trip) {
      char t[12];
      driveText(t, sizeof t);
      for (const char *q = t; *q; q++)
        h = bgMix(h, (u8)*q);
      h = bgMix(h, div100(bgDriveM()));
    }
  }
  if (!h)
    h = 1;
  if (h == g_bgKey && !g_bgDirty)
    return;
  if (!g_bgDirty && g_bgSentMs && nowMs() - g_bgSentMs < 900 && gk == sentGear)  // at most a picture a second (the heading comes once a second)
    return;
  if (arr)
    bgArriveCv();
  else
    bgOffCv(trip, tape);
  if (bgSend(arr ? "arrival: the trip's time and distance" : "no route: north, drive time, distance, compass")) {
    sentGear = gk;
    g_bgKey = h;
    g_bgDirty = false;
  }
}
// worker, every tick: the switch (optRead), the HUD there; on <-> off
bool bgWanted() {
  return g_optBitmap && !g_bgGaveUp && !g_bgSmallCell && g_6wb && g_mirror && g_hostOf[1] && !miniHud() && fixedHandles();
}
void bgCheck() {
  if (waCheck())  // v2.6
    return;
  bool want = bgWanted();
  if (want == g_bgOn) {
    if (want && !g_optExt && g_bgExt)  // v2.4: the menu's choice changed
      bgxOff("the standard bitmap chosen");
    else if (want && !g_bgExt && bgxFits())
      bgxOn();
    if (g_xBarOff && g_bgExt && !bgBusy()) {
      tHB(2, kSetVisibility, 0x35, 0);
      g_hudBarOff = true;  // v2.5
      g_xBarOff = false;
    }
    return;
  }
  g_bgOn = want;
  if (want) {
    logT("CarPlayMenu: HUD: v1.9.16 bitmap guidance on: the HUD shows cell 44/45 (frame 38), our polygons only on the cluster");
    bgAskCells();  // v2.3
    if (g_bgSmallCell) {  // the polygons stay
      g_bgOn = false;
      return;
    }
    bgPolyOff();
    g_bgFrameOk = false;
    g_bgDirty = true;
    bgxOn();  // v2.4
  } else {
    bgxOff("the bitmap is off");    // v2.4
    bgBigOff("the bitmap is off");  // v2.3
    bgHide(true);
    tHB(2, kRemoveAll, kBgA, 0);
    tHB(2, kRemoveAll, kBgB, 0);
    if (g_xNumY)
      tHB(2, kRemoveAll, kXNum, 0);
    g_xNumY = 0;
    logT(g_bgGaveUp ? "CarPlayMenu: HUD: v1.9.17 bitmap guidance off for this connection: 3 pictures in a row not taken; the HUD gets "
                      "our polygons again"
                    : "CarPlayMenu: HUD: v1.9.16 bitmap guidance off: the HUD gets our polygons again");
  }
  redrawSoon();
}
// ---- v3.0: the gear on 184 x 89 cells: cell 40 (250 x 31, in frame 38 like cell 39), upper left, clear of the BMW's speed
// limit, cruise and ACC signs. Its x, y count from (-66, -27) of cell 44's. It stays during a camera warning, and goes while the
// BMW navigation draws. (286 x 115 cells: the gear is in the extended picture, hudbgx.h.)
const u16 kGearCell = 0x28;
const int kGearX = -224, kGearY = -27, kGearW = 96, kGearH = 31, kGearB = -5;
const u32 kGearFails = 3;
bool g_gearShown;
u32 g_gearSentKey, g_gearFails;
void gearCellHide() {
  if (g_gearShown)
    tHB(2, kSetVisibility, kGearCell, 0);
  g_gearShown = false;
}
void gearCellStep() {
  static u32 askAt;
  u32 key = g_optGear && g_bgOn && !g_bgWa && !g_bgBig && !g_bgExt ? gearKey() : 0;  // v3.0: the standard bitmap alone
  u32 nav = g_navMs;
  if (!key || (nav && nowMs() - nav < 5000 && !held())) {
    gearCellHide();
    return;
  }
  if (g_gearRedo) {
    g_gearRedo = false;
    g_gearFails = 0;
    gearCellHide();
  }
  if (g_gearFails >= kGearFails || bgWaiting() || g_bmOn)
    return;
  if (g_gearCellW != 250 || g_gearCellH != 31) {  // its size, asked like the other cells'
    u16 host = g_hostOf[1];
    if (host && (!askAt || nowMs() - askAt >= 10000)) {
      askAt = nowMs() | 1u;
      u8 a[3] = { (u8)(kGearCell >> 8), (u8)kGearCell, 1 };
      for (u32 tx = 0; tx <= 4; tx += 4)
        send(host, kFBlock, 2, 0xC04, kOpStartResultAck, a, 3, tx);
    }
    return;
  }
  int pal = bgPalOf();
  u32 want = bgMix(bgMix(2166136261u, key), (u32)pal);
  if (g_gearShown && want == g_gearSentKey)
    return;
  static u8 keep[kGearW * kGearH * 4];
  u32 w = g_cvW, h = g_cvH;
  int ox = g_cvOx, oy = g_cvOy;
  memcpy(keep, g_cv, sizeof keep);
  cvSize(kGearW, kGearH, kGearX, kGearY);
  bgGear(kGearX, true, kGearB, pal);
  cvShrink();
  u32 len = cvCode(g_bgPic, sizeof g_bgPic);
  g_cvW = w, g_cvH = h, g_cvOx = ox, g_cvOy = oy;
  memcpy(g_cv, keep, sizeof keep);
  int r = len ? bgUpload(kGearCell, len, g_gearShown ? 0 : 2, kGearX + kXNumDx, kGearY + kXNumDy) : -1;
  if (r <= 0) {
    gearCellHide();
    if (++g_gearFails >= kGearFails && g_log)
      logT("CarPlayMenu: HUD: v3.0: cell 40 did not take the gear: no gear on the HUD");
    return;
  }
  g_gearFails = 0;
  g_gearSentKey = want;
  if (!g_bgFrameOk) {
    bgText(0x29, "");
    bgText(0x2a, "");
    bgText(0x2b, "");
    g_bgFrameOk = true;
  }
  if (!g_gearShown) {
    tHB(2, kSetVisibility, kBgFrame, 1);
    tHB(2, kSetVisibility, kGearCell, 1);
    g_gearShown = true;
  }
}
// the HUD's distance text without a route: empty while the bitmap shows the drive's time and distance (call()'s copies)
bool bgNoDistText() {
  return g_bgOn && !g_onScreen && g_optAddr;
}
