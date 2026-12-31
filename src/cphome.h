// ---- CPA_own v2.4: the media list's row "CarPlay Home" (the second pluginApp in CarPlayMenu.xml, cpm.cpp onCpHome) ----
// Included by hud.h inside namespace hud (the process that is a MOST client). The menu asks (kCpHome); cpHomeWatch sees it within
// 0.1 s and opens CarPlay on its home screen:
//   1. AuxiliaryInput 24/70 fkt CCF (CarPlayUIRequest) as a Set with the string "maps:", as the HMI sends it for its own map button
//      (01, the characters, 00): CarPlay comes to the screen with its map;
//   2. CarPlay's screen size (24/70 fkt C1D, not 0) says that it is there: waited for, at most kCpWaitMs (v2.9: right after the iPhone
//      connected the map took 2.2 s, and a BACK sent before it was lost). It does not come when CarPlay is on the screen already: then
//      kCpThereMs are enough (the row's own page takes the screen first, so its C1D 0 is seen by then);
//   3. kCpBackMs later the BACK key as the HMI sends it (fkt CD3 ControllerInput: rotation, press, back, up, down, left, right, voice;
//      down, v3.0: held kCpHoldMs, then up): BACK held goes to the dashboard from any CarPlay screen (in the car 1.5 to 2 s;
//      over 5 s the BMW quick settings menu opens);
//   4. v2.9: kCpLeftMs later the controller tilted to the left once: the focus leaves the map, whose bright frame it was. Not when the
//      controller was used meanwhile or CarPlay left the screen.
// In a thread of its own. v2.9: pressed again while it runs: it starts over (the row's page has taken CarPlay's screen once more; until
// v2.8 the second press was dropped and that page stayed). Without 24/70 in the MOST registry nothing is sent.
#ifndef HUD_CPHOME
#define HUD_CPHOME "/dev/shmem/carplaymenu-cphome"
#endif
const char *const kCpHome = HUD_CPHOME;
// v3.0: values measured in a car: BACK 50 ms after the screen; held 1000 ms (500 is a short BACK); the tilt
// 700 ms after it (400 was lost)
const u32 kCpWaitMs = 4000, kCpThereMs = 700, kCpBackMs = 50, kCpHoldMs = 1000, kCpKeyMs = 150, kCpLeftMs = 700;
volatile u16 g_cpDev;             // 24/70's node (the registry)
volatile u32 g_cpBusy, g_cpWant;  // a thread runs; pressed and not begun yet
volatile u32 g_cpRunMs;           // when the last one began (0: none yet)
volatile int g_cpOn = -1;         // CarPlay on the screen (the last C1D; -1: none seen yet)
volatile u32 g_cpOnN, g_cpHand;   // C1D not 0 seen; the HMI's own ControllerInput messages seen
void cpHomeSeen(u16 src, u16 fkt, const u8 *d, u32 n) {  // a 24/70 message (the MOST reader's thread)
  if (src == g_cpDev && fkt == 0xC1D && n >= 4) {
    bool on = d[0] | d[1] | d[2] | d[3];
    g_cpOn = on;
    if (on)
      __sync_fetch_and_add(&g_cpOnN, 1);
  } else if (fkt == 0xCD3 && src != g_self)
    __sync_fetch_and_add(&g_cpHand, 1);
}
bool cpHomeSend(u16 fkt, const u8 *d, u32 n) {
  u16 dev = g_cpDev;
  return dev && send(dev, 0x24, 0x70, fkt, 0, d, n, g_tx);
}
bool cpHomeNap(u32 ms) {  // false: pressed again meanwhile
  u32 t0 = nowMs();
  while (nowMs() - t0 < ms) {
    if (g_cpWant)
      return false;
    usleep(5000);
  }
  return !g_cpWant;
}
bool cpHomeKey(int at, u32 ms) {  // one key of ControllerInput: pressed, let go ms later (at once when the row is pressed again)
  u8 k[8] = { 0, 0, 0, 0, 0, 0, 0, 0 };
  k[at] = 1;
  bool ok = cpHomeSend(0xCD3, k, sizeof k);
  cpHomeNap(ms);
  k[at] = 0;
  return cpHomeSend(0xCD3, k, sizeof k) && ok;
}
void cpHomeOnce() {
  static const u8 kMaps[7] = { 0x01, 'm', 'a', 'p', 's', ':', 0 };
  u32 t0 = nowMs(), on = g_cpOnN, hand = g_cpHand, took = 0;
  g_cpRunMs = t0 ? t0 : 1;
  const char *how = "24/70 not there or not reached: nothing done";
  if (cpHomeSend(0xCCF, kMaps, sizeof kMaps)) {
    while (!g_cpWant && g_cpOnN == on && nowMs() - t0 < (g_cpOn == 1 ? kCpThereMs : kCpWaitMs))
      usleep(5000);
    took = nowMs() - t0;
    bool seen = g_cpOnN != on;
    if (g_cpWant || !cpHomeNap(kCpBackMs))
      how = "pressed again: from the start";
    else if (!cpHomeKey(2, kCpHoldMs))
      how = "BACK not sent";
    else if (!cpHomeNap(kCpLeftMs))
      how = "BACK, then pressed again: from the start";
    else if (!g_cpOn || g_cpHand != hand)
      how = !g_cpOn ? "BACK; CarPlay left the screen: no tilt to the left" : "BACK; the controller was used: no tilt to the left";
    else
      how = !cpHomeKey(5, kCpKeyMs) ? "BACK; the tilt to the left not sent" : seen ? "BACK and left, CarPlay's screen seen" : "BACK and left, CarPlay's screen not seen";
  }
  char m[200];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v3.0 CarPlay Home (24/70 at %04x): waited %u ms for the screen, BACK after %u ms held %u ms, left %u ms: %s",
           g_cpDev, took, kCpBackMs, kCpHoldMs, kCpLeftMs, how);
  logT(m);
}
void *cpHomeThread(void *) {
  do {
    while (__sync_lock_test_and_set(&g_cpWant, 0))
      cpHomeOnce();
    __sync_lock_release(&g_cpBusy);
  } while (g_cpWant && !__sync_lock_test_and_set(&g_cpBusy, 1));  // pressed between the two lines above
  return 0;
}
void cpHomeStart() {
  g_cpWant = 1;
  __sync_synchronize();
  if (__sync_lock_test_and_set(&g_cpBusy, 1))
    return;  // the one that runs begins again
  int t;
  if (pthread_create(&t, 0, cpHomeThread, 0) != 0) {
    g_cpWant = 0;
    __sync_lock_release(&g_cpBusy);
  }
}
// A request left from before this connection is dropped (the row pressed without an iPhone)
void cpHomeStep() {
  static bool looked;
  bool first = !looked;
  looked = true;
  int fd = open(kCpHome, 0);
  if (fd < 0)
    return;
  close(fd);
  unlink(kCpHome);
  if (!first)
    cpHomeStart();
}
// looks for a request every kCpLookMs, in a thread of its own: the worker looked once a tick only (0.15 to 1 s, longer while it draws)
const u32 kCpLookMs = 100;
void *cpHomeWatch(void *) {
  for (;;) {
    usleep(kCpLookMs * 1000);
    if (g_registered && g_host)
      cpHomeStep();
  }
  return 0;
}
