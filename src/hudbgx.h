// ---- CPA_own v2.4: the HUD bitmap guidance's extended layouts ("(beta) Extended bitmap", the default) ----
// Included by hudbg.h inside namespace hud. The same guidance as hudbg.h's picture, drawn larger over all the room the HUD has there,
// with the distance to the turn beside (or under) the arrow and a distance bar for the last 500 m; the arrow and the bar turn green
// from 150 m. Two sizes of the HUD's cells 44 / 45 are known (bgAskCells asks them):
//   1: 184 x 89 (an F33's). The HUD draws a cell's picture where its C05 position says, also left of the cell, but refreshes 184 x 89
//      from there; so the picture of 250 x 89 (x -66..183 of cell 44) goes in two parts, x -66..117 into cell 45 and x 118..183 into
//      cell 44, both shown, and only a part that changed is sent, over the old one. The distance alone goes into cell 39 (250 x 31, its
//      corner at (-66, -27) of cell 44's), so a new number is a small picture; if that cell has another size or refuses, the number is
//      drawn in the left part.
//   2: 286 x 115 (an F10 LCI's, issue #13): one picture over the whole cell, cells 44 and 45 in turn as before.
// Any other size: hudbg.h's picture ("Standard bitmap"). A picture of the extended layout refused, or without an answer twice in a row:
// the standard bitmap for this connection; if that fails too, the polygons (bgSendCoded). The HUD's own distance, unit and distance bar
// lie where the extended picture is: emptied and off while it is used.
const u32 kGreenM = 150, kXBarM = 500, kXBarStep = 50;
const int kXL = -66, kXSplit = 118, kXR = 183;  // cell 44's columns: the left part, the right part's start and end
const u16 kXNum = 0x27;
const int kXNumX = 8, kXNumW = 108, kXNumH = 31, kXNumDx = 66, kXNumDy = 27;
bool g_xNumOk;       // cell 39 answered 250 x 31 and takes the number
bool g_xHalves;      // the two parts are on show
bool g_xNumShown;
u32 g_xSum[2], g_xNumSum, g_xNumKey, g_xFails;
int g_xNumY;         // the last row of the number's picture in cell 39 now (bgxNumBot)
int g_xNumBase;      // v2.5: and its baseline
struct XNum {        // the number kept out of the picture for cell 39 ("" none)
  char s[16];
  int y, unit, pal;
} g_xNum;
// v2.5: the last row of cell 39's picture: the baseline, or 4 rows below it with yd, whose y goes under the baseline and was cut there
const int kXYdDrop = 4;
int bgxNumBot() {
  return g_xNum.y + (g_xNum.unit == 3 ? kXYdDrop : 0);
}

// sizes for a value, the largest first: the digits' size in bg::kNum, their height, the unit's size in bg::kUnit
const u8 kXFit[16][3] = { { 4, 56, 2 }, { 5, 42, 2 }, { 6, 38, 3 }, { 2, 36, 3 }, { 7, 34, 3 }, { 8, 32, 4 }, { 9, 30, 0 }, { 0, 28, 0 },
                          { 10, 26, 0 }, { 11, 24, 1 }, { 1, 22, 1 }, { 12, 20, 1 }, { 13, 18, 1 }, { 14, 16, 1 }, { 15, 14, 1 }, { 3, 11, 1 } };
// a value with its unit, at most px high and room wide: centred on cx, or from cx on (left)
void bgxFit(int cx, bool left, int baseline, const char *s, int unit, int px, int room, const BgRgb &cv, const BgRgb &cu) {
  if (!s[0])
    return;
  for (int i = 0; i < 16; i++) {
    if (kXFit[i][1] > px)
      continue;
    int w = bgValW(s, kXFit[i][0], unit, kXFit[i][2]);
    if (w > room && i < 15)
      continue;
    bgValueAt(left ? cx : cx - (w >> 1), baseline, s, kXFit[i][0], unit, kXFit[i][2], cv, cu);
    return;
  }
}
void bgxVal(int cx, bool left, int baseline, const char *s, int unit, int px, int room, int pal) {
  bgxFit(cx, left, baseline, s, unit, px, room, bgC(pal, cValue), bgC(pal, cUnit));
}
// v3.0: the turn's distance in places that stay (the number moved sideways with its digits): the unit in a slot at the right end,
// left-aligned in it, the number right-aligned before the slot, every digit as wide as the widest one; one size for all up to 999
int bgxDigitW(int z) {
  int w = 0;
  for (char ch = '0'; ch <= '9'; ch++)
    w = bgAdv((u32)bgGlyph(z, ch)) > w ? bgAdv((u32)bgGlyph(z, ch)) : w;
  return w;
}
int bgxUnitSlot(int unit, int uz) {  // the widest unit of its system: km m, else mi yd ft
  if (unit < 0 || unit >= 5)
    return 0;
  int w = 0;
  for (int u = 0; u < 5; u++)
    if ((u == 0 || u == 2) == (unit == 0 || unit == 2))
      w = bgAdv(bg::kUnit[uz][u]) > w ? bgAdv(bg::kUnit[uz][u]) : w;
  return w;
}
int bgxNumW(const char *s, int z) {
  int w = 0;
  for (const char *q = s; *q; q++) {
    int g = bgGlyph(z, *q);
    if (g >= 0)
      w += *q >= '0' && *q <= '9' ? bgxDigitW(z) : bgAdv((u32)g);
  }
  return w;
}
// at most px high and room wide, in a place as wide as "888" and the unit: centred on cx, or from cx on (left)
void bgxDist(int cx, bool left, int baseline, const char *s, int unit, int px, int room, int pal) {
  if (!s[0])
    return;
  for (int i = 0; i < 16; i++) {
    if (kXFit[i][1] > px)
      continue;
    int z = kXFit[i][0], uz = kXFit[i][2], slot = bgxUnitSlot(unit, uz), tail = slot ? 2 + slot : 0;
    int fixed = bgxNumW("888", z) + tail, w = bgxNumW(s, z) + tail;
    if ((fixed > room || w > room) && i < 15)
      continue;
    int xr = (left ? cx : cx - (fixed >> 1)) + (w > fixed ? w : fixed), x = xr - w;
    for (const char *q = s; *q; q++) {
      int g = bgGlyph(z, *q);
      if (g < 0)
        continue;
      int gw = *q >= '0' && *q <= '9' ? bgxDigitW(z) : bgAdv((u32)g);
      bgPut((u32)g, x + ((gw - bgAdv((u32)g)) >> 1), baseline, bgC(pal, cValue));
      x += gw;
    }
    if (slot)
      bgPut(bg::kUnit[uz][unit], xr - slot, baseline, bgC(pal, cUnit));
    return;
  }
}
// the distance to the turn: its number and the unit's index
int bgDistOf(const Guide &g, char *v, u32 cap) {
  char dn[9], du[8], ds[24];
  splitDist(g, dn, du);
  snprintf(ds, sizeof ds, "%s %s", dn, du);
  int u = bgSplit(ds, v, cap);
  if (u < 0 || !v[0]) {  // no unit or a localised text: from the metres sent
    if (g.dist >= 1000)
      u = bgKm(g.dist, v, cap);
    else
      snprintf(v, cap, "%u", g.dist), u = 2;
  }
  return u;
}
bool bgxNumApart() {
  return g_bgExt == 1 && g_xNumOk;
}
// the metres the bar is drawn with: 50 m steps (up) while the number goes apart, so that the picture is not sent for each number
u32 bgxBarM(u32 m) {
  return bgxNumApart() ? (m + kXBarStep - 1) / kXBarStep * kXBarStep : m;
}
bool bgxHasBar(const Guide &g, bool dep) {
  return !dep && g.type != 11 && g.dist && g.dist <= kXBarM;
}
bool bgxGreen(const Guide &g, bool dep) {
  return !dep && g.index != 0xfffeu && g.type != 11 && g.dist <= kGreenM;
}
void bgxBar(int x0, int x1, int y, int h, const Guide &g, int pal) {
  u32 m = bgxBarM(g.dist);
  if (m > kXBarM)
    m = kXBarM;
  int f = (int)((m * (u32)(x1 - x0) + kXBarM / 2) / kXBarM);
  bgRect(x0, y, x1, y + h - 1, bgC(pal, cNot));
  bgRect(x0, y, x0 + f, y + h - 1, bgC(pal, g.dist <= kGreenM ? cNow : cValue));
}
// v3.0: the gear beside the stock speed (small cells: x -36, big: x 3; its baseline the picture's lower rows): only in the extended
// layouts. While it shows, the lanes keep to the right of it and the compass tape is cut by the same on both sides
void bgxGear(int pal) {
  if (gearKey() != 0) {
    bool small = g_bgExt == 1;
    bgGear(small ? -36 : 3, true, small ? 86 : 112, pal);
  }
}
void bgxLanes(const Guide &g, int pal, int cx, int bottom) {
  u32 nl = g.nl > 8 ? 8 : g.nl;
  static const u8 kGap[2][9] = { { 0, 0, 30, 24, 18, 12, 7, 4, 2 }, { 0, 0, 38, 30, 22, 15, 10, 7, 5 } };
  int z = g_bgExt == 1 ? 3 : nl <= 6 ? 4 : 5, gap = kGap[g_bgExt == 1 ? 0 : 1][nl];
  bool gr = gearKey() != 0;
  int lo = gr ? (g_bgExt == 1 ? 8 : 46) : -1000, hi = gr ? (g_bgExt == 1 ? 183 : 282) : 1000, room = hi - lo + 1;
  if (gr && nl > 1) {
    static const u8 kNarrow[2] = { 1, 2 };  // 24 and 21 px
    for (int i = 0; i < 2 && (int)nl * (bg::kLaneW[z] + 1) - 1 > room; i++)
      z = g_bgExt != 1 && i == 0 ? 3 : kNarrow[i];
    if (((int)nl - 1) * gap > room - (int)nl * bg::kLaneW[z])
      gap = sdivp(room - (int)nl * bg::kLaneW[z], (int)nl - 1);  // no division helper on QNX
  }
  int w = bg::kLaneW[z], h = bg::kLaneH[z], total = (int)nl * w + ((int)nl - 1) * gap, x0 = cx - (total >> 1);
  if (x0 < lo)
    x0 = lo;
  if (x0 + total > hi + 1)
    x0 = hi + 1 - total;
  bool lht = g.side == 1;
  for (u32 i = 0; i < nl; i++) {
    const Lane &L = g.lanes[i];
    int cell = laneCellOf(L, lht);
    if (cell < 0 || cell >= art::kLaneCellN)
      continue;
    int x = x0 + (int)i * (w + gap), y = bottom - h;
    bgPut(bg::kLane[z][cell][1], x, y, bgC(pal, cNot), lht, w);
    bgPut(bg::kLane[z][cell][0], x, y, bgC(pal, L.status >= 2 ? cRec : L.status == 1 ? cCan : cNot), lht, w);
  }
}
// what the right column shows: 0 the time and distance left, 1 the exit's number, 2 the turn after
int bgxRight(const Guide &g, u32 stage, bool dep) {
  if (dep || stage < 1)
    return 0;
  if (bgRbType(g.type) && g.type >= 28)
    return 1;
  return g.hasNext && !bgPin(g.type) && !bgPin(g.nType) ? 2 : 0;
}
void bgxLeft(const Guide &g, char *t, u32 tcap, char *d, u32 dcap, int &u) {  // the time and distance left
  bgTimeText(g, t, tcap);
  bgRemText(g, d, dcap);
  u = g.remUnits <= 4 ? (int)g.remUnits : -1;
}
void bgxRouteCv(const Guide &g, u32 stage, bool dep) {
  int pal = bgPalOf();
  bool small = g_bgExt == 1, arrive = g.index == 0xfffeu;
  g_xNum.s[0] = 0;
  if (small)
    cvSize(kXR - kXL + 1, 89, kXL, 0);
  else
    cvSize(286, 115, 0, 0);
  const BgRgb &side = bgC(pal, cSide), &line = bgC(pal, cLine);
  char a[16], b[16];
  if (arrive) {  // the flag and the trip: its time over its distance (nothing when its start was not seen)
    bool pin = !small && bg::kTurn[7][bg::kTurnOf[g.type < 54 ? g.type : 0][0]][0] != 65535;  // the flags alone have 100 px
    bgTurn(g, g.type, g.angle, g.side, pin ? 7 : 6, small ? -66 : pin ? 18 : 26, small ? -4 : pin ? 7 : 15, bgC(pal, cArrow), side, false);
    if (!small)
      bgRect(142, 6, 144, 108, line);
    if (!g_bgArrKnown)
      return;
    hmText(g_bgArrMin, a, sizeof a);
    int un = bgKm(g_bgArrM, b, sizeof b);
    bgxGear(pal);
    bgxVal(small ? 20 : 216, small, small ? 34 : 50, a, -1, 42, small ? 150 : 130, pal);
    bgxVal(small ? 20 : 216, small, small ? 74 : 100, b, un, 42, small ? 150 : 130, pal);
    return;
  }
  bool lanes = g.nl != 0, bar = bgxHasBar(g, dep);
  int right = bgxRight(g, stage, dep), u = -1;
  const BgRgb &route = bgC(pal, bgxGreen(g, dep) ? cNow : cArrow);
  char v[16] = { 0 };
  if (g.type != 11 || g.dist)
    u = bgDistOf(g, v, sizeof v);
  if (small) {
    int base = lanes ? (bar ? 41 : 45) : bar ? 49 : 53;
    if (lanes)
      bgTurn(g, g.type, g.angle, g.side, 0, -66, 0, route, side, right != 1);
    else
      bgTurn(g, g.type, g.angle, g.side, 2, -66, 2, route, side, right != 1);
    if (bgxNumApart()) {
      snprintf(g_xNum.s, sizeof g_xNum.s, "%s", v);
      g_xNum.y = base, g_xNum.unit = u, g_xNum.pal = pal;
    } else
      bgxDist(kXNumX, true, base, v, u, 42, 104, pal);
    if (bar)
      bgxBar(8, 115, lanes ? 50 : 62, 6, g, pal);
    bgRect(121, lanes ? 2 : 4, 123, lanes ? 57 : 74, line);
    if (right == 1) {
      snprintf(a, sizeof a, "%u", g.type - 27);
      bgxFit(154, false, lanes ? 43 : 52, a, -1, 36, 58, bgC(pal, cExit), bgC(pal, cExit));
    } else if (right == 2) {
      int z = lanes ? 3 : 4;
      bgTurn(g, g.nType, g.nAngle, g.nSide, z, lanes ? 134 : 130, lanes ? 1 : 3, bgC(pal, cSmall), side, false);
      int nu = bgSplit(g.nStr, a, sizeof a);
      bgxVal(154, false, lanes ? 57 : 74, a, nu, lanes ? 20 : 22, 58, pal);
    } else {
      bgxLeft(g, a, sizeof a, b, sizeof b, u);
      bgxVal(154, false, lanes ? 26 : 33, a, -1, 26, 57, pal);
      bgxVal(154, false, lanes ? 56 : 69, b, u, 26, 57, pal);
    }
    if (lanes)
      bgxLanes(g, pal, 71, 89);
    bgxGear(pal);
    return;
  }
  // 286 x 115
  if (lanes) {
    bgTurn(g, g.type, g.angle, g.side, 5, 2, 2, route, side, right != 1);
    bgxDist(77, true, bar ? 48 : 50, v, u, bar ? 36 : 34, 88, pal);
    if (bar)
      bgxBar(78, 163, 58, 7, g, pal);
    bgRect(169, 6, 171, 68, line);
  } else if (bar) {
    bgTurn(g, g.type, g.angle, g.side, 5, 30, 0, route, side, right != 1);
    bool gr = gearKey() != 0;  // v3.0: the gear at the lower left: the distance and its bar right of it
    bgxDist(gr ? 89 : 66, false, 102, v, u, 34, gr ? 96 : 130, pal);
    bgxBar(gr ? 44 : 10, gr ? 134 : 122, 108, 7, g, pal);
    bgRect(142, 4, 144, 114, line);
  } else {
    bgTurn(g, g.type, g.angle, g.side, 6, 24, 0, route, side, right != 1);
    bool gr = gearKey() != 0;
    bgxDist(gr ? 89 : 66, false, 112, v, u, 34, gr ? 96 : 130, pal);
    bgRect(142, 6, 144, 108, line);
  }
  int cx = lanes ? 229 : 216, room = lanes ? 108 : 130;
  if (right == 1) {
    snprintf(a, sizeof a, "%u", g.type - 27);
    bgxFit(cx, false, lanes ? 58 : 76, a, -1, 56, room, bgC(pal, cExit), bgC(pal, cExit));
  } else if (right == 2) {
    int nu = bgSplit(g.nStr, a, sizeof a);
    if (lanes) {
      bgTurn(g, g.nType, g.nAngle, g.nSide, 4, 178, 11, bgC(pal, cSmall), side, false);
      bgxVal(225, true, 50, a, nu, 24, 60, pal);
    } else {
      bgTurn(g, g.nType, g.nAngle, g.nSide, 0, 185, 4, bgC(pal, cSmall), side, false);
      bgxVal(cx, false, 102, a, nu, 34, room, pal);
    }
  } else {
    bgxLeft(g, a, sizeof a, b, sizeof b, u);
    bgxVal(cx, false, lanes ? 34 : 50, a, -1, lanes ? 34 : 42, room, pal);
    bgxVal(cx, false, lanes ? 69 : 100, b, u, lanes ? 34 : 42, room, pal);
  }
  if (lanes)
    bgxLanes(g, pal, 143, 115);
  bgxGear(pal);
}
// without a route: the arrow (bgCmpNeedle), the drive's time over its distance, the compass tape (hudbg.h bgOffCv / bgTape, larger)
void bgxTape(u32 hdg10, bool lost, int pal) {
  bool small = g_bgExt == 1;
  const BgRgb &maj = bgC(pal, lost ? cNot : cMaj), &nc = bgC(pal, lost ? cNot : cNorth);
  const BgRgb &lc = bgC(pal, lost ? cNot : cLong), &sc = bgC(pal, lost ? cNot : cShort);
  bool gr = gearKey() != 0;  // v3.0: cut by the same on both sides, so that the pointer stays in the middle
  const int cx = small ? 71 : 143, y0 = small ? 78 : 101, xl = gr ? (small ? 4 : 42) : small ? -38 : 2, xr = gr ? (small ? 138 : 244) : small ? 181 : 283,
            fade = small ? 30 : 40;
  int h = (int)hdg10;
  int k0 = (h - 1400 + 7200) / 225 - 32;
  for (int k = k0; k <= k0 + 13; k++) {
    int a = k * 225, off = (a - h) * (small ? 23 : 26);  // 1.15 / 1.3 px a degree: 200ths of a pixel a tenth
    int x = cx + (off >= 0 ? (off + 100) / 200 : -((-off + 100) / 200));
    if (x < xl || x > xr)
      continue;
    int ed = x - xl < xr - x ? x - xl : xr - x;
    u32 f = ed >= fade ? 256 : small ? (u32)(ed * 256 / 30) : (u32)(ed * 256 / 40);
    int aa = ((a % 3600) + 3600) % 3600;
    if (aa % 900 == 0) {
      u32 di = (u32)(aa / 900) & 3;
      if (ed >= (small ? 12 : 14))
        bgPut(small ? bg::kDir[di * 2] : bg::kDirX[di], x, y0, di == 0 ? nc : maj, false, 0, f);
    } else {
      bool lng = aa % 450 == 0;
      int hh = small ? (lng ? 10 : 6) : lng ? 13 : 8;
      for (int y = y0 - hh; y < y0 + hh; y++)
        for (int dx = -1; dx <= (!small && lng ? 2 : 1); dx++)
          bgPix(x + dx, y, lng ? lc : sc, (255 * f) >> 8);
    }
  }
  bgPut(small ? bg::kPointer : bg::kPointerX, cx, small ? 57 : 74, bgC(pal, lost ? cNot : cPtr));
}
void bgxOffCv(bool trip, bool tape) {
  int pal = bgPalOf();
  bool small = g_bgExt == 1, lost;
  g_xNum.s[0] = 0;
  if (small)
    cvSize(kXR - kXL + 1, 89, kXL, 0);
  else
    cvSize(286, 115, 0, 0);
  u32 hdg = bgHdg16(lost);
  if (tape) {
    u32 n = bgCmpNeedle(hdg) >> 1;  // the heading is one of 16 steps
    bgPut(bg::kNeedleX[small ? 0 : 1][n & 15], small ? -1 : 71, small ? 29 : 37, bgC(pal, lost ? cNot : cValue));
  }
  bgxGear(pal);
  if (trip) {
    char t[12], d[16];
    driveText(t, sizeof t);
    int un = bgKm(bgDriveM(), d, sizeof d);
    bgxVal(small ? 128 : 216, false, small ? 25 : 35, t, -1, small ? 30 : 38, small ? 100 : 130, pal);
    bgxVal(small ? 128 : 216, false, small ? 54 : 71, d, un, small ? 30 : 38, small ? 100 : 130, pal);
  }
  if (trip && tape)
    bgRect(small ? 70 : 142, small ? 2 : 6, small ? 72 : 144, small ? 51 : 68, bgC(pal, cLine));
  if (tape)
    bgxTape(hdg, lost, pal);
}
