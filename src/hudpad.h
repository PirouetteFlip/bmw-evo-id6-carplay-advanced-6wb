// ---- CPA_own v2.9: the controller's touchpad in CarPlay on iDrive 6 (the turn-by-turn-only install's Setup > Touchpad) ----
// Included by hud.h inside namespace hud (mm-ipod's MOST client). The HMI passes the touchpad on by itself: MOST AudioInput 24/70 fkt CD4
// TouchPadInput, op 0: 01, x, y (big-endian, ffff = no place), size, state 00 down / 01 there / 02 up. That the iPhone knows of a touchpad
// is carplay.ini's part (iniwide.h patchPad, cpm.cpp pad::, boot.sh). Here, while the touchpad is on (the switch file pad_try is there):
//   * a tap selects (unless pad_tap_off is there): CarPlay's touchpad has no select, so a short touch that hardly moves is answered with
//     the knob's press, CD3 ControllerInput as the HMI sends it: 00 01 00 .., and 50 ms later all 00. A hand on the knob touches the pad
//     too: no press when the knob or a button was used from 0.4 s before the touch to the press;
//   * a quick slide is not lost: the HMI sends the pad about every 80 ms only, so the biggest part of a quick slide often comes with its
//     up, and Connectivity passes an up on as "no finger". Such an up (100 units or more from the message before it, not the way back,
//     once a touch) is followed by that piece again with the finger down: down at the old place, half way, there, up, about 40 ms in
//     all; the HMI's next message stops it.
// A quick slide can have an 02 in its middle (00 02 01 02), so a tap counts when no 01 follows within kPadWaitMs. No tap: a touch without
// its 00 (the piece of a slide), or with a message without a place in it (a second finger, or the edge).
const u32 kPadTapMs = 450, kPadTapWay = 30, kPadKnobMs = 400, kPadWaitMs = 150, kPadGapMs = 160;
const int kPadLost = 100;      // an up this far from the message before it: that piece went lost
const u32 kPadStepUs = 10000;  // between the messages of a piece sent again
const u32 kPadLineMax = 400;   // a session's log lines
volatile bool g_padOn, g_padTap, g_padThread;
volatile u32 g_padWant;    // the time a tap ended, 0 none (padThread presses kPadWaitMs later)
volatile u32 g_padKnobAt;  // the HMI's last CD3
volatile u32 g_padSeq;     // the HMI's CD4s counted
u32 g_padLines;
struct PadTouch {
  bool on, start, bad, has, again;  // a finger there; its 00 seen; a message without a place; a place seen; a piece of it sent again
  u32 t0, last, up;                 // up: when it ended (0: never)
  int x0, y0, x, y, way;
};
PadTouch g_padT;
struct PadPiece {
  int x0, y0, x, y;
  u32 seq, at;
};
PadPiece g_padPiece;
volatile bool g_padPieceOn;  // set last by padMsg, cleared by padThread once taken
void padLog(const char *s) {
  if (g_padLines >= kPadLineMax)
    return;
  g_padLines++;
  char m[240];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.9 touchpad: %s", s);
  logT(m);
}
inline int padFar(int x0, int y0, int x, int y) {
  int a = x > x0 ? x - x0 : x0 - x, b = y > y0 ? y - y0 : y0 - y;
  return a > b ? a : b;
}
// a MOST message of 24/70 (the MOST reader's thread): nothing is sent from here
void padMsg(u16 src, u16 fkt, u8 op, const u8 *d, u32 n) {
  if (!g_padOn || g_listenOnly || op != 0 || src == g_self)
    return;
  u32 now = nowMs();
  if (fkt == 0xCD3) {  // the knob or a button (not our own)
    g_padKnobAt = now ? now : 1;
    g_padWant = 0;
    return;
  }
  if (fkt != 0xCD4 || n < 7)
    return;
  __sync_fetch_and_add(&g_padSeq, 1u);
  int x = d[1] << 8 | d[2], y = d[3] << 8 | d[4], s = d[6];
  bool here = x != 0xffff && y != 0xffff;
  PadTouch &t = g_padT;
  if (t.on && now - t.last > 2000)
    t.on = false, t.up = 0;  // its end was missed
  bool just = !t.on && t.up && now - t.up < kPadGapMs;  // it ended a moment ago
  if (s == 2 && !t.on && !just)
    return;  // an up of nothing known
  if (s == 0 || (!t.on && !just)) {
    memset(&t, 0, sizeof t);
    t.on = true;
    t.start = s == 0;
    t.t0 = t.last = now;
  } else if (!t.on && s != 2) {  // no end: the same touch goes on
    t.on = true;
    g_padWant = 0;
  }
  bool again = false;
  if (!here)
    t.bad = true;
  else if (!t.has) {
    t.has = true;
    t.x0 = x, t.y0 = y;
  } else {
    int w = padFar(t.x0, t.y0, x, y);
    if (w > t.way)
      t.way = w;
    // not the way back (the next touch's place, its down not told), and once a touch (two would be two slides to the iPhone)
    bool back = padFar(t.x0, t.y0, t.x, t.y) >= (int)kPadTapWay && (t.x - t.x0) * (x - t.x) + (t.y - t.y0) * (y - t.y) < 0;
    again = s == 2 && now - t.last <= kPadGapMs && padFar(t.x, t.y, x, y) >= kPadLost && !back && !t.bad && !t.again;
  }
  if (again) {
    t.again = true;
    if (!g_padPieceOn) {
      g_padPiece.x0 = t.x, g_padPiece.y0 = t.y, g_padPiece.x = x, g_padPiece.y = y;
      g_padPiece.seq = g_padSeq, g_padPiece.at = now;
      __sync_synchronize();
      g_padPieceOn = true;
    }
  }
  if (here)
    t.x = x, t.y = y;
  t.last = now;
  if (s != 2 || !t.on)
    return;
  t.on = false;
  t.up = now ? now : 1;
  if (!g_padTap || !t.has || !t.start || t.bad || now - t.t0 >= kPadTapMs || t.way >= (int)kPadTapWay)
    return;
  u32 k = g_padKnobAt;
  if (k && now - k < now - t.t0 + kPadKnobMs) {
    padLog("a tap, but the knob was used: no press");
    return;
  }
  g_padWant = now ? now : 1;
}
bool padPut(int x, int y, u8 s) {
  u8 q[7] = { 1, (u8)(x >> 8), (u8)x, (u8)(y >> 8), (u8)y, 0x32, s };
  return cpHomeSend(0xCD4, q, sizeof q);
}
void padPieceSend() {
  PadPiece p = g_padPiece;
  __sync_synchronize();
  g_padPieceOn = false;
  u32 k = 0;
  bool ok = true;
  while (ok && k < 4 && g_padSeq == p.seq) {  // the HMI's next one stops it
    if (k == 0)
      ok = padPut(p.x0, p.y0, 0);
    else if (k == 1)
      ok = padPut((p.x0 + p.x) / 2, (p.y0 + p.y) / 2, 1);
    else
      ok = padPut(p.x, p.y, k == 2 ? 1 : 2);
    if (++k < 4)
      usleep(kPadStepUs);
  }
  char m[160];
  snprintf(m, sizeof m, "a quick slide's end again, %d,%d to %d,%d: %u of 4 %s, %u ms after it", p.x0, p.y0, p.x, p.y, k, ok ? "sent" : "not sent",
           nowMs() - p.at);
  padLog(m);
}
void *padThread(void *) {
  static const u8 kDown[8] = { 0, 1, 0, 0, 0, 0, 0, 0 }, kUp[8] = { 0, 0, 0, 0, 0, 0, 0, 0 };
  for (;;) {
    usleep(g_padT.on ? 4000 : g_padOn ? 20000 : 500000);
    if (g_padPieceOn)
      padPieceSend();
    u32 w = g_padWant;
    if (!w || nowMs() - w < kPadWaitMs)
      continue;
    if (!__sync_bool_compare_and_swap(&g_padWant, w, 0u))
      continue;  // the knob was used just now, or the touch goes on
    bool ok = cpHomeSend(0xCD3, kDown, sizeof kDown);
    usleep(50000);
    ok = cpHomeSend(0xCD3, kUp, sizeof kUp) && ok;
    padLog(ok ? "a tap: the knob's press sent" : "a tap: the knob's press not sent");
  }
  return 0;
}
// worker, every tick: the switch files about every 5 s
void padStep() {
  static u32 next;
  static bool said;
  u32 now = nowMs();
  if (g_listenOnly || (said && (int)(now - next) < 0))
    return;
  next = now + 5000;
  bool on = optOff("pad_try"), tap = on && !optOff("pad_tap_off");  // optOff: the file is there
  if ((!said && on) || on != g_padOn || tap != g_padTap)
    padLog(!on ? "off" : tap ? "on, a tap selects" : "on");
  said = true;
  if (!tap)
    g_padWant = 0;
  g_padTap = tap;
  if (!on)
    g_padT.on = false;
  g_padOn = on;
  if (on && !g_padThread) {
    int t;
    g_padThread = pthread_create(&t, 0, padThread, 0) == 0;
  }
}
