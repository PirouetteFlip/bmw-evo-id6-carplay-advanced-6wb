// ---- CPA_own v2.6: the colour bitmap on a BMW 6WA cluster with a HUD ("(beta) Colour bitmap", the default there) ----
// Included by hudbg.h inside namespace hud. The same guidance as hudbg.h's picture (the turn, its distance and bar, the turn after or
// the time and distance left, the lanes; without a route the compass and the drive), for the menu's "BMW 6WA" alone.
// A 6WA has one terminal (82/00) that draws either on the HUD or on the cluster's display. Its junction-view cells 0x13 / 0x14 (frame
// 0x10) take colour pictures (C05, format 0x83: 16-bit pixels 1-5-5-5 in runs, as the MINI's; idea and the MINI's picture format:
// shinjy0720's MINI-Custom-App-Installer), the other cells answer but do not draw them. The cell's corner is at x 158 of the HUD's
// content (512 x 128). Our picture is 248 x 77 at y 22: under the street name, over the dark strip the cluster always draws at y 99.
// C05 is answered also when nothing is shown, so the size question (C04) decides: 0x13 / 0x14 answer 250 x 116 while the guidance goes
// to the HUD, 0 x 0 while it goes to the cluster's display or there is no HUD. Only while they answer their size the bitmap is used;
// it is asked again every few seconds (the HUD can be switched off on the road), and otherwise the original arrows are drawn.
// While the bitmap is on, the original arrow, distance, unit and bar are left empty (waSkips, waClear); the street line stays the
// cluster's own text. v2.7: the picture's bytes in the order a 6WA reads them (waCode).
// v2.7: with the original arrows chosen (or the bitmap given up) and the guidance on the HUD, the polygons are drawn as on a MINI's
// HUD (hud.h smallHud): the turn at 72 px in the 126 x 77 buffer, the lanes in the lane cells 9 / 10 (184 x 17) under it. Only while
// all of these cells answer their sizes (waPoly); anywhere else (the cluster's display, no HUD) the original drawing.
const u16 kWaFrame = 0x10, kWaA = 0x13, kWaB = 0x14;
const int kWaW = 248, kWaH = 77, kWaY = 22;
// v3.0: with the gear the picture reaches down to y 116, the gear right of the stock km/h (HUD x 191; km/h ends at 185). The rows added
// are 0 where black (without bit 15), so that they do not cover the stock text (not seen in a car)
const int kWaGearH = 94, kWaGearX = 33, kWaGearB = 92;
const u32 kWaSeg = 438, kWaAskMs = 3000, kWaMisses = 4;  // a C05 call's share of the picture as on the MINI
volatile u16 g_waW[2], g_waH[2];
volatile bool g_waGot[2];
u32 g_waAskAt, g_waMiss, g_waKey0;
bool g_waHud;     // v2.7: 0x13 / 0x14 answer their size: the guidance goes to the HUD
bool g_waKnown;   // v3.0: where the guidance goes is known (answered, or given up)
bool g_waBarOff;  // the cluster's distance bar hidden by us
bool g_waHidden;  // and its arrow's cells
void waSized(u16 h, u16 w, u16 ht) {  // the DSI thread: an answer to the size question, 0 x 0 too
  if (h != kWaA && h != kWaB)
    return;
  g_waW[h - kWaA] = w;
  g_waH[h - kWaA] = ht;
  g_waGot[h - kWaA] = true;
}
bool waCar() {
  return g_car == kCar6wa && !g_6wb && !g_mirror;
}
// v3.0: "Show on the HUD / cluster" off. A 6WB's cluster is 82/00 (its HUD without "Show on the HUD": no copies, readInst). A 6WA's one
// terminal draws on the HUD while g_waHud, else on the cluster
bool sideOff(u8 inst) {
  if (!g_optNoHud && !g_optNoClus)
    return false;
  if (g_6wb)
    return inst == 0 && g_optNoClus;
  return waCar() && inst == g_inst && (!g_waKnown || (g_waHud ? g_optNoHud : g_optNoClus));
}
bool bgBusy();
void leftClear();
// v3.0: before where the guidance goes is set anew: what a side that is off now would keep is cleared while we may still draw, and
// a side that is on again gets everything once more
void waSide(bool hud) {
  bool was = g_waKnown && !(g_waHud ? g_optNoHud : g_optNoClus), is = !(hud ? g_optNoHud : g_optNoClus);
  if (was && !is && !bgBusy())
    leftClear();
  g_waKnown = true;
  g_waHud = hud;
  if (!was && is && (g_optNoHud || g_optNoClus))
    redrawSoon();
}
bool waLaneCells() {  // the lane cells answered 184 x 17
  int sl = slotOf(g_inst);
  miniCells();
  return sl >= 0 && g_mlA < 64 && g_mlB < 64 && g_cellW[sl][g_mlA] == 184 && g_cellH[sl][g_mlA] == 17 && g_cellW[sl][g_mlB] == 184 &&
         g_cellH[sl][g_mlB] == 17;
}
bool waPoly() {
  return g_waHud && !g_bgWa && waCar() && g_fitW == 126 && g_fitH == 77 && waLaneCells();
}
u16 waBar() {
  return hBar ? hBar : 0x16;
}
// hud.h call(): what is not sent while the bitmap is on (it would show over or under the picture); the arrow's swap only while the
// picture shows (a route's end leaves the cells as the BMW navigation does)
bool waSkips(u16 fkt, const u8 *d, u32 n) {
  if (!g_bgWa || n < 2 || fkt == 0xC04 || (fkt == kSwitchVisibility && !g_bgShown))
    return false;
  u16 h = (u16)(d[0] << 8 | d[1]);
  return h == hBufA || h == hBufB || h == hDist || h == hUnit || h == waBar();
}
void waNoText(u16 h) {  // an empty text, UTF-16 as this cluster's others
  if (!h)
    return;
  u8 d[5] = { (u8)(h >> 8), (u8)h, 0, 0, 0 };
  int sl = slotOf(g_inst);
  if (sl >= 0) {
    g_txtPend[sl]++;
    g_txtSentMs[sl] = nowMs();
  }
  tSend(g_inst, kSetText, d, 5);
}
void waClear() {  // the original arrow and bar hidden (an emptied arrow cell still covers the picture with a black box), distance and unit empty
  u8 a[2] = { (u8)(hBufA >> 8), (u8)hBufA }, b[2] = { (u8)(hBufB >> 8), (u8)hBufB };
  tSend(g_inst, kRemoveAll, a, 2);
  tSend(g_inst, kRemoveAll, b, 2);
  tHB(g_inst, kSetVisibility, hBufA, 0);
  tHB(g_inst, kSetVisibility, hBufB, 0);
  g_waHidden = true;
  waNoText(hDist);
  waNoText(hUnit);
  tHB(g_inst, kSetVisibility, waBar(), 0);
  g_waBarOff = true;
}
// the arrow's cells as the BMW navigation keeps them, one shown (the one it swapped in since, if it did) and one hidden: it may draw
// there from now on
void waStock() {
  if (!g_waHidden)
    return;
  g_waHidden = false;
  int sl = slotOf(g_inst);
  g_visible = sl >= 0 && g_vis[sl][0] == 1 ? hBufA : hBufB;
  tHB(g_inst, kSetVisibility, g_visible, 1);
  tHB(g_inst, kSetVisibility, otherBuf(g_visible), 0);
}
// after a finished mm-ipod (probe.cpp): nothing of the picture stays, the BMW navigation's cells and bar as they were
void waLeft() {
  if (!waCar())
    return;
  tHB(g_inst, kSetVisibility, kWaA, 0);
  tHB(g_inst, kSetVisibility, kWaB, 0);
  tHB(g_inst, kSetVisibility, kWaFrame, 0);
  g_waHidden = true;
  waStock();
  tHB(g_inst, kSetVisibility, waBar(), 1);
  if (askSize(kWaA) && g_askW >= kWaW && waCar()) {  // v2.7: on the HUD: our lanes too
    miniCells();
    g_mlShown = g_mlA;
    miniLaneHide();
  }
}
bool waShown() {
  return g_bgWa && g_bgShown;
}
// v3.0 (issue #18, a 6WA's HUD, reported by sgh430): a visibility call during a speed camera warning takes the warning's camera
// picture away. While it holds, ours is only emptied (once), the cells stay as they are; its end draws everything again
bool g_waHeld;
void waHold() {
  if (!g_bgShown || g_waHeld)
    return;
  g_waHeld = true;
  u8 d[2] = { (u8)(g_bgShown >> 8), (u8)g_bgShown };
  tSend(g_inst, kRemoveAll, d, 2);
  g_bgKey = 0;
}
void waHide() {
  g_waHeld = false;
  if (g_bgShown) {
    tHB(g_inst, kSetVisibility, g_bgShown, 0);
    tHB(g_inst, kSetVisibility, kWaFrame, 0);
  }
  g_bgShown = 0;
  g_bgKey = 0;
  waStock();
}
// ---- the picture ----
void waLanes(const Guide &g, int pal, int cx) {
  static const u8 kGap[9] = { 0, 0, 34, 26, 18, 11, 5, 5, 2 };
  u32 nl = g.nl > 8 ? 8 : g.nl;
  const int z = 3;  // 27 rows
  int w = bg::kLaneW[z], h = bg::kLaneH[z], gap = kGap[nl], x0 = cx - (((int)nl * w + ((int)nl - 1) * gap) >> 1);
  bool lht = g.side == 1;
  for (u32 i = 0; i < nl; i++) {
    const Lane &L = g.lanes[i];
    int cell = laneCellOf(L, lht);
    if (cell < 0 || cell >= art::kLaneCellN)
      continue;
    int x = x0 + (int)i * (w + gap), y = kWaH - h;
    bgPut(bg::kLane[z][cell][1], x, y, bgC(pal, cNot), lht, w);
    bgPut(bg::kLane[z][cell][0], x, y, bgC(pal, L.status >= 2 ? cRec : L.status == 1 ? cCan : cNot), lht, w);
  }
}
// the canvas, with the gear already in it when it shows
void waCvBegin(int pal) {
  bool gr = gearKey() != 0 && g_waH[0] >= kWaY + kWaGearH && g_waH[1] >= kWaY + kWaGearH;
  cvSize((u32)kWaW, (u32)(gr ? kWaGearH : kWaH), 0, 0);
  if (gr)
    bgGear(kWaGearX, true, kWaGearB, pal, true);
}
void waRouteCv(const Guide &g, u32 stage, bool dep) {
  int pal = bgPalOf();
  waCvBegin(pal);
  const BgRgb &side = bgC(pal, cSide), &line = bgC(pal, cLine);
  char a[16], b[16], v[16] = { 0 };
  if (g.index == 0xfffeu) {  // the flag and the trip: its time over its distance (nothing when its start was not seen)
    bgTurn(g, g.type, g.angle, g.side, 5, 2, 2, bgC(pal, cArrow), side, false);
    if (!g_bgArrKnown)
      return;
    hmText(g_bgArrMin, a, sizeof a);
    int un = bgKm(g_bgArrM, b, sizeof b);
    bgxVal(88, true, 32, a, -1, 36, 156, pal);
    bgxVal(88, true, 71, b, un, 36, 156, pal);
    return;
  }
  bool lanes = g.nl != 0, bar = bgxHasBar(g, dep), many = g.nl > 6;
  int right = bgxRight(g, stage, dep), u = -1;
  const BgRgb &route = bgC(pal, bgxGreen(g, dep) ? cNow : cArrow);
  if (g.type != 11 || g.dist)
    u = bgDistOf(g, v, sizeof v);
  if (lanes) {
    int x = many ? 66 : 74;
    bgTurn(g, g.type, g.angle, g.side, many ? 4 : 0, many ? 2 : 0, 3, route, side, right != 1);
    bgxDist(x, true, bar ? 32 : 38, v, u, 38, many ? 112 : 104, pal);
    if (bar)
      bgxBar(x, 175, 38, 6, g, pal);
    bgRect(182, 5, 184, 45, line);
  } else {
    bgTurn(g, g.type, g.angle, g.side, 5, 0, 3, route, side, right != 1);
    bgxDist(80, true, bar ? 43 : 50, v, u, 38, 98, pal);
    if (bar)
      bgxBar(81, 175, 54, 6, g, pal);
    bgRect(182, 6, 184, 73, line);
  }
  const int cx = 217;
  if (right == 1) {
    snprintf(a, sizeof a, "%u", g.type - 27);
    bgxFit(cx, false, lanes ? 38 : 53, a, -1, lanes ? 36 : 38, 60, bgC(pal, cExit), bgC(pal, cExit));
  } else if (right == 2) {
    int nu = bgSplit(g.nStr, a, sizeof a);
    bgTurn(g, g.nType, g.nAngle, g.nSide, lanes ? 1 : 4, lanes ? 199 : 194, lanes ? 0 : 5, bgC(pal, cSmall), side, false);
    bgxVal(cx, false, lanes ? 47 : 70, a, nu, lanes ? 20 : 24, 60, pal);
  } else {
    bgxLeft(g, a, sizeof a, b, sizeof b, u);
    bgxVal(cx, false, lanes ? 22 : 32, a, -1, lanes ? 26 : 30, 60, pal);
    bgxVal(cx, false, lanes ? 46 : 68, b, u, lanes ? 26 : 30, 60, pal);
  }
  if (lanes)
    waLanes(g, pal, many ? 124 : 156);
}
// without a route: the arrow (bgCmpNeedle), the drive's time over its distance, the compass tape (x 27..219: beside the cluster's "km/h")
void waOffCv(bool trip, bool tape) {
  int pal = bgPalOf();
  bool lost;
  waCvBegin(pal);
  u32 hdg = bgHdg16(lost);
  if (trip) {
    char t[12], d[16];
    driveText(t, sizeof t);
    int un = bgKm(bgDriveM(), d, sizeof d);
    bgxVal(tape ? 185 : 124, false, tape ? 21 : 33, t, -1, tape ? 24 : 30, 112, pal);
    bgxVal(tape ? 185 : 124, false, tape ? 43 : 66, d, un, tape ? 24 : 30, 112, pal);
  }
  if (!tape)
    return;
  if (trip)
    bgRect(122, 5, 124, 43, bgC(pal, cLine));
  u32 k16 = bgCmpNeedle(hdg) >> 1;  // the heading is one of 16 steps
  bgPut(bg::kNeedleX[2][k16 & 15], trip ? 62 : 124, 25, bgC(pal, lost ? cNot : cValue));
  const int cx = 123, y0 = 66, xl = 27, xr = 219;
  int h = (int)hdg, k0 = (h - 1400 + 7200) / 225 - 32;
  for (int k = k0; k <= k0 + 13; k++) {
    int a = k * 225, off = (a - h) * 23;  // 1.15 px a degree
    int x = cx + (off >= 0 ? (off + 100) / 200 : -((-off + 100) / 200));
    if (x < xl || x > xr)
      continue;
    int ed = x - xl < xr - x ? x - xl : xr - x;
    u32 f = ed >= 30 ? 256 : (u32)(ed * 256 / 30);
    int aa = ((a % 3600) + 3600) % 3600;
    if (aa % 900 == 0) {
      u32 di = (u32)(aa / 900) & 3;
      if (ed >= 12)
        bgPut(bg::kDir[di * 2], x, y0, bgC(pal, lost ? cNot : di == 0 ? cNorth : cMaj), false, 0, f);
    } else {
      bool lng = aa % 450 == 0;
      int hh = lng ? 10 : 6;
      for (int y = y0 - hh; y < y0 + hh; y++)
        for (int dx = -1; dx <= 1; dx++)
          bgPix(x + dx, y, bgC(pal, lost ? cNot : lng ? cLong : cShort), (255 * f) >> 8);
    }
  }
  bgPut(bg::kPointer, cx, 47, bgC(pal, lost ? cNot : cPtr));
}
// ---- the C05 format 0x83 ----
u16 waPix(const u8 *p) {  // A B G R over black -> 1-5-5-5, opaque
  u32 a = p[0], r = (p[3] * a + 127) / 255u, g = (p[2] * a + 127) / 255u, b = (p[1] * a + 127) / 255u;
  return (u16)(0x8000u | (r >> 3) << 10 | (g >> 3) << 5 | b >> 3);
}
// the canvas (an even width) into g_bgPic: width and height, then each row in runs (0x80 | n-1: a pixel n times; n-1: n pixels as they
// are), the pixels of each pair swapped; filled up to whole 32-bit words. v2.7: a 6WA reads the runs from these words, their last byte
// first (a MINI: in order), so each word after the first (width and height) is turned round. 0: too big
u32 waCode() {
  BmEnc e;
  encBegin(e, g_bgPic, sizeof g_bgPic, g_cvW, g_cvH);
  static u16 row[256];
  u32 w = g_cvW;
  for (u32 j = 0; j < g_cvH; j++) {
    const u8 *s = g_cv + j * w * 4;
    for (u32 i = 0; i < w; i++)
      row[i] = waPix(s + (i ^ 1) * 4);
    for (u32 i = 0; j >= (u32)kWaH && i < w; i++)  // v3.0: the gear's rows: black is not drawn at all
      if (row[i] == 0x8000u)
        row[i] = 0;
    for (u32 i = 0; i < w;) {
      u32 n = 1;
      while (i + n < w && n < 128 && row[i + n] == row[i])
        n++;
      if (n >= 2) {
        encByte(e, (u8)(0x80 | (n - 1)));
        encByte(e, (u8)(row[i] >> 8)), encByte(e, (u8)row[i]);
        i += n;
        continue;
      }
      while (i + n < w && n < 128 && (i + n + 1 >= w || row[i + n] != row[i + n + 1]))
        n++;
      encByte(e, (u8)(n - 1));
      for (u32 q = 0; q < n; q++)
        encByte(e, (u8)(row[i + q] >> 8)), encByte(e, (u8)row[i + q]);
      i += n;
    }
  }
  while (e.n & 3)
    encByte(e, 0);
  if (e.bad)
    return 0;
  for (u8 *p = g_bgPic + 4, *end = g_bgPic + e.n; p < end; p += 4) {
    u8 a = p[0], b = p[1];
    p[0] = p[3], p[1] = p[2], p[2] = b, p[3] = a;
  }
  return e.n;
}
// ---- sending ----
bool g_waPicOld;  // v3.0: a 6WA did not take a picture as type 1: the drawing's type, as up to v2.9
bool g_waPieces;  // v3.0: a 6WA did not take a picture in one call: in pieces from then on
int waUploadOnce(u16 cell, u32 len, u8 *m, u32 seg) {  // 1 taken, else the failing call's result (bgCall)
  u8 rm[2] = { (u8)(cell >> 8), (u8)cell };
  bgCall(kRemoveAll, rm, 2);
  u32 segs = 0;
  for (u32 o = 0; o < len; o += seg)
    segs++;
  if (!len || segs > 255)
    return -1;
  for (u32 k = 0, o = 0; k < segs; k++, o += seg) {
    u32 part = len - o < seg ? len - o : seg;
    m[0] = (u8)(cell >> 8), m[1] = (u8)cell, m[2] = m[3] = m[4] = 0, m[5] = (u8)kWaY;
    m[6] = 0x83, m[7] = (u8)(k + 1), m[8] = (u8)segs, m[9] = 0;
    memcpy(m + 10, g_bgPic + o, part);
    int r = bgCall(0xC05, m, 10 + part, 3000);
    if (r <= 0)
      return r;
  }
  return 1;
}
// v3.0 (issue #18): a picture goes in one call as type 1 (as the 6WB's). One not taken goes in pieces as type 1, then once more
// with the drawing's type; the way that is taken stays
int waUpload(u16 cell, u32 len) {
  static u8 m[10 + kWaSeg];
  bool whole = !g_waPieces && !g_waPicOld && len <= kBmSegMax;
  if (whole && waUploadOnce(cell, len, g_bmMsg, kBmSegMax) > 0)
    return 1;
  int r = waUploadOnce(cell, len, m, kWaSeg);
  if (r <= 0 && !g_waPicOld && g_tx != 1) {
    g_waPicOld = true;
    r = waUploadOnce(cell, len, m, kWaSeg);
    if (r > 0)
      logf1("CarPlayMenu: HUD: v3.0 6WA bitmap: not taken as type 1: type %u from now on", g_tx);
    else
      g_waPicOld = false;  // neither way: not the type
  }
  if (whole && r > 0) {
    g_waPieces = true;
    logf1("CarPlayMenu: HUD: v3.0 6WA bitmap: not taken in one call (%u bytes): in pieces from now on", len);
  }
  return r;
}
// the picture into the cell not shown, then shown in place of the other one
bool waSend(const char *what) {
  u32 t0 = nowMs(), len = waCode();
  u16 old = g_bgShown, next = old == kWaA ? kWaB : kWaA, other = next == kWaA ? kWaB : kWaA;
  g_bgLen = len;
  int r = waUpload(next, len);
  if (r <= 0) {
    g_bgFails++;
    g_bgFailRow++;
    g_bgRetryAt = (nowMs() + kBgRetryMs) | 1;
    if (g_bgFailRow >= kBgGiveUp)
      g_bgGaveUp = true;  // waCheck turns it off
    if (g_bgFails <= 20 && g_log) {
      char e[200];
      snprintf(e, sizeof e, "CarPlayMenu: HUD: v2.6 6WA bitmap: the picture was not taken (%u bytes, %s %02x %02x), %u in a row", len,
               r < 0 ? "refused" : "no answer in 3 s", r < 0 ? g_c05ErrCode : 0, r < 0 ? g_c05ErrInfo : 0, g_bgFailRow);
      logT(e);
    }
    return false;
  }
  g_bgFailRow = 0;
  g_bgRetryAt = 0;
  if (bgBusy()) {  // a camera warning or the BMW navigation came meanwhile: not shown, drawn again after it
    if (held())
      waHold();
    else
      waHide();
    g_bgDirty = true;
    return false;
  }
  bool first = !old || g_bgDirty;
  if (first) {  // something else may have drawn since: the original arrow and texts empty, the frame's own texts and bar too
    waClear();
    waNoText(0x11);
    waNoText(0x12);
    tHB(g_inst, kSetVisibility, 0x15, 0);
    tHB(g_inst, kSetVisibility, kWaFrame, 1);
  }
  u8 sw[4] = { (u8)(other >> 8), (u8)other, (u8)(next >> 8), (u8)next };
  tSend(g_inst, kSwitchVisibility, sw, 4);
  tHB(g_inst, kSetVisibility, next, 1);
  tHB(g_inst, kSetVisibility, other, 0);
  g_bgShown = next;
  g_waHeld = false;
  g_bgSentMs = nowMs() ? nowMs() : 1;
  g_bgPics++;
  if ((g_bgPics <= 40 || verbose()) && g_log) {
    char m[200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.6 6WA bitmap: %s: %u bytes in %u ms", what, len, nowMs() - t0);
    logT(m);
  }
  return true;
}
// ---- on and off ----
void waOff(const char *why) {
  waHide();
  g_bgWa = false;
  g_bgOn = false;
  tHB(g_inst, kSetVisibility, kWaFrame, 0);
  memset(g_lastNum, 0xff, sizeof g_lastNum);
  memset(g_lastUnit, 0xff, sizeof g_lastUnit);
  measureBox();  // the arrow's cell has another size on the HUD (126 x 77) and on the cluster's display (176 x 126)
  redrawSoon();  // the original arrows and texts at the next step
  char m[200];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.6 6WA bitmap off: %s: the original arrows", why);
  logT(m);
}
// v2.7: the guidance went to the HUD or left it while the polygons are drawn: the other drawing from the next step
void waPolyTurn(bool onHud) {
  if (!onHud)
    miniLaneHide();
  measureBox();
  redrawSoon();
  logT(onHud ? "CarPlayMenu: HUD: v2.7 6WA HUD: the guidance goes to the HUD: the arrow and lanes at the HUD's own pixels"
             : "CarPlayMenu: HUD: v2.7 6WA HUD: the guidance is not on the HUD: the original drawing");
}
// worker, every tick (bgCheck): true on a 6WA (hudbg.h's own rules are the 6WB's)
bool waCheck() {
  if (!waCar()) {
    g_waHud = false;
    g_waKnown = false;
    if (g_bgWa)
      waOff("not a 6WA");
    return false;
  }
  if (g_waBarOff && bgBusy()) {  // a camera warning counts down on the bar, or the BMW navigation guides: the bar is its own again
    tHB(g_inst, kSetVisibility, waBar(), 1);
    g_waBarOff = false;
  }
  bool want = g_optWa && !g_bgGaveUp && !g_optNoHud;  // v3.0: the colour bitmap is for the HUD alone
  if (!want && g_bgWa)
    waOff(g_bgGaveUp ? "3 pictures in a row not taken" : "the original arrows chosen");
  u32 now = nowMs();
  if (g_waAskAt && g_waGot[0] && g_waGot[1]) {
    g_waMiss = 0;
    bool fits = true;
    for (int i = 0; i < 2; i++)
      if (g_waW[i] < kWaW || g_waW[i] > 256 || g_waH[i] < 110 || g_waH[i] > 120)
        fits = false;
    static u32 said = ~0u;
    u32 is = (u32)g_waW[0] << 16 | g_waH[0];
    if (is != said) {
      said = is;
      char m[200];
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.6 6WA bitmap: cells 0x13/0x14 are %u x %u / %u x %u: %s", g_waW[0], g_waH[0],
               g_waW[1], g_waH[1], fits ? "the guidance goes to the HUD" : "no picture there (no HUD, or it is off)");
      logT(m);
    }
    bool was = g_waHud;
    waSide(fits);
    if (fits && want && !g_bgWa) {
      miniLaneHide();  // v2.7: the polygons' lanes
      g_bgShown = 0;
      g_bgKey = 0;
      g_bgDirty = true;
      g_bgWa = true;
      g_bgOn = true;
      logT("CarPlayMenu: HUD: v2.6 6WA bitmap on");
    } else if (!fits && g_bgWa)
      waOff("the guidance no longer goes to the HUD");
    else if (!want && fits != was)
      waPolyTurn(fits);
  }
  if (g_waAskAt && now - g_waAskAt < kWaAskMs)
    return true;
  if (g_waAskAt && !(g_waGot[0] && g_waGot[1]) && ++g_waMiss >= kWaMisses) {
    bool was = g_waHud;
    waSide(false);
    if (g_bgWa)
      waOff("the size question is not answered any more");
    else if (was)
      waPolyTurn(false);
  }
  g_waGot[0] = g_waGot[1] = false;
  g_waAskAt = now ? now : 1;
  bool lanes = waLaneCells();
  u16 cells[4] = { kWaA, kWaB, g_mlA, g_mlB };
  for (u32 i = 0; i < (lanes ? 2 : 4); i++) {  // v2.7: the lane cells until they have answered
    u16 c = cells[i];
    u8 q[2] = { (u8)(c >> 8), (u8)c };  // two bytes: with a third this cluster answers an error
    send(g_host, kFBlock, g_inst, 0xC04, kOpStartResultAck, q, 2, g_tx);
    usleep(20000);
  }
  return true;
}
