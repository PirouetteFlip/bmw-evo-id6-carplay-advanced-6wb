// ---- CPA_own v2.4: the media list's row "CarPlay Home" (the second pluginApp in CarPlayMenu.xml, cpm.cpp onCpHome) ----
// Included by hud.h inside namespace hud (the process that is a MOST client). The menu writes kCpHome; the HUD's worker sees it within
// a tick and opens CarPlay on its home screen:
//   1. AuxiliaryInput 24/70 fkt CCF (CarPlayUIRequest) as a Set with the string "maps:", as the HMI sends it for its own map button
//      (01, the characters, 00): CarPlay comes to the screen with its map;
//   2. CarPlay's screen size (24/70 fkt C1D, not 0) says that it is there: waited for, at most 1.5 s (it does not come when CarPlay was on
//      the screen already);
//   3. the BACK key as the HMI sends it (fkt CD3 ControllerInput, down and 0.15 s later up): BACK of CarPlay's map is its home screen.
// In a thread of its own; one at a time. Without 24/70 in the MOST registry nothing is sent.
#ifndef HUD_CPHOME
#define HUD_CPHOME "/dev/shmem/carplaymenu-cphome"
#endif
const char *const kCpHome = HUD_CPHOME;
volatile u16 g_cpDev;               // 24/70's node (the registry)
volatile u32 g_cpBusy, g_cpScreen;  // a request runs; CarPlay's screen size seen since it began
void cpHomeSeen(u16 src, u16 fkt, const u8 *d, u32 n) {  // a 24/70 message (the MOST reader's thread)
  if (g_cpBusy && src == g_cpDev && fkt == 0xC1D && n >= 4 && (d[0] | d[1] | d[2] | d[3]))
    g_cpScreen = 1;
}
bool cpHomeSend(u16 fkt, const u8 *d, u32 n) {
  u16 dev = g_cpDev;
  return dev && send(dev, 0x24, 0x70, fkt, 0, d, n, g_tx);
}
void *cpHomeThread(void *) {
  static const u8 kMaps[7] = { 0x01, 'm', 'a', 'p', 's', ':', 0 };
  static const u8 kDown[8] = { 0, 0, 1, 0, 0, 0, 0, 0 }, kUp[8] = { 0, 0, 0, 0, 0, 0, 0, 0 };
  u32 t0 = nowMs();
  bool ok = cpHomeSend(0xCCF, kMaps, sizeof kMaps);
  while (ok && !g_cpScreen && nowMs() - t0 < 1500)
    usleep(5000);
  u32 took = nowMs() - t0;
  if (ok) {
    ok = cpHomeSend(0xCD3, kDown, sizeof kDown);
    usleep(150000);
    ok = cpHomeSend(0xCD3, kUp, sizeof kUp) && ok;
  }
  char m[160];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.4 CarPlay Home: %s (24/70 at %04x), CarPlay's screen %s %u ms", ok ? "sent" : "not sent", g_cpDev,
           g_cpScreen ? "after" : "not seen in", took);
  logT(m);
  usleep(500000);
  g_cpBusy = 0;
  return 0;
}
// worker, every tick. A request left from before this connection is dropped (the row pressed without an iPhone)
void cpHomeStep() {
  static bool looked;
  bool first = !looked;
  looked = true;
  int fd = open(kCpHome, 0);
  if (fd < 0)
    return;
  close(fd);
  unlink(kCpHome);
  if (first || g_cpBusy)
    return;
  g_cpScreen = 0;
  g_cpBusy = 1;
  int t;
  if (pthread_create(&t, 0, cpHomeThread, 0) != 0)
    g_cpBusy = 0;
}
