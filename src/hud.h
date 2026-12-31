// hud.h — "Add route guidance to HUD": CarPlay's next maneuver on the HUD / cluster, over MOST.
//
// A plugin thread (inside HmiMain3D) becomes a client of its own of the head unit's MOST service (DSI MOSTSubSystem.DSYSMOSTServer 4.5,
// the same one the HMI uses) and draws on the cluster's HUDTerminal (FBlock 0x82, instance 0), as the factory navigation does:
//   * where it comes from: the guidance the iPhone sends to CarPlay, decoded by librghook.so in mm-ipod into
//     /dev/shmem/carplaymenu-routeguidance (src/rghook.c; in RAM since 1.4.4, before on the disk as /var/iap/pps/routeguidance);
//   * protocol, DSI client and cluster layout: found by the NBT-AAD project (github.com/Sq00ky/Supra-iDrive6-Android-Auto, milestone-7
//     src/most, src/cluster/hudterm.hpp, hud6wa_profile.hpp), verified by them on an F20 ("6WA" cluster); the code here is ours.
//     Every call is a StartResultAck method (op 6) to the owner of 0x82/00 in the registry; the cluster answers ResultAck (op 0xD).
//     6WA instances: 1 frame, 2 street, 3 distance, 4 unit (texts), 5 and 6 the picture, double-buffered (SwitchVisibility).
//     The navigation creates the instances, so they differ per cluster: the BMW F-series multifunction cluster ("6WB") has 0x17 the
//     area, 0x1A/0x1B/0x1C the texts and 0x1F/0x20 a perspective plane of 221 x 158 (JayJay3071/nbt-android-auto, docs/
//     CLUSTER-HUDTERMINAL.md, verified there on an old NBT). Which one this car has is asked with ImageGetSize (detectLayout).
//   * set-up (initTerminal), the way the cluster firmware and the navigation's own set-up show it (MINIHU docs/HUD_TERMINAL_REFERENCES.md
//     "The whole picture", docs/CLUSTER_FIRMWARE.md): the cluster gives out the handles when the navigation creates its instances by
//     name (200 CreateInstance) and puts them into frames (22B FrameAddItem). Their answers pass this client too: hudhandles.h reads
//     the roles from them, per terminal, and the map is kept in the settings folder (hud_handles, hud_handles_2) for the next start
//     and for the sender in mm-ipod. Then the picture buffer's size is asked (C04 ImageGetSize) and the picture box fitted to it.
//   * terminals: 82/00 is drawn on (the HUD on the MINI F54; "FB_HUD_Terminal_hud" in its firmware); 82/02 ("FB_HUD_Terminal_kombi",
//     on clusters with a navigation area of their own, and a windscreen HUD's on some BMWs) gets a copy of every drawing call, with its
//     own handles, once the navigation was seen setting it up. The switch file hud_inst decides instead (see chooseBox).
//   * the BMW navigation has priority: while another client sends commands to 0x82, nothing is drawn (and the picture is redrawn later).
// Cars with an Ethernet KOMBI (G-series, J29) get the same guidance over SOME/IP from librghook-kombi.so in mm-ipod (src/rgkombi.cpp,
// kombi.h), which the installer chose; the installer's cluster file says whether this plugin draws on MOST too (kombiOnly below).
// Layout of libsys_dsi_colibry.gpp.so.8 (the variant the HMI loads) checked on 006_017_006: CDSIClient with the channel at +0x130, the
// socket at +0x138, the fd at +0x140 (0x14c bytes); the CDSIIStream given to the callback has the id at +0x48, the data at +0x10 and the
// size at +0x08; the data callback is vtable slot 7 (+0x1c), attached 3 and detached 4.
#pragma once

extern "C" {
void *dlopen(const char *, int);
void *dlsym(void *, const char *);
int pthread_create(int *, const void *, void *(*)(void *), void *);
int usleep(unsigned);
int sched_yield(void);
void *calloc(__SIZE_TYPE__, __SIZE_TYPE__);
struct hud_timespec {
  long sec;
  long nsec;
};
int clock_gettime(int, struct hud_timespec *);
}
#include "hudhandles.h"

// the switch files (the tests point this at a folder of their own)
#ifndef HUD_SWITCHES
#define HUD_SWITCHES "/var/opt/hmi/data/rw/carplaymenu/"
#endif
namespace hud {

typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned u32;
typedef short s16;

void (*g_log)(const char *) = 0;
// Switch debug_log (the library's cached check): the per-event lines (every HUDTerminal message, every maneuver and fill step) only
// with it; none = off. Without it the log keeps start-up, errors (the cluster's op f / op 9 answers) and the rare state changes.
bool (*g_debug)() = 0;
// v1.8.03: the song now playing (rghook.c rg_song: title, artist, its change count; 1 = one known), set by rghud.cpp in mm-ipod;
// none in the HMI (no songs there)
int (*g_song)(char *, char *, unsigned, unsigned *) = 0;
// Menu "HUD debug log" (switch file hud_debug, checked by the worker every 5 s): the HUD's own debug lines without debug_log
volatile int g_hudDebug;
bool verbose() {
  return g_hudDebug || (g_debug && g_debug());
}
#ifndef HUD_PPS
#define HUD_PPS "/dev/shmem/carplaymenu-routeguidance"
#endif
const char *const kPps = HUD_PPS;  // librghook's file (tests: -DHUD_PPS)

// ---- DSI client of the MOST service ------------------------------------------------------------------------------------------------
typedef void (*FnConnCtor)(void *);
typedef int (*FnConnAdd)(void *, void *);
typedef void (*FnConnStart)(void *);
typedef void (*FnCliCtor)(void *, const char *, const char *, int, int);
typedef void (*FnSetNotif)(void *, unsigned);
typedef void (*FnStreamCtor)(void *, void *, void *, int, unsigned, unsigned, unsigned, const void *, const void *, int);
typedef void (*FnStreamWrite)(void *, const void *, unsigned);
typedef int (*FnStreamSend)(void *, int);
typedef void (*FnStreamDtor)(void *);
struct {
  FnConnCtor connCtor;
  FnConnAdd connAdd;
  FnConnStart connStart;
  FnCliCtor cliCtor;
  FnSetNotif setNotif;
  FnStreamCtor streamCtor;
  FnStreamWrite streamWrite;
  FnStreamSend streamSend;
  FnStreamDtor streamDtor;
  void *vtable;
} S;

enum : u32 {
  kReqRegisterClient = 0xF,
  kReqProcessMessage = 0x2,
  kInfoClientResponse = 0x80000000u,
  kInfoMessage = 0x80000001u,
  kAttrCommState = 0xC0000000u,
  kAttrRegistry = 0xC0000001u
};
// what the HMI's MOST client subscribes to (without it the server sends no messages)
const u32 kSubs[] = { 0xC0000002u, 0xC0000003u, kAttrRegistry, kInfoMessage, 0x80000002u,
                      0x80000003u, 0x80000004u, 0x80000005u,   0x80000006u,  0x80000007u };
enum {
  kFBlock = 0x82,
  kOpStartResultAck = 6,
  kOpResultAck = 0xD
};
enum {
  kAudioMaster = 0x20,
  kVolumeActual = 0x200,
  kOpIncrement = 3,
  kOpDecrement = 4
};

void *g_conn;
char *g_cli;
volatile int g_attached, g_registered, g_lock;
volatile u32 g_client;
volatile u16 g_self, g_host, g_amHost;    // g_host: the terminal drawn on; g_amHost: owner of AudioMaster 20/00 ("Media gestures")
volatile u16 g_hostOf[2];                 // HUDTerminal 82/00 and 82/02 in the MOST registry (0: not there)
volatile u32 g_navMs, g_answers, g_sent;  // last command of another client to 0x82 (BMW navigation), answers from the cluster
// v1.6 (bugfinderx 1.5.9, the picture line only): final answers (ResultAck, ErrorAck, Error) per terminal (slot 0 = 82/00, 1 = 82/02),
// and the calls that went to each, for the "picture" log line. No waiting for them (1.5.9's pacing was left out: CPA_own 2026-12-03).
volatile u32 g_pAns[2];
u32 g_picCalls[2], g_picBytes, g_picPolys;
// The terminals (slot 0 = 82/00, slot 1 = 82/02): g_inst is drawn on, the other one gets copies (g_mirror) once the navigation set
// it up or hud_inst asks for it. hud_inst fixes both (g_instFixed).
u8 g_inst;
volatile int g_mirror, g_instFixed, g_mirrorFixed;
inline u8 instOf(int slot) {
  return (u8)(slot ? 2 : 0);
}
inline int slotOf(u8 inst) {
  return inst == 2 ? 1 : inst == 0 ? 0 : -1;
}
void readTextEnc();
void textRefused(u32 now);  // a SetText refused (setText's coding fallback, 1.3.9)
bool g_streetDesc = true;  // 1.3.11: the street line falls back to the maneuver description (switch hud_street "road": off)
void readBox2();                            // hud_box_2 (1.3.9)
void readLineWidths();                      // hud_linewidth, hud_linewidth_2, hud_box_1 (1.4.7)
bool wordIs(const char *b, const char *w);  // a word at the start of a switch file
void mirrorAnswer(u16 h, u16 w, u16 ht);    // an ImageGetSize answer from the terminal the copies go to (1.3.9)
void artAnswer(bool ok);                     // v1.3: an AddPolygon answer while the new pictures are drawn
void redrawSoon();
// the layout probe (detectLayout): ImageGetSize answered for handle 5 (the 6WA picture) / 0x1F (the 6WB plane); the BMW navigation
// seen drawing on a 6WB handle (0x18..0x35). g_plane1f (1.3.8): 0x1F answered the 6WB plane's own 221 x 158; g_w1f / g_h1f its size
volatile int g_size5, g_size1f, g_seen6wb, g_plane1f;
volatile u16 g_w1f, g_h1f;
// 1.3.2: the layout was guessed (6WA: no size question answered), asked again (layoutRetry), and the cluster's answers to the
// picture calls (AddPolygon, RemoveAll, SwitchVisibility: only ever on the picture buffers) on the terminal drawn on (refusedSwitch)
volatile int g_layoutGuess;
volatile u32 g_picTaken, g_picRefused;
volatile u32 g_bmZ, g_bmOn, g_bmAck, g_bmErr, g_bmErrCode, g_bmErrFkt, g_bmStop;  // v1.9.12 Test: bitmap (bmThread)
volatile bool g_bgOn, g_bgDirty, g_bgFrameOk;  // v1.9.16: the HUD bitmap guidance (hudbg.h)
// v2.3 (issue #13): the HUD's answers for the sizes of cells 44 / 45 (0 none), whether our picture is scaled to them, and the
// HUD's own distance and unit emptied since
volatile u16 g_bgCellW[3], g_bgCellH[3];  // v2.4: [2] cell 39's
volatile bool g_bgBig, g_bgDistBlank;
volatile bool g_bgWa;  // v2.6: the bitmap guidance is the 6WA's (hudwa.h)
bool g_optWa = true;   // v2.6: Setup > 6WA cluster + HUD: the colour bitmap (unless the switch file hud_6wa_arrows)
// v3.0: the 6WB and 6WA pages' "Show on the HUD" / "Show on the cluster" (switch files hud_side_off / cluster_side_off, read when the
// terminals are chosen); g_noSides: libcpprobe's clear, which clears both
volatile bool g_optNoHud, g_optNoClus, g_noSides;
volatile bool g_optNightOrange;  // v3.0: a 6WA's HUD at night: orange (hud_night_orange), else white as by day
bool optOff(const char *name);
bool sideOff(u8 inst);  // hudwa.h: nothing of ours goes to this terminal now
volatile int g_optGear;  // v3.0: Setup > 6WB cluster + HUD > Gear on the HUD: 0 off, 1 gear and driving mode, 2 with S / M
volatile bool g_gearRedo;  // v3.0: the gear's cell to be drawn and shown again
volatile u16 g_gearCellW, g_gearCellH;  // v3.0: the size of cell 40
bool waSkips(u16 fkt, const u8 *d, u32 n);
void measureBox();
bool askSize(u16 h);
void waSized(u16 h, u16 w, u16 ht);
volatile int g_bgExt;  // v2.4: the extended bitmap in use (hudbgx.h): 0 no, 1 for cells of 184 x 89, 2 for 286 x 115
bool bgBigHidesDist();
bool g_hudBarOff, g_hudBarLent;  // v2.5: the HUD's distance bar (cell 53) hidden by us; shown for the running camera warning (hudBarStep)
void hudBarStep();
volatile u32 g_c05Ack, g_c05Err, g_c05ErrCode, g_c05ErrInfo;  // v1.9.17: the answers to C05 (ImageAddBitmap) alone, for the bitmap guidance
void bgHide(bool frame);
bool milesOn();  // v3.0
bool bgNoDistText();
bool bgArriving();  // v1.9.18: the HUD's arrival screen (hudbg.h)
const char *calText();  // v2.0 (hudbg.h)
void calLook();  // v2.1 (hudbg.h): also without the bitmap
bool calOn();
extern volatile int g_calDay;
void bgTripEnd();
// the picture buffer's size (measureBox): the handle asked, its answer (w, h) and the answers / refusals counted; g_askErr41 the
// refusals with code 41 (1.5.2); g_askTx the transmission type field of the answer (the DSI message's first word)
volatile u16 g_askH, g_askW, g_askHt;
volatile int g_askOk, g_askErr, g_askErr41;
volatile u32 g_askTx;
// 1.5.2 (st1ng issue #41: MINI F56, NBT Evo ID6 HMI ID5_2111-540-2142A Build 28, factory digital cluster, no windscreen HUD,
// HUDTerminal 82/00 at 0101): the DSI transmission type of our HUDTerminal calls (the word after the client id in send). Every car so
// far took 0. That F56 refused every call sent with 0 with ErrorAck code 41 (the MOST error code "not available": a hud-probe's 128
// ImageGetSize questions, "fkt c04 op 9 len 3: 00 05 41"), and nothing showed; with 4 for every call (the reporter's research build)
// the CarPlay maneuvers and distances showed on its cluster (photos). 4 is the BMW navigation's own type (nbt-android-auto saw it on
// a 6WB, where 0 works too; a MINI F60 with the same cluster got code 41 for every HUDTerminal call of NBT-AAD's 6WA driver, the
// size question "00 05 41" included: Sq00ky/Supra-iDrive6-Android-Auto issue #176). So:
//   * switch hud_tx "0" or "4" fixes it for every HUDTerminal call (the copies and the test channel too); "auto" or no file: automatic;
//   * automatic: 0 at the start (or the 4 kept in hud_tx_found). The terminal drawn on refusing the size question with code 41
//     (measureBox asks again with the other type) or 3 calls of ours with code 41 while taking none (txRule) -> the other type, at
//     most twice a session (0 -> 4 -> 0). Only code 41 counts: the F54 refuses the 6WB size form with 05, a wrong handle is no reason;
//   * a ResultAck to a call of ours (not ImageGetSize, which detectLayout also asks with both types) proves the type in use: a proven 4
//     is kept in hud_tx_found for the next start, for mm-ipod's sender and for libcpprobe's clear; a proven 0 removes the file.
//   * AudioMaster (the volume gesture) keeps 0.
//   * 1.5.3 (ghackt/Carplay-advanced-installer issue #45, MINI F56 with the factory HUD, HMI ID5_2103-520-2051A Build 37, HUD-only:
//     nothing in the HUD with 1.5.2): the rules above need the terminal to answer. A terminal that answers none of our calls with
//     0, neither taking nor refusing one, while our calls are seen going out on MOST (they come back to every subscriber), never
//     switched. Now that silence, judged on the session's first picture (3 s after it, with its summary line), is tried with 4 once
//     (txSilence). Never from 4: the F56 of issue #41 drew with 4 and answered nothing. A terminal that answers 0 (the F54, every
//     BMW so far) is never touched, nor one whose answers do not reach us at all (no echo either: no proof the calls went out).
volatile u32 g_tx;               // the transmission type of our HUDTerminal calls
volatile int g_txFixed;          // hud_tx decided: never switched
volatile u32 g_txSwitches;       // automatic switches this session
volatile u32 g_tx41, g_txTaken;  // our calls (not C04) on the terminal drawn on, with g_tx: refused with code 41, answered
volatile u32 g_txOther;          // ... refused with another code (1.5.3: any answer counts against silence)
volatile u32 g_echoes;           // our own calls seen coming back on MOST (1.5.3: proof that they went out)
bool g_heard0;                   // 1.5.3: the size question with 0 was answered or refused (measureBox): the terminal answers 0
volatile u32 g_txKept;           // the hud_tx_found the start read (4), else 0
volatile u32 g_txAside;          // a test channel batch with another type (its answers are not counted for 10 s)
bool g_txSaved;                  // the proven type was kept (or the kept file removed) for this type
// the error code of a refusal: ErrorAck (op 9) [handle u16][code][info] ("00 05 41"); Error (op f), or a short ErrorAck, [code][info]
u8 errCode(u8 op, const u8 *d, u32 n) {
  return op == 9 && n >= 3 ? d[2] : n ? d[0] : 0;
}
const u8 kErrNotAvailable = 0x41;
bool txAuto() {  // the type may still switch by itself
  return !g_txFixed && g_txSwitches < 2;
}
// refusals with code 41 that the type may explain: the layout checks (refusedSwitch, planeRefused) wait for txRule, which runs
// first in the worker
bool txSuspect() {
  return txAuto() && g_tx41 && !g_txTaken;
}
// the handles learnt from the navigation's set-up, per terminal (hudhandles.h): g_learnt[slot] is a complete map not yet used
hudh::Learner g_learn[2];
hudh::Map g_learntMap[2];
volatile int g_learnt[2];
// day / night (effect colour): -1 not seen, 0 day, 1 night. From the HMI's CarPlay night mode on MOST (AuxiliaryInput 24/70
// CarPlaySetNightMode, CD7), as it passes; Vehicle 05/00 DayNight_ChangeOver (C31) is only logged (its values are not known).
volatile int g_night = -1;
volatile u32 g_dnLogged;
// v1.9 (the owner, 2026-12-10: the N not white at night): the HMI sends CarPlaySetNightMode once about 24-33 s after the boot and then
// only on a change (every menu log of 2026-12-08/09); mm-ipod's client listens from CarPlay's start (about 30 s) and often missed it
// (2026-12-09 18:40: night -1 from 30 s to 640 s, in the dark: day colours, an orange N). The menu's listener (from the boot) writes
// the last value to kNightFile; the worker in mm-ipod takes it until it sees one of its own (nightStep).
#ifndef HUD_NIGHT
#define HUD_NIGHT "/dev/shmem/carplaymenu-night"
#endif
const char *const kNightFile = HUD_NIGHT;
volatile bool g_nightOwn;  // a CarPlaySetNightMode seen by this process
void nightWrite(int n) {  // "night1\n" / "night0\n", in place (/dev/shmem takes no rename)
#if defined(O_CREAT)
  int fd = open(kNightFile, O_WRONLY | O_CREAT | O_TRUNC, 0666);
#elif defined(__arm__)
  int fd = open(kNightFile, 0x301 /* QNX: O_WRONLY | O_CREAT | O_TRUNC */, 0666);
#else
  int fd = open(kNightFile, 0x241 /* the tests' host (Linux) */, 0666);
#endif
  if (fd < 0)
    return;
  char b[8] = {'n', 'i', 'g', 'h', 't', (char)(n ? '1' : '0'), '\n', 0};
  long w = write(fd, b, 7);
  (void)w;
  close(fd);
}
int nightRead() {  // -1 none (or not whole)
  int fd = open(kNightFile, 0);
  if (fd < 0)
    return -1;
  char b[8];
  long n = read(fd, b, sizeof b);
  close(fd);
  if (n != 7 || b[0] != 'n' || b[1] != 'i' || b[2] != 'g' || b[3] != 'h' || b[4] != 't' || b[6] != '\n' ||
      (b[5] != '0' && b[5] != '1'))  // (no memcmp in the plugin's own libc stubs)
    return -1;
  return b[5] - '0';
}

#ifdef HUD_FAKE_CLOCK
u32 g_fakeMs = 1000;  // tests: the clock is set by hand
u32 nowMs() {
  return g_fakeMs;
}
#else
u32 nowMs() {
  hud_timespec t;
  clock_gettime(2 /* CLOCK_MONOTONIC */, &t);
  return (u32)(t.sec * 1000 + t.nsec / 1000000);
}
#endif
// CPA_own v1.5: the car's clock. The head unit's own clock runs in UTC (usb.sh's file names came out 9 hours early in Korea), while
// the cluster sends the time it shows (e0/xx fkt 515 op c, "00 00 05 hh mm ss dd ?? MM yyyy": 23:35:34 there while c17 said
// 14:35:33 UTC). Its difference to UTC, in quarter hours, goes to kCarTzFile as a POSIX TZ ("CAR-9" = UTC+9) for usb.sh's `date`.
#ifndef HUD_CAR_TZ
#define HUD_CAR_TZ "/dev/shmem/carplaymenu-tz"
#endif
volatile int g_carTzMin = 0x7fffffff;  // the offset written last (minutes east of UTC)
__attribute__((noinline)) u32 sod86400(u32 v) {  // v % 86400 (a constant: no division helper)
  return v % 86400u;
}
__attribute__((noinline)) u32 div900(u32 v) {
  return v / 900u;
}
void carClock(const u8 *a, u32 n) {
  if (n < 9 || a[2] != 5)
    return;
  u32 hh = a[3], mm = a[4], ss = a[5];
  if (hh > 23 || mm > 59 || ss > 59)
    return;
  hud_timespec t;
  if (clock_gettime(0 /* CLOCK_REALTIME */, &t) != 0 || t.sec < 1500000000L)
    return;
  u32 utc = sod86400((u32)t.sec), loc = (hh * 60 + mm) * 60 + ss;
  int d = (int)sod86400(loc + 86400u - utc);  // 0..86399
  if (d > 43200)
    d -= 86400;
  int q = d >= 0 ? (int)div900((u32)d + 450) : -(int)div900((u32)-d + 450);  // quarter hours
  int m = q * 15;
  if (m == g_carTzMin || m < -720 || m > 840)
    return;
  g_carTzMin = m;
  u32 am = (u32)(m < 0 ? -m : m);
  char tz[24];
  int k = snprintf(tz, sizeof tz, "CAR%c%u", m > 0 ? '-' : '+', am / 60);
  if (am % 60 && k > 0)
    snprintf(tz + k, sizeof tz - k, ":%02u", am % 60);
  int fd = open(HUD_CAR_TZ, 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
  if (fd >= 0) {
    u32 tl = 0;
    while (tz[tl])
      tl++;
    tz[tl++] = '\n';  // v1.5 car test: without it ksh's read hit end of file, returned 1 and usb.sh never exported TZ
    long w = write(fd, tz, tl);
    tz[--tl] = 0;  // v1.6: the log line below shows it as a string again (v1.5 logged what followed the newline: control bytes)
    (void)w;
    close(fd);
  }
  if (g_log) {
    char b[160];
    snprintf(b, sizeof b, "CarPlayMenu: HUD: v1.5: the car's clock %02u:%02u:%02u is UTC%c%u:%02u (TZ %s in %s, for usb.sh)", hh, mm, ss,
             m < 0 ? '-' : '+', am / 60, am % 60, tz, HUD_CAR_TZ);
    g_log(b);
  }
}
// v0.7: every line of the HUD gets the time since the head unit started (seconds.milliseconds) in front
void logT(const char *s) {
  if (!g_log)
    return;
#ifdef HUD_FAKE_CLOCK
  g_log(s);  // tests: the lines as before
#else
  char m[1400];  // v1.1: a whole polygon's bytes fit
  u32 t = nowMs();
  snprintf(m, sizeof m, "%u.%03u %s", t / 1000, t % 1000, s);
  g_log(m);
#endif
}
// sleeps instead of spinning: with QNX's fixed priorities a sched_yield() loop may never let the lock's owner run
void lock() {
  while (__sync_lock_test_and_set(&g_lock, 1))
    usleep(1000);
}
void unlock() {
  __sync_lock_release(&g_lock);
}
void logf1(const char *fmt, u32 a, u32 b = 0, u32 c = 0) {
  char m[160];
  snprintf(m, sizeof m, fmt, a, b, c);
  if (g_log)
    logT(m);
}

// request buffer: little-endian integers aligned from the start of the payload (DSI stream)
struct Buf {
  u8 b[1280];  // v1.6.04: 512 held a polygon of about 118 corners; the pixel test's 240-corner circle needs about 1000 bytes
  u32 n;
  Buf() : n(0) {
  }
  void align(u32 a) {
    while (n % a && n < sizeof b)
      b[n++] = 0;
  }
  void u8_(u8 v) {
    if (n < sizeof b)
      b[n++] = v;
  }
  void u16_(u16 v) {
    align(2);
    u8_((u8)v);
    u8_((u8)(v >> 8));
  }
  void u32_(u32 v) {
    align(4);
    for (int i = 0; i < 4; i++)
      u8_((u8)(v >> (8 * i)));
  }
  void bytes(const u8 *p, u32 k) {
    for (u32 i = 0; i < k; i++)
      u8_(p[i]);
  }
};

// only with the client connected; serialised by g_lock. v1.9.12: the bytes as they are (request: a Buf; sendHuge: its own)
bool requestRaw(u32 id, const u8 *b, u32 n) {
  if (!g_cli || !g_attached)
    return false;
  unsigned long long st[(0x400) / 8];
  memset(st, 0, sizeof st);
  S.streamCtor(st, g_cli + 0x130, g_cli + 0x138, *(int *)(g_cli + 0x140), 0x100, 7, id, g_cli + 0x110, g_cli + 0x118, 0);
  if (n)
    S.streamWrite(st, b, n);
  int rc = S.streamSend(st, -1);
  S.streamDtor(st);
  return rc >= 0;
}
bool request(u32 id, const Buf &p) {
  return requestRaw(id, p.b, p.n);
}

volatile bool g_listenOnly;  // learnSetup (1.4.9): the HUD-only menu's client only listens, it sends nothing
void onAttached(void *) {
  g_attached = 1;
  g_registered = 0;
  Buf p;
  const char *nm = g_listenOnly ? "CarPlayHudSetup" : "CarPlayHud";
  u32 k = 0;
  while (nm[k])
    k++;
  p.u32_(k + 1);
  p.bytes((const u8 *)nm, k + 1);
  p.align(4);
  lock();
  request(kReqRegisterClient, p);
  for (u32 s : kSubs)
    S.setNotif(g_cli, s);
  unlock();
  if (g_log)
    logT("CarPlayMenu: HUD: attached to MOSTSubSystem.DSYSMOSTServer, registering");
}
void onDetached(void *) {
  g_attached = 0;
  g_registered = 0;
  if (g_log)
    logT("CarPlayMenu: HUD: detached from the MOST service");
}

u32 rd32(const u8 *p) {
  return p[0] | p[1] << 8 | p[2] << 16 | (u32)p[3] << 24;
}
u16 rd16(const u8 *p) {
  return (u16)(p[0] | p[1] << 8);
}

// Our calls come back to every subscriber with the head unit's node address as the source (0x2000, not our client's): a call
// equal (function and payload) to one of the last ones we sent is ours, not the BMW navigation (like NBT-AAD's RecentCalls).
// 256 of them (1.3.2; 32 before): a 6WB picture sends every polygon twice (filled and outline), and copies to 82/02 double that,
// so one picture can be more than 32 calls, and a late echo of its first ones looked like another client drawing.
const u32 kRecent = 256;
struct Recent {
  u16 fkt;
  u32 n, h, t;
};
Recent g_recent[kRecent];
volatile u32 g_recentN;
u32 hashOf(const u8 *d, u32 n) {
  u32 h = 2166136261u;
  for (u32 i = 0; i < n; i++)
    h = (h ^ d[i]) * 16777619u;
  return h;
}
// v1.9.10 (MINI, shinjy0720's hud_mirror, car 2026-12-13): a busy cluster sends its copy of the answer to one of our texts to the
// BMW navigation (200d) up to 5 s later, so it looked like another client's text; our last 24 texts are kept 60 s for that
const u32 kTxtRec = 24;
Recent g_txtRec[kTxtRec];
volatile u32 g_txtRecN;
void noteSent(u16 fkt, const u8 *d, u32 n) {
  Recent &r = g_recent[g_recentN++ % kRecent];
  r.fkt = fkt;
  r.n = n;
  r.h = hashOf(d, n);
  r.t = nowMs();
  if (fkt == 0x210)
    g_txtRec[g_txtRecN++ % kTxtRec] = r;
}
bool ourText(const u8 *d, u32 n) {
  u32 h = hashOf(d, n), now = nowMs();
  for (u32 i = 0; i < kTxtRec; i++) {
    const Recent &r = g_txtRec[i];
    if (r.t && r.n == n && r.h == h && now - r.t < 60000)
      return true;
  }
  return false;
}
bool isOurs(u16 fkt, const u8 *d, u32 n) {
  u32 h = hashOf(d, n), now = nowMs();
  for (u32 i = 0; i < kRecent; i++) {
    const Recent &r = g_recent[i];
    if (r.t && r.fkt == fkt && r.n == n && r.h == h && now - r.t < 5000)
      return true;
  }
  return false;
}

// Debugging a cluster (F54 vs the 6WA profile): with debug_log, the first 300 HUDTerminal messages in both directions go to the log
// with their first data bytes (answers and errors to our calls, and the BMW navigation's own drawing commands when it guides).
// Without it only the cluster's errors to our calls (always) and, for 10 s after a test channel batch (g_probeMs), everything.
volatile u32 g_dbg, g_probeMs;
extern volatile u32 g_rtAt;  // v1.6.07 Test: bar range running (barRangeStep)
void rangeAnswer(u8 inst, u8 op, const u8 *d, u32 n);  // v1.6.07 (routeBar)
// v0.7..v1.2: with debug_log the detailed lines always (v1.2: hud_log_all, hud_log_after and hud_log_lines removed; the file's own
// cap is hud_log_mb in rghook.c); g_logAfterAt / kLogAfterMs still mark the camera window for the picture lines (camWindow).
volatile u32 g_otherN, g_logOther = 1;  // v0.9: hud_log_other 0 = no other FBlocks
volatile u32 g_logAfterAt, g_dbgStart;
const u32 kLogAfterMs = 120000, g_dbgMax = 100000;
struct Box2 {
  int x0, y0, x1, y1;
};
// CPA_own v1.5: the lanes are drawn only in the picture under the arrow (drawArt), cluster and HUD. The cluster's own lane row
// (Lane_Guiding, 0x23/0x24; v0.9 .. v1.5.02, hud_lane_row / hud_lane_h, the menu's "Lanes in cluster lane row") was taken out:
// it drifted from the picture's lanes with every change and read worse in the car. In git history (tag v1.4) if it is wanted again.
volatile u32 g_artBig;  // v1.2: hud_art_big (default 0)
volatile u32 g_pxOn = 1;  // v1.6: hud_px; v1.6.04: default 1 again (the pictures had gone into a 0 x 0 cell: kept handles); v1.6.02: default 0 (car, 2026-12-04: v1.6's pixel polygons, up to 94 corners, answered but not shown): the pictures at a terminal's own pixels where its sizes fit (mapFine)
// v1.3: hud_art 0 = the old pictures (else the new ones on every 6WB); g_artOff: the cluster or the HUD refused the new pictures this
// session (g_artRefused AddPolygon refusals against g_artTaken taken, counted within 3 s of a new picture's call), so the old ones
volatile u32 g_artSwitch = 1, g_artOff, g_artRefused, g_artTaken, g_artSentMs;
bool camWindow();
void dbgLine(const char *head, u16 fkt, u8 op, const u8 *d, u32 n, bool always = false) {
  if (g_dbg >= g_dbgMax || !g_log)
    return;
  if (!always && !(g_probeMs && nowMs() - g_probeMs < 10000) && !verbose())
    return;
  g_dbg++;
  g_dbgStart++;
  char m[1300];  // v1.1: all the bytes (was 64), up to the largest polygon
  int k = snprintf(m, sizeof m, "CarPlayMenu: HUD %s fkt %03x op %x len %u:", head, fkt, op, n);
  for (u32 i = 0; i < n && i < 400 && k < (int)sizeof m - 4; i++)
    k += snprintf(m + k, sizeof m - k, " %02x", d[i]);
  logT(m);
}
void dbgOut(u16 fkt, const u8 *d, u32 n, u8 inst = 0) {  // v0.7: which terminal it went to
  char h[16];
  snprintf(h, sizeof h, "out  82/%02x", inst);
  dbgLine(h, fkt, kOpStartResultAck, d, n);
}
void dbgMsg(const char *dir, u16 src, u16 dst, u16 fkt, u8 op, const u8 *p, u32 len, u8 inst = 0xff) {
  u32 dn = len >= 32 ? rd32(p + 28) : 0;
  if (32 + dn > len)
    dn = len > 32 ? len - 32 : 0;
  char h[72];
  u32 tx = rd32(p);  // 1.5.2: the message's transmission type, when not 0 (issue #41: whether an answer carries the request's)
  u32 vt = rd32(p + 4), vv = rd32(p + 8);  // 1.5.3: the variant tag / value when not the plain 2 / 0 (a send status: issue #45)
  int k;
  if (tx)
    k = snprintf(h, sizeof h, "%s %04x>%04x 82/%02x tx %u", dir, src, dst, inst, tx);  // v0.7: from which terminal
  else
    k = snprintf(h, sizeof h, "%s %04x>%04x 82/%02x", dir, src, dst, inst);
  if ((vt != 2 || vv) && k > 0 && k < (int)sizeof h)
    snprintf(h + k, sizeof h - k, " var %u/%u", vt, vv);
  dbgLine(h, fkt, op, p + 32, dn, dst == g_self && (op == 0xF || op == 9));  // ErrorAck / Error to our calls: always
}
// The BMW navigation guiding (1.3.2). It builds its pictures in bursts (RemoveAll, polygons, the buffer swap), and between them
// sends the distance text and bar. nbt-android-auto, on a 6WB: "single stray results made v2 yield wrongly", so it counts 4 in
// 3 s. Here a burst of 4 picture calls within 3 s starts the wait; while it waits, any drawing call of another client keeps it
// 5 s more. Until 1.3.2 one call of any kind started it, so a text, a visibility or the position marker that another client sends
// now and then (or keeps sending while the car moves) could keep the CarPlay picture away for good. The first 8 such calls are
// logged, each with what it did.
volatile u32 g_burstMs, g_burstN, g_foreignLogged;
// 1.4.5 (ghackt issue #5, G30 NBT Evo ID6: "navigation guidance doesn't return after a speed camera alert", and with both HUD effects
// on the alerts did not show at all): a drawing call of another client that does not start the wait above (a speed camera warning,
// drawn with a few calls on the navigation's handles, which are ours too) hid the CarPlay picture without the worker knowing, so it
// came back only with the next maneuver; and the blink's buffer switch and the fill's redraws painted over the warning. Now such a
// call while the CarPlay picture is up "covers" it: nothing of ours is sent (no effect, no distance) until the other client has been
// quiet kCoverMs, then the whole picture is drawn again. A client that never stops (more than kCoverMaxMs at a stretch: the stray
// senders 1.3.2 met) is ignored for the rest of the session, as before 1.4.5.
const u32 kCoverMs = 4000, kCoverMaxMs = 15000;
volatile u32 g_coverMs;  // the last such call (0: none)
// Personal build v0.3: the BMW navigation's speed camera warning counts the distance down on its distance bar (fkt 0x227 answers
// to another client, 500 m down in 50 m steps, 0 at the end) and writes its own distance and unit into the same two text handles as
// ours. While such answers keep coming (kBarHoldMs after the last, or until the bar says 0) our distance and unit texts wait, so the
// two do not take turns on the HUD; afterwards both are written again (g_barWas, g_lastNum / g_lastUnit forgotten by the worker).
// Personal build v0.4 (on v0.3): (1) the hold is g_barHoldMs, 10 s unless the switch file hud_bar_hold (3..60 seconds) says
// otherwise; (2) when the warning ends the log says how: the bar said 0, a new CarPlay maneuver came (the hold is then dropped at
// once, g_barEnd 2: a turn off the road with the camera does not leave the new maneuver waiting), or no answer came for the hold
// time; with the last value, the answers and the longest gap between two of them (what the hold time has to beat).
// Personal build v0.5 (on v0.4): the 10 s hold ended too early (home drive: 4 of 11 warnings ended by "no bar answer", while waiting
// at a light the bar says nothing for as long as the car stands, and the camera picture the navigation draws only once was then
// painted over). The default hold is now 300 s (hud_bar_hold 3..1800 s); a warning still ends at once on the bar's 0, a new CarPlay
// maneuver, or the end of the route (g_barEnd 3).
// Personal build v0.6 (on v0.5): the camera warning comes first. A new CarPlay maneuver during the warning (a turn just before
// the camera: commute log, bar 225, 200, turn, 150 .. 0 for the same camera) no longer ends the hold at once: the hold waits up to
// g_barTurnMs (60 s, switch hud_bar_turn 5..600 s) for the bar's next answer. If one comes it is the same camera and the hold stays;
// if none comes (the camera was left aside) the new maneuver is drawn. The wait for the bar is logged.
volatile u32 g_barTurnMs = 60000;
volatile u32 g_barTurnAt;  // when a new CarPlay maneuver was seen during the warning (0: none pending)
volatile u32 g_barHoldMs = 300000;
volatile u32 g_barMs;  // the last such answer with a value (0: none, or the bar said 0)
volatile bool g_barWas;
volatile u32 g_barLast, g_barCnt, g_barGap, g_barSince, g_barEnd;  // the warning's last value, answers, longest gap, start; end: 1 bar 0, 2 maneuver, 3 route over
inline bool barHold() {
  u32 b = g_barMs;
  return b && nowMs() - b < g_barHoldMs;
}
// v0.8: after the bar's 0 the BMW navigation goes on writing the HUD's texts for a few seconds (v0.7 log: 4-6 s), and the HUD
// showed nothing of what we drew right after the 0. Once its texts have been quiet for g_quietMs (switch hud_bar_quiet 1..30 s,
// default 3 s; at most g_quietMaxMs after the 0, hud_bar_quiet_max 5..120 s, default 20 s) the whole picture is drawn once more.
// Its texts: answers to 0x210 that come to us on a terminal without a call of ours waiting (g_txtPend: our 0x210 calls per terminal).
volatile u32 g_panelFixAt;  // v0.9: the HUD's panel hidden and shown again after a warning (v1.2: always; hud_panel_fix removed)
volatile u32 g_quietMs = 3000, g_quietMaxMs = 20000, g_navTextMs, g_quietFrom;
volatile int g_txtPend[2];
// v1.0: (1) after the bar's 0 nothing of ours is drawn until the navigation's texts have been quiet for g_quietMs (at most
// g_quietMaxMs): the "tail" (g_tailFrom: when the 0 came). v0.8/v0.9 drew at once and the HUD mixed both. During the hold and the
// tail every 0x210 answer is the navigation's (we send no texts then), and a text of ours unanswered for 2 s is no longer waited for.
// (2) g_barMoveM (hud_bar_move, 0 off, default 150 m): the car went that far by CarPlay's distance without a bar answer: the
// navigation dropped the warning without a 0 (the car left the camera's road); standing still keeps the hold. (3) the 6WB polygons
// filled only, no outlines (v1.2: always; hud_outline removed). (4) the navigation's position marker 0x25 hidden when our picture is
// drawn (NBT-AAD PR 179, F31 6WB; v1.2: always, hud_hide_marker removed).
volatile u32 g_tailFrom, g_txtSentMs[2], g_barMoveM = 150;
const u32 kBootFixMs = 120000, kBootFixWaitMs = 1500;  // v1.8.04: the BMW navigation's start-up on the terminals (onData, bootFixStep)
volatile u32 g_bootFixAt;
// v1.9.15 (car 2026-12-14 13:00, Test: headlights N5): the HUD switched off and on by its button came back empty: frame 23 hidden
// again and nothing of ours on it (a new text not seen either) until all was sent again (N7). The only call seen then: 82/00 C01
// status to the HMI, 3c 78 when it went off and 7c 78 when it came back (bit 0x40; one off/on seen, none at other times in the
// logs). Its rise sets a whole redraw kHudBackWaitMs later (onData: hudShownSeen, worker: hudBackStep).
const u32 kHudBackWaitMs = 1500;
volatile u32 g_hudBackAt, g_hudOffMs, g_hudOnMs;
void hudShownSeen(u8 b);
// v1.1: (1) during the hold and the tail only the HUD (the copies' terminal, 82/02) yields to the navigation; the cluster (82/00) is
// drawn as without a warning, its texts too (mirrorHost gives 0 while held). (2) The tail also ends when the car went g_tailMoveM by
// CarPlay's distance after the 0 (hud_tail_move, 0 off, default 100 m). (3) g_againMs after the picture came back (hud_bar_again,
// seconds, 0 off, default 5) the whole picture and the texts are drawn once more and the HUD's panel shown again.
volatile u32 g_tailMoveM = 100, g_againMs = 5000, g_againAt, g_tailBy;
inline bool tailHold() {
  u32 f = g_tailFrom;
  if (!f)
    return false;
  u32 n = nowMs(), lt = g_navTextMs;
  u32 since = lt && lt - f < 0x80000000u ? n - lt : n - f;
  return since < g_quietMs && n - f < g_quietMaxMs;
}
inline bool held() {
  return barHold() || tailHold();
}
bool camWindow() {
  u32 a = g_logAfterAt;
  return held() || (a && nowMs() - a < kLogAfterMs);
}
void cellSized(u8 inst, const u8 *p, u32 len);
bool pictureCall(u16 fkt) {
  return fkt == 0x21D || fkt == 0x21E || fkt == 0x20E || fkt == 0x220 || fkt == 0xC05 || fkt == 0xC09;
}
void navSeen(u8 inst, u16 src, u16 dst, u16 fkt, u8 op, const u8 *d, u32 n) {
  u32 now = nowMs();
  bool waiting = g_navMs && now - g_navMs < 5000;
  if (pictureCall(fkt)) {
    if (!g_burstN || now - g_burstMs > 3000) {
      g_burstMs = now;
      g_burstN = 0;
    }
    g_burstN++;
  }
  bool starts = !waiting && pictureCall(fkt) && g_burstN >= 4;
  if (g_foreignLogged < 8 && g_log) {
    g_foreignLogged++;
    char m[200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: other client on 82/%02x: %04x -> %04x fkt %03x op %u [%02x %02x %02x %02x]%s", inst, src,
             dst, fkt, op, n > 0 ? d[0] : 0, n > 1 ? d[1] : 0, n > 2 ? d[2] : 0, n > 3 ? d[3] : 0,
             waiting  ? ": the BMW navigation, still waiting"
             : starts ? ": 4 picture calls in 3 s, the BMW navigation draws"
                      : ": not counted alone");
    logT(m);
  }
  if (waiting || starts)
    g_navMs = now ? now : 1;  // not now | 1: one millisecond ahead, now - g_navMs wrapped round
  else
    g_coverMs = now ? now : 1;  // not the BMW navigation's burst: maybe a warning over our picture (the worker decides)
}

bool send(u16 dst, u8 fb, u8 inst, u16 fkt, u8 op, const u8 *d, u32 n, u32 tx);  // below
#include "cphome.h"  // v2.4: the media list's "CarPlay Home"
void padMsg(u16 src, u16 fkt, u8 op, const u8 *d, u32 n);  // v2.9 (hudpad.h)
void gearRegistry(u16 key, u16 dev);  // v3.0 (hudgear.h)
void gearMsg(u16 src, u8 fb, u8 inst, u16 fkt, u8 op, const u8 *d, u32 n);
u32 gearKey();
void gearStart();
void gearCellStep();  // hudbg.h
// ---- v1.8.01: the BMW navigation's position texts (52/00 fkt 27b) ----
// Found in the car logs (2026-12-08/09): the BMW navigation (52/00, device 200d) sends the HMI (2022) its position as a status
// (op c) of fkt 27b whenever the road or the district changes, with or without a route of its own, while driving: 02 (the UTF-8
// coding), then "city \n district \n dong \n road", then 00; without a road the first three; nothing known: 02 00. Every 27b that
// passes is kept here (posTake) and logged as one readable line, outside the other lines' 30000-line cap (2026-12-08: 17607 lines in
// 17.5 min, so a longer drive lost them). The menu's listener (from the boot) and mm-ipod's client (from CarPlay's start) both
// see them; the menu's writes the last one to kPosFile, so the worker in mm-ipod has the position from before CarPlay connected.
#ifndef HUD_POS
#define HUD_POS "/dev/shmem/carplaymenu-pos"
#endif
const char *const kPosFile = HUD_POS;
const u32 kPosF = 6, kPosL = 64;  // fields kept, bytes a field (cut at a character's start)
struct PosTexts {
  u32 n;
  char f[kPosF][kPosL];
};
PosTexts g_pos;                     // the last one (posSnap copies it)
volatile u32 g_posSeq, g_posWrite;  // g_posSeq: bumped at each change; g_posWrite: odd while g_pos is written
volatile bool g_posOwn;             // a 27b seen by this process (else the worker reads kPosFile)
volatile u32 g_posLines, g_posGetLines;
volatile u16 g_navDev;              // 52/00's device (the MOST registry)
bool g_addrShown, g_addrRedo;       // the position on show without a route (addrStep, the worker); g_addrRedo: all again
int g_cmpDir = -1, g_cmpWant = -1;  // v1.8.02: the compass drawn (-1: none on show), the direction chosen (compassStep)
bool posSame(const PosTexts &a, const PosTexts &b) {
  if (a.n != b.n)
    return false;
  for (u32 i = 0; i < a.n; i++)
    for (u32 j = 0; j < kPosL; j++) {
      if (a.f[i][j] != b.f[i][j])
        return false;
      if (!a.f[i][j])
        break;
    }
  return true;
}
void posSet(const PosTexts &t) {  // one writer at a time (the MOST thread, or the worker before any 27b of its own)
  if (posSame(t, g_pos))
    return;
  __sync_fetch_and_add(&g_posWrite, 1);
  g_pos = t;
  __sync_fetch_and_add(&g_posWrite, 1);
  __sync_fetch_and_add(&g_posSeq, 1);
}
bool posSnap(PosTexts &t, u32 &seq) {  // a consistent copy (false: nothing yet)
  for (int k = 0; k < 20; k++) {
    u32 w = g_posWrite, sq = g_posSeq;
    if (w & 1) {
      usleep(1000);
      continue;
    }
    t = g_pos;
    if (w == g_posWrite) {
      seq = sq;
      return sq != 0;
    }
  }
  return false;
}
void posField(char *o, const u8 *a, u32 n) {  // UTF-8 bytes, cut at a character's start; control bytes out
  u32 k = 0;
  for (u32 i = 0; i < n && k + 1 < kPosL; i++) {
    u8 c = a[i];
    if (c < 0x20)
      continue;
    if ((c & 0xc0) != 0x80) {  // a character's start: room for the whole of it?
      u32 len = c >= 0xf0 ? 4 : c >= 0xe0 ? 3 : c >= 0xc0 ? 2 : 1;
      if (k + len + 1 > kPosL)
        break;
    }
    o[k++] = (char)c;
  }
  o[k] = 0;
}
void posLine(const char *head, const PosTexts &t) {
  char m[kPosF * kPosL + 120];
  int k = snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.01 %s:", head);
  for (u32 i = 0; i < t.n && k > 0 && (u32)k < sizeof m; i++)
    k += snprintf(m + k, sizeof m - (u32)k, "%s %s", i ? " |" : "", t.f[i]);
  if (!t.n && k > 0 && (u32)k < sizeof m)
    snprintf(m + k, sizeof m - (u32)k, " (empty)");
  logT(m);
}
void posWriteFile(const PosTexts &t) {
  char b[kPosF * (kPosL + 1) + 16];
  u32 n = 0;
  const char *h = "pos1\n";
  while (*h)
    b[n++] = *h++;
  for (u32 i = 0; i < t.n; i++) {
    for (const char *q = t.f[i]; *q && n + 3 < sizeof b; q++)
      b[n++] = *q;
    b[n++] = '\n';
  }
  b[n++] = '.';
  b[n++] = '\n';
#if defined(O_CREAT)
  int fd = open(kPosFile, O_WRONLY | O_CREAT | O_TRUNC, 0666);
#elif defined(__arm__)
  int fd = open(kPosFile, 0x301 /* QNX: O_WRONLY | O_CREAT | O_TRUNC */, 0666);  // in place: /dev/shmem takes no rename
#else
  int fd = open(kPosFile, 0x241 /* the tests' host (Linux) */, 0666);
#endif
  if (fd < 0)
    return;
  long w = write(fd, b, n);
  (void)w;
  close(fd);
}
bool posReadFile(PosTexts &t) {  // the file as posWriteFile writes it; false unless whole (another process may be writing it)
  int fd = open(kPosFile, 0);
  if (fd < 0)
    return false;
  char b[kPosF * (kPosL + 1) + 16];
  long n = read(fd, b, sizeof b - 1);
  close(fd);
  if (n < 7 || b[0] != 'p' || b[1] != 'o' || b[2] != 's' || b[3] != '1' || b[4] != '\n')
    return false;
  if (b[n - 1] != '\n' || b[n - 2] != '.' || b[n - 3] != '\n')
    return false;
  memset(&t, 0, sizeof t);
  long i = 5;
  while (i < n - 2 && t.n < kPosF) {
    long e = i;
    while (e < n && b[e] != '\n')
      e++;
    posField(t.f[t.n++], (const u8 *)b + i, (u32)(e - i));
    i = e + 1;
  }
  return true;
}
// a 52/00 message that passed by or came to us (onData, before the other lines)
void posSeen(u16 src, u16 dst, u16 fkt, u8 op, const u8 *d, u32 n) {
  if (dst == g_self && src != g_self && g_posGetLines < 40 && g_log) {  // the answer to Test: street texts' question (step 39)
    g_posGetLines++;
    char h[64];
    snprintf(h, sizeof h, "v1.8.01 answer to us from 52/00 %04x>%04x", src, dst);
    dbgLine(h, fkt, op, d, n, true);
  }
  if (fkt != 0x27B || op != 0xC)
    return;
  PosTexts t;
  memset(&t, 0, sizeof t);
  if (!n || d[0] != 0x02) {  // not the UTF-8 coding seen so far: logged, not used
    if (g_posLines < 3000 && g_log) {
      g_posLines++;
      dbgLine("v1.8.01 BMW position (27b) in another coding, not used", fkt, op, d, n, true);
    }
    return;
  }
  u32 e = 1;
  while (e < n && d[e])
    e++;
  for (u32 i = 1; i < e && t.n < kPosF;) {
    u32 j = i;
    while (j < e && d[j] != 0x0a)
      j++;
    posField(t.f[t.n++], d + i, j - i);
    i = j + 1;
    if (j == e - 1 && d[j] == 0x0a && t.n < kPosF)  // a last empty field after a closing 0a
      t.f[t.n++][0] = 0;
  }
  g_posOwn = true;
  bool changed = !posSame(t, g_pos);
  posSet(t);
  if (g_posLines < 3000 && g_log) {
    g_posLines++;
    char h[48];
    snprintf(h, sizeof h, "BMW position (52/00 27b, %04x>%04x)", src, dst);
    posLine(h, t);
  }
  // the file: only from the HUD-only menu's listener (from the boot; the HMI's user), which mm-ipod's worker reads until it has one
  // of its own; mm-ipod never writes it (a file it made could not be written by the menu afterwards)
  static bool wrote;  // the first one always (the file may hold an older one)
  if (g_listenOnly && (changed || !wrote)) {
    posWriteFile(t);
    wrote = true;
  }
}
// Test: street texts' last step: ask the BMW navigation for fkt 27b (Get, op 1, no data); the answer is logged by posSeen
void posAsk() {
  u16 nd = g_navDev;
  bool ok = nd && send(nd, 0x52, 0x00, 0x27B, 1, 0, 0, g_tx);
  logf1("CarPlayMenu: HUD: v1.8.01 Get 52/00 fkt 27b sent to device %04x: %u", nd, ok ? 1 : 0);
}
// ---- v1.8.02: the BMW navigation's GPS (52/00 fkt c17, op c, about once a second, to the HMI) ----
// [0-3] longitude and [4-7] latitude (i32, 2^32 = 360 degrees), [8] 04 fixed / 02 not (the last position, its heading kept), [12-13]
// speed in cm/s, [14-15] heading (bearing = 360 - v * 360 / 65536), [17-23] the UTC time (bmw-nav-signals, the 2026-12-08/09 logs).
// Kept for the speed camera warning's end (the metres gone since the bar's last value, the heading) and the compass without a
// route. Each one is a short line in the log (debug_log; at most kGpsLines a session, apart from the 30000 other lines), with the
// range the cluster sends (e0/00 fkt 504, logged when it changes).
const u32 kGpsLines = 40000;
volatile u32 g_gpsMs;     // the last c17 (0: none yet)
volatile u32 g_gpsFix;    // its byte 8
volatile u32 g_gpsSpd;    // cm/s
volatile u32 g_gpsHdg;    // tenths of a degree, 0..3599
volatile u32 g_odoCm;     // centimetres gone since this process started (the speeds summed over the time between c17s)
volatile u32 g_gpsLines, g_rangeLines;
u8 g_range[8];
u32 g_rangeN;
inline bool gpsLive() {  // a c17 in the last 3 s
  u32 t = g_gpsMs;
  return t && nowMs() - t < 3000;
}
// v2.2: where the GPS has no fix (a car park, a tunnel) the distance comes
// from the car's speed: MOST Vehicle 05/00 fkt 621 (CarSpeed2), its status about every 0.5 s without asking, u16 big-endian in
// 1/64 km/h (against the EGS's DA1C / 16 1.001, against the GPS 1.020). g_odoCm is one count for both: g_odoMs is the time up to
// which it holds, so a stretch is never counted twice. The GPS counts while it is good (a c17 in the last 1.5 s with fix 3 or 4),
// the car's speed otherwise; reversing (05/00 228 = 2) is not counted. A car without 621 counts by the GPS alone, as before.
volatile u32 g_carSpd, g_carMs;  // 621 in cm/s; when it came (0: never)
volatile u32 g_odoMs;            // g_odoCm holds up to this time (0: not started)
volatile u32 g_carOdoLines;
volatile u32 g_gearRaw, g_gearMs;  // 05/00 228's first byte (2 = reverse), when it came (0: never)
inline bool gpsGood() {
  u32 t = g_gpsMs;
  return t && nowMs() - t < 1500 && (g_gpsFix == 3 || g_gpsFix == 4);
}
inline bool carSpdLive() {  // a 621 in the last 2 s
  u32 t = g_carMs;
  return t && nowMs() - t < 2000;
}
inline bool distLive() {  // metres can be counted now: a good GPS, or the car's speed
  return gpsLive() || carSpdLive();
}
inline u32 spdNow() {  // cm/s: the GPS's while it is good, else the car's (0: none)
  if (gpsGood())
    return g_gpsSpd;
  return carSpdLive() ? g_carSpd : gpsLive() ? g_gpsSpd : 0;
}
bool sameS(const char *a, const char *b) {
  while (*a && *a == *b)
    a++, b++;
  return *a == *b;
}
u32 angDiff10(u32 a, u32 b) {  // tenths of a degree, 0..1800
  u32 d = a > b ? a - b : b - a;
  return d > 1800 ? 3600 - d : d;
}
__attribute__((noinline)) u32 div1000(u32 v) {
  return v / 1000u;
}
__attribute__((noinline)) u32 div2000(u32 v) {
  return v / 2000u;
}
__attribute__((noinline)) u32 div100(u32 v) {
  return v / 100u;
}
__attribute__((noinline)) u32 mod3600(u32 v) {
  return v % 3600u;
}
void gpsSeen(const u8 *d, u32 n) {
  if (n < 16)
    return;
  u32 now = nowMs() ? nowMs() : 1;
  u32 spd = (u32)(d[12] << 8 | d[13]), raw = (u32)(d[14] << 8 | d[15]);
  u32 hdg = mod3600(3600 - ((raw * 3600u) >> 16));
  u32 last = g_gpsMs;
  bool good = d[8] == 3 || d[8] == 4, wasGood = g_gpsFix == 3 || g_gpsFix == 4;
  if (last && ((good && wasGood) || !carSpdLive())) {  // v2.2: without a fix the car's speed counts (if it comes)
    u32 from = g_odoMs && (int)(g_odoMs - last) > 0 ? g_odoMs : last;  // not what the car's speed counted already
    u32 dt = (int)(now - from) > 0 ? now - from : 0;
    if (now - last <= 3000 && dt)  // a longer gap is not counted (no c17 meanwhile: unknown)
      g_odoCm += div2000((g_gpsSpd + spd) * dt);
  }
  if (good || !carSpdLive())
    g_odoMs = now;
  g_gpsSpd = spd;
  g_gpsHdg = hdg;
  g_gpsFix = d[8];
  g_gpsMs = now;
  if (g_gpsLines < kGpsLines && !g_listenOnly && verbose() && g_log) {  // the drawing process's log only
    g_gpsLines++;
    int lon = (int)((u32)d[0] << 24 | d[1] << 16 | d[2] << 8 | d[3]), lat = (int)((u32)d[4] << 24 | d[5] << 16 | d[6] << 8 | d[7]);
    long long lo = (long long)lon * 360000000LL, la = (long long)lat * 360000000LL;
    int lo6 = (int)(lo >> 32), la6 = (int)(la >> 32);  // millionths of a degree
    u32 kmh10 = div100(spd * 36u);
    char m[200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.02 gps fix %02x %u.%u km/h heading %u.%u odo %u m at %d.%06d %d.%06d", d[8], kmh10 / 10, kmh10 % 10,
             hdg / 10, hdg % 10, div100(g_odoCm), la6 / 1000000, (la6 < 0 ? -la6 : la6) % 1000000, lo6 / 1000000,
             (lo6 < 0 ? -lo6 : lo6) % 1000000);
    logT(m);
  }
}
void carSpeedSeen(const u8 *d, u32 n) {  // v2.2: 05/00 621's status
  if (n < 2)
    return;
  u32 now = nowMs() ? nowMs() : 1;
  u32 spd = (((u32)d[0] << 8 | d[1]) * 125u + 144u) / 288u;  // 1/64 km/h -> cm/s: x 100000 / 3600 / 64 = x 125 / 288 (a constant division)
  u32 last = g_carMs, prev = g_carSpd;
  g_carSpd = spd;
  g_carMs = now;
  bool rev = g_gearMs && now - g_gearMs < 3000 && g_gearRaw == 2;
  if (gpsGood() || !last || now - last > 3000 || rev) {
    if (!gpsGood())
      g_odoMs = now;  // reversing or a long gap: from here on
    return;
  }
  u32 from = g_odoMs && (int)(g_odoMs - last) > 0 ? g_odoMs : last;
  u32 dt = (int)(now - from) > 0 ? now - from : 0;
  u32 add = div2000((prev + spd) * dt);
  g_odoCm += add;
  g_odoMs = now;
  if (g_carOdoLines < 400 && add && g_log && !g_listenOnly) {  // the first stretches of a session: how much the car's speed added
    g_carOdoLines++;
    char m[160];
    u32 k10 = div100(spd * 36u);
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.2 no GPS fix: %u.%u km/h from the car (05/00 621), %u cm added, odo %u m", k10 / 10,
             k10 % 10, add, div100(g_odoCm));
    logT(m);
  }
}
void rangeSeen(const u8 *d, u32 n) {  // e0/00 fkt 504 (byte 3 about the range in km): a line when it changes
  u32 k = n < sizeof g_range ? n : sizeof g_range;
  bool same = k == g_rangeN;
  for (u32 i = 0; same && i < k; i++)
    same = g_range[i] == d[i];
  if (same)
    return;
  memcpy(g_range, d, k);
  g_rangeN = k;
  if (g_rangeLines < 2000 && !g_listenOnly && verbose() && g_log) {
    g_rangeLines++;
    dbgLine("v1.8.02 range e0/00", 0x504, 0xC, d, n, true);
  }
}
// v1.8.03 (the owner, 2026-12-09): the ignition, e0/00 fkt 543 op c, its second byte 00 off, 01 on (car 2026-12-09 15:52: 03 00 when
// the engine was switched off at a stop, 03 01 six seconds later when it was started; 03 00 at every drive's end in the other
// logs). v2.2: the driving time and the drive's distance count from the head unit's start, not from the
// ignition: the engine's idle stop (start-stop) switches the ignition off and on at every red light and reset both. g_driveBase
// stays 0 (nowMs() is the monotonic clock, from the head unit's boot); the ignition is only logged.
volatile u32 g_driveBase;
u8 g_ignWas = 0xff;
// v1.9 (car 2026-12-10, v1.8.05 and v1.8.06): with the engine off the cluster stays on, its cells wiped, CarPlay goes on (music)
// until a door opens (the head unit goes off then). The driving time written to its street cell then was answered (op d) every time
// but never shown, so nothing is drawn after the "off" (the v1.8.05/v1.8.06 try is out).
void ignSeen(const u8 *d, u32 n) {
  if (n < 2)
    return;
  u8 on = d[1];
  if (on == 1 && g_ignWas == 0) {
    logT("CarPlayMenu: HUD: v2.2 ignition on again (e0/00 543): the driving time and distance go on (from the head unit's start)");
  } else if (on == 0 && g_ignWas != 0) {
    logT("CarPlayMenu: HUD: v1.8.03 ignition off (e0/00 543)");
  }
  g_ignWas = on;
}
void visSeen(u8 inst, u16 fkt, u8 op, const u8 *p, u32 len);  // v0.7, below
void rebuildSeen(u16 fkt, u8 inst);  // v1.6, below
void terminalBack();                 // v3.0, below
volatile bool g_hostEver;            // the terminal drawn on was in the registry once
bool miniHud();  // v1.9.10 (below)
bool waCar();    // v2.6 (hudwa.h)
bool waPoly();   // v2.7 (hudwa.h): the polygons on a 6WA's HUD
extern u16 hStreet, hDist, hUnit;
extern bool g_mbRange;
void onData(void *, void *is) {
  if (!is)
    return;
  const char *s = (const char *)is;
  u32 id = *(const u32 *)(s + 0x48), len = *(const u32 *)(s + 0x08);
  const u8 *p = *(const u8 *const *)(s + 0x10);
  if (!p)
    return;
  if (id == kInfoClientResponse && len >= 6) {
    g_client = rd32(p);
    g_self = rd16(p + 4);
    if (g_client == 0xffffffffu) {
      if (g_log)
        logT("CarPlayMenu: HUD: MOST registration refused");
      return;
    }
    g_registered = 1;
    lock();
    S.setNotif(g_cli, kAttrCommState);
    unlock();
    logf1("CarPlayMenu: HUD: MOST client %u, device %04x", g_client, g_self);
  } else if (id == kAttrRegistry && len >= 4) {
    u32 cnt = rd32(p);
    u16 host = 0, am = 0;
    static bool listed;  // once: every HUDTerminal instance in the registry (82/00 the cluster; others, e.g. 82/02, maybe a HUD)
    for (u32 i = 0; i < cnt && 4 + i * 4 + 4 <= len && !listed; i++) {
      u16 key = rd16(p + 4 + i * 4 + 2);
      if (key >> 8 == kFBlock)
        logf1("CarPlayMenu: HUD: registry: HUDTerminal 82/%02x at device %04x", key & 0xff, rd16(p + 4 + i * 4));
      else  // v0.9: every other function block too (what this car has, and where)
        logf1("CarPlayMenu: HUD: registry: FBlock %02x/%02x at device %04x", key >> 8, key & 0xff, rd16(p + 4 + i * 4));
    }
    listed = listed || cnt > 0;
    u16 t0 = 0, t2 = 0;
    for (u32 i = 0; i < cnt && 4 + i * 4 + 4 <= len; i++) {
      u16 key = rd16(p + 4 + i * 4 + 2);
      if (key == ((kFBlock << 8) | 0) && !t0)
        t0 = rd16(p + 4 + i * 4);
      if (key == ((kFBlock << 8) | 2) && !t2)
        t2 = rd16(p + 4 + i * 4);
      if (key == ((kAudioMaster << 8) | 0) && !am)
        am = rd16(p + 4 + i * 4);
      if (key == 0x5200)  // v1.8.01: the BMW navigation (posAsk)
        g_navDev = rd16(p + 4 + i * 4);
      gearRegistry(key, rd16(p + 4 + i * 4));  // v3.0
      if (key == 0x2470 && !g_cpDev)  // v2.4: CarPlay's AuxiliaryInput (cphome.h)
        g_cpDev = rd16(p + 4 + i * 4);
    }
    g_hostOf[0] = t0;
    g_hostOf[1] = t2;
    if (!g_instFixed && cnt)  // no 82/00 but an 82/02: that one is drawn on
      g_inst = (u8)(!t0 && t2 ? 2 : 0);
    host = g_hostOf[slotOf(g_inst) < 0 ? 0 : slotOf(g_inst)];
    if (host != g_host) {
      bool back = host && !g_host && g_hostEver;
      g_host = host;
      if (host)
        g_hostEver = true;
      logf1("CarPlayMenu: HUD: drawing on HUDTerminal 82/%02x at device %04x", g_inst, host);
      if (back)
        terminalBack();
    }
    if (am != g_amHost) {
      g_amHost = am;
      logf1("CarPlayMenu: MOST: AudioMaster 20/00 at device %04x", am);
    }
  } else if (id == kInfoMessage && len >= 32) {  // MessageType: tx, tag, val, dst, src, fblock, inst, fkt, op, tag, len, data
    u16 dst = rd16(p + 12), src = rd16(p + 14);
    u8 fb = p[16], inst = p[17], op = p[20];
    u16 fkt = rd16(p + 18);
    u32 an = len >= 32 ? rd32(p + 28) : 0;
    if (32 + an > len)
      an = 0;
    if (fb == 0x82 && inst == 0x00 && fkt == 0xC01 && op == 0xC && an >= 1 && src != g_self)
      hudShownSeen(p[32]);  // v1.9.15
    if (fb == 0x05 && fkt == 0x621 && op == 0xC && src != g_self)  // v2.2: the car's speed (the distance without a GPS fix)
      carSpeedSeen(p + 32, an);
    if (fb == 0x05 || (fb == 0x06 && inst == 0xf0))  // v2.2: the gear, to leave reversing out; v3.0: hudgear.h
      gearMsg(src, fb, inst, fkt, op, p + 32, an);
    if (fb == 0x24 && inst == 0x70) {
      cpHomeSeen(src, fkt, p + 32, an);  // v2.4
      padMsg(src, fkt, op, p + 32, an);  // v2.9
    }
    // day / night, for the effect colour (see g_night): the HMI tells Connectivity CarPlay's night mode (a method: sender handle, then
    // the value, last byte non-zero = night; read from the HMI's MOST map, not seen in a car yet). The first sightings are logged.
    if ((fb == 0x24 && inst == 0x70 && fkt == 0xCD7) || (fb == 0x05 && fkt == 0xC31)) {
      if (g_dnLogged < 12) {
        g_dnLogged++;
        dbgLine(fb == 5 ? "day/night Vehicle C31" : "day/night CarPlaySetNightMode", fkt, op, p + 32, an, true);
      }
      if (fb == 0x24 && an >= 1 && (op == 0 || op == 2 || op == 6 || op == 0xC)) {
        int n = p[32 + an - 1] != 0;
        g_nightOwn = true;
        if (g_listenOnly)
          nightWrite(n);  // v1.9: for mm-ipod's worker
        if (n != g_night) {
          g_night = n;
          if (g_log)
            logT(n ? "CarPlayMenu: HUD: night (CarPlay night mode from the HMI)"
                    : "CarPlayMenu: HUD: day (CarPlay night mode from the HMI)");
        }
      }
      return;
    }
    if (fb == 0xe0 && fkt == 0x515 && op == 0xC && an >= 9)  // v1.5: the car's clock (carClock)
      carClock(p + 32, an);
    if (fb == 0x52 && inst == 0)  // v1.8.01: the BMW navigation's position (posSeen)
      posSeen(src, dst, fkt, op, p + 32, an);
    if (fb == 0x52 && inst == 0 && fkt == 0xC17 && op == 0xC) {  // v1.8.02: its GPS, a short line of its own (not the other lines)
      gpsSeen(p + 32, an);
      return;
    }
    if (fb == 0xe0 && fkt == 0x543 && op == 0xC)  // v1.8.03: the ignition (the driving time)
      ignSeen(p + 32, an);
    if (fb == 0xe0 && fkt == 0x504 && op == 0xC) {  // v1.8.02: the range, logged when it changes
      rangeSeen(p + 32, an);
      return;
    }
    if (fb != kFBlock) {
      // v0.9: the other function blocks' messages that pass by (up to 30000 lines; hud_log_other 0: none)
      if (g_logOther && (g_logOther == 2 || fb == 0x52 || fb == 0xe0 || fb == 0xab) && g_otherN < 30000 && verbose() && g_dbg < g_dbgMax && g_log) {
        g_otherN++;
        char h[48];
        snprintf(h, sizeof h, "other %02x/%02x %04x>%04x", fb, inst, src, dst);
        dbgLine(h, fkt, op, p + 32, an);
      }
      return;
    }
    if (op == kOpResultAck && dst == g_self)
      g_answers++;
    if (dst == g_self && src != g_self && (op == kOpResultAck || op == 9 || op == 0xF) && slotOf(inst) >= 0)
      g_pAns[slotOf(inst)]++;  // v1.6: for the picture line
    u32 varTag = rd32(p + 4), varVal = rd32(p + 8);
    // v1.9.12 Test: bitmap: the answers to its calls on the terminal it tests (bmCall waits for them one by one)
    // v1.9.16: and the bitmap guidance's (hudbg.h bgCall, the HUD) while no test runs
    if ((g_bmOn || g_bgOn) && dst == g_self && src != g_self && inst == (g_bmOn ? (g_bmZ ? 2 : 0) : g_bgWa ? g_inst : 2) && varTag == 2 &&
        !(varVal >= 4 && varVal <= 9)) {
      if (op == kOpResultAck) {
        g_bmAck++;
        if (fkt == 0xC05)
          g_c05Ack++;
      } else if (op == 0xF || op == 9) {
        g_bmErrCode = errCode(op, p + 32, an);
        g_bmErrFkt = fkt;
        g_bmErr++;
        if (fkt == 0xC05) {
          g_c05ErrCode = g_bmErrCode;
          g_c05ErrInfo = op == 0xF && an >= 2 ? p[33] : 0;  // 2 bytes: code, info (2026-12-14: 0c 02, then 0c 01 per part)
          g_c05Err++;
        }
      }
    }
    // ImageGetSize answers: [handle][w][h] (F54, 6 bytes) or [handle][01][w][h] (6WB, 7 bytes), sizes u16 big-endian. The F54 also
    // answers for handles it does not have, with 0 x 0: only a real size counts. Only the terminal drawn on.
    if (fkt == 0xC04 && dst == g_self && src != g_self && inst == g_inst) {
      if (op == kOpResultAck && (an == 6 || an == 7)) {
        const u8 *a = p + 32 + (an == 7 ? 3 : 2);
        u16 h = (u16)(p[32] << 8 | p[33]), w = (u16)(a[0] << 8 | a[1]), ht = (u16)(a[2] << 8 | a[3]);
        waSized(h, w, ht);  // v2.6
        if (w && ht && h == 5)
          g_size5 = 1;
        if (w && ht && h == 0x1f) {
          g_size1f = 1;
          g_w1f = w;
          g_h1f = ht;
          if (w == 221 && ht == 158)
            g_plane1f = 1;
        }
        if (h == g_askH) {
          g_askW = w;
          g_askHt = ht;
          g_askTx = rd32(p);
          g_askOk = 1;
        }
      } else if (op == 0xF || op == 9) {
        g_askErr++;
        if (errCode(op, p + 32, an) == kErrNotAvailable && (op != 9 || an < 3 || (u16)(p[32] << 8 | p[33]) == g_askH))
          g_askErr41++;
      }
    }
    // 1.3.9: 82/02's answer for its picture buffer (askMirrorSize), for the copies' box
    if (fkt == 0xC04 && dst == g_self && src != g_self && g_mirror && inst != g_inst && op == kOpResultAck && (an == 6 || an == 7)) {
      const u8 *a = p + 32 + (an == 7 ? 3 : 2);
      mirrorAnswer((u16)(p[32] << 8 | p[33]), (u16)(a[0] << 8 | a[1]), (u16)(a[2] << 8 | a[3]));
    }
    if (dst == g_self && fkt == 0xC04 && op == kOpResultAck) {
      cellSized(inst, p, len);  // v1.1: every cell's size, for the map test
    }
    if (dst == g_self && src != g_self && inst == g_inst && fkt == 0x210 && (op == 0xF || op == 9))
      textRefused(nowMs());
    if (dst == g_self && src != g_self && fkt == 0x210 && slotOf(inst) >= 0 && (op == kOpResultAck || op == 0xF || op == 9)) {
      int ts = slotOf(inst);
      u32 tn = nowMs();
      if (g_txtPend[ts] > 0 && ((held() && ts != slotOf(g_inst)) || tn - g_txtSentMs[ts] > 2000))  // v1.1: the cluster's own count goes on
        g_txtPend[ts] = 0;  // v1.0: none of ours is waited for
      if (g_txtPend[ts] > 0)
        g_txtPend[ts]--;  // the answer to a text of ours
      else
        g_navTextMs = tn ? tn : 1;  // v0.8: another client's text (the BMW navigation's)
    }
    // v1.8.04 (the owner, 2026-12-09): in the head unit's first kBootFixMs the BMW navigation sets the terminals up (82/00: 0x200,
    // 0x22B, 0x226 answers to it until ~36 s) and writes texts on the HUD (the street, distance and unit cells, then 0x29-0x2B, at
    // 38-45 s after the boot in every log of 12-08/09; no call of ours then): the street, the time and the compass we drew before it
    // were gone until something of ours drew again. Its answers (not to us; a text of ours unsent for 2 s) set a whole redraw
    // kBootFixWaitMs after the last of them (worker: bootFixStep). Not during a warning.
    if (op == kOpResultAck && src != g_self && dst != g_self && slotOf(inst) >= 0 && nowMs() < kBootFixMs && !held()) {
      u32 tn = nowMs();
      bool txt = fkt == 0x210 && tn - g_txtSentMs[slotOf(inst)] > 2000;
      if (txt || fkt == 0x200 || fkt == 0x22B || fkt == 0x226)
        g_bootFixAt = tn + kBootFixWaitMs;
    }
    if (dst != g_self && src != g_self && fkt == 0x210 && slotOf(inst) >= 0 && op == kOpResultAck && held()) {
      u32 tn = nowMs();
      g_navTextMs = tn ? tn : 1;  // v1.0: the answer as the navigation got it
    }
    if (dst == g_self && src != g_self && inst == g_inst && (fkt == 0x21D || fkt == 0x220 || fkt == 0x20E)) {
      if (op == kOpResultAck)
        g_picTaken++;
      else if (op == 0xF || op == 9)
        g_picRefused++;
    }
    if (dst == g_self && src != g_self && fkt == 0x21D && slotOf(inst) >= 0 && (op == kOpResultAck || op == 0xF || op == 9))
      artAnswer(op == kOpResultAck);  // v1.3: the new pictures taken or refused, the cluster's and the HUD's
    if (dst == g_self && src != g_self && fkt == 0x229 && slotOf(inst) >= 0 && !g_rtAt)
      rangeAnswer(inst, op, p + 32, an);  // v1.6.07 (not the test's: Test: bar range tries its own forms)
    dbgMsg(src == g_self ? "echo" : dst == g_self ? "in  " : "seen", src, dst, fkt, op, p, len, inst);
    visSeen(inst, fkt, op, p, len);
    bool normal = varTag == 2 && !(varVal >= 4 && varVal <= 9);  // not the send status of a message of ours
    // 1.5.2 (issue #41): the answers to our calls with the type in use (not C04: detectLayout asks it with both types; not while a
    // test channel batch with another type is answered)
    if (dst == g_self && src != g_self && inst == g_inst && fkt != 0xC04 && !(g_txAside && nowMs() - g_txAside < 10000)) {
      if (op == kOpResultAck && normal)
        g_txTaken++;
      else if ((op == 0xF || op == 9) && errCode(op, p + 32, an) == kErrNotAvailable)
        g_tx41++;
      else if (op == 0xF || op == 9)
        g_txOther++;
    }
    // 1.5.3: a call of ours coming back (the head unit's address as the source, our call's function and bytes, no send status): it
    // went out on the terminal drawn on
    if (op <= 8 && normal && src != g_self && dst != g_self && inst == g_inst && fkt != 0xC04 && isOurs(fkt, p + 32, an))
      g_echoes++;
    bool drawing = (fkt >= 0x200 && fkt <= 0x22B) || (fkt >= 0xC03 && fkt <= 0xC09);
    u32 dn = rd32(p + 28);
    const u8 *dd = p + 32;
    if (32 + dn > len)
      dn = 0;
    // the speed camera warning's distance bar (answers to the BMW navigation): the value is metres to go. v1.6.05: CarPlay's own
    // distance bar (routeBar) goes on the same cell, ending in 02, and the HUD sends every answer to the navigation too: an answer
    // ending in 02, or one with the bytes of a call of ours, is ours (the navigation's end in 00, car logs 2026-12-03/04)
    bool ourBar = fkt == 0x227 && dn >= 7 && (dd[6] == 0x02 || isOurs(fkt, dd, dn));
    if (fkt == 0x227 && op == kOpResultAck && src != g_self && dst != g_self && normal && dn >= 6 && !ourBar) {
      u32 val = (u32)(dd[4] << 8 | dd[5]);
      static u32 said;
      u32 now = nowMs() ? nowMs() : 1;
      if (val) {
        g_tailFrom = 0;  // v1.0: the warning goes on (or a new one)
        if (!barHold()) {  // a new warning: its numbers start again
          g_quietFrom = 0;  // v0.8: no second drawing of the last one
          g_barTurnAt = 0;
          g_barCnt = 0;
          g_barGap = 0;
          g_barEnd = 0;
          g_barSince = now;
          if (said < 20 && g_log) {
            said++;
            char m[160];
            snprintf(m, sizeof m, "CarPlayMenu: HUD: speed camera warning on the distance bar (%u m): the HUD waits until it is over, the cluster goes on (v1.1); detailed log on", val);
            logT(m);
          }
        } else {
          if (now - g_barMs > g_barGap)
            g_barGap = now - g_barMs;
          u32 ta = g_barTurnAt;
          if (ta) {  // v0.6: the bar went on after a new CarPlay maneuver: the same camera, the hold stays
            g_barTurnAt = 0;
            static u32 saidT;
            if (saidT < 40 && g_log) {
              saidT++;
              char m[160];
              snprintf(m, sizeof m, "CarPlayMenu: HUD: speed camera bar went on %u ms after a new CarPlay maneuver (%u m): the camera warning stays", now - ta, val);
              logT(m);
            }
          }
        }
        g_barCnt = g_barCnt + 1;
        g_barLast = val;
        g_barWas = true;  // whatever the warning left in the texts is replaced afterwards
        g_barMs = now;
      } else {
        if (barHold()) {
          g_barEnd = 1;  // set before the hold is dropped: the worker reads it then
          g_tailFrom = now;  // v1.0: ours waits until the navigation's texts are quiet
        }
        g_barMs = 0;
      }
    }
    // v1.6.05: the navigation's panel switch c07 "00 26 00 17 02" (each speed camera warning's start in the car logs, about 0.5 s
    // after its bar's first value; also seen during the BMW navigation's own guidance; we send no c07): the navigation uses the
    // HUD, so ours yields as for the bar (a hold that the bar's 0 or the usual ends drop)
    // v1.9.10 (MINI, shinjy0720's hud_text_cover, MINI F54 car log 2026-12-10): another client (the HMI, the BMW navigation)
    // wrote our street, distance or unit cell (only its answer is seen, not to us, not one of our texts): the whole picture again
    // once it has been quiet 4 s (coverStep), the bar's range too
    if (miniHud() && fkt == 0x210 && op == kOpResultAck && src != g_self && dst != g_self && normal && inst == g_inst && dn >= 2 &&
        !isOurs(fkt, dd, dn) && !ourText(dd, dn)) {
      u16 th = (u16)(dd[0] << 8 | dd[1]);
      if (th && (th == hStreet || th == hDist || th == hUnit)) {
        u32 t = nowMs();
        g_coverMs = t ? t : 1;
        g_mbRange = false;  // v2.7: not g_mbShown: a bar still on show was never hidden again
      }
    }
    if (fkt == 0xC07 && op == kOpResultAck && src != g_self && dst != g_self && normal && dn >= 5 && !isOurs(fkt, dd, dn) &&
        dd[0] == 0x00 && dd[1] == 0x26 && dd[4] == 0x02) {
      u32 now = nowMs() ? nowMs() : 1;
      if (!barHold()) {
        g_quietFrom = 0;
        g_barTurnAt = 0;
        g_barCnt = 0;
        g_barGap = 0;
        g_barEnd = 0;
        g_barSince = now;
        static u32 saidC;
        if (saidC < 20 && g_log) {
          saidC++;
          logT("CarPlayMenu: HUD: the BMW navigation's panel switch (c07 00 26 00 17 02): it uses the HUD, ours waits (v1.6.05)");
        }
      }
      g_tailFrom = 0;
      g_barWas = true;
      g_barMs = now;
    }
    // the navigation's set-up answers (the cluster's ResultAck to another client: we create nothing), per terminal
    int slot = slotOf(inst);
    if (op == kOpResultAck && src != g_self && dst != g_self && normal && slot >= 0 && (fkt == 0x200 || fkt == 0x22B || fkt == 0x203))
      rebuildSeen(fkt, inst);  // v1.6
    if (op == kOpResultAck && src != g_self && dst != g_self && normal && slot >= 0 && (fkt == 0x200 || fkt == 0x22B)) {
      hudh::Learner &L = g_learn[slot];
      if (fkt == 0x200)
        L.created(dd, dn);
      else {
        u16 bar = L.m.bar;
        bool now = L.added(dd, dn);
        if (now || (L.done && L.m.bar != bar)) {  // complete, or the bargraph that follows the texts
          g_learntMap[slot] = L.m;
          g_learnt[slot] = 1 + (L.family() == 11);
        }
      }
    }
    if (op <= 8 && src != g_self && normal && drawing && !isOurs(fkt, dd, dn)) {  // another client (the BMW navigation) drawing
      if (inst == g_inst && dn >= 2 && (dd[0] << 8 | dd[1]) >= 0x18 && (dd[0] << 8 | dd[1]) <= 0x35)  // 6WB: the F54's end at 0x17
        g_seen6wb = 1;
      navSeen(inst, src, dst, fkt, op, dd, dn);
    }
  }
}

void *connThread(void *) {
  S.connStart(g_conn);
  if (g_log)
    logT("CarPlayMenu: HUD: DSI connection ended");
  return 0;
}

bool dsiOpen() {
  void *lib = dlopen("libsys_dsi_colibry.gpp.so.8", 2);
  if (!lib)
    lib = dlopen("/opt/sys/lib/libsys_dsi_colibry.gpp.so.8", 2);
  if (!lib) {
    if (g_log) {  // v1.5.01: with the library path it was looked for in (the Restart CarPlay watcher had none)
      const char *lp = getenv("LD_LIBRARY_PATH");
      char m[300];
      snprintf(m, sizeof m, "CarPlayMenu: HUD: libsys_dsi_colibry.gpp.so.8 not found (LD_LIBRARY_PATH %s; /opt/sys/lib tried)",
               lp && *lp ? lp : "none");
      logT(m);
    }
    return false;
  }
  S.connCtor = (FnConnCtor)dlsym(lib, "_ZN14CDSIConnectionC1Ev");
  S.connAdd = (FnConnAdd)dlsym(lib, "_ZN14CDSIConnection3addER10CDSIClient");
  S.connStart = (FnConnStart)dlsym(lib, "_ZN14CDSIConnection5startEv");
  S.cliCtor = (FnCliCtor)dlsym(lib, "_ZN10CDSIClientC1EPKcS1_ii");
  S.setNotif = (FnSetNotif)dlsym(lib, "_ZN10CDSIClient15setNotificationEj");
  S.streamCtor = (FnStreamCtor)dlsym(
      lib, "_ZN11CDSIOStreamC1ER11CDSIChannelP13CDSITCPSocketiN3DSI11RequestTypeENS4_7CommandEjRK8SPartyIDS9_i");
  S.streamWrite = (FnStreamWrite)dlsym(lib, "_ZN11CDSIOStream5writeEPKvj");
  S.streamSend = (FnStreamSend)dlsym(lib, "_ZN11CDSIOStream4sendEi");
  S.streamDtor = (FnStreamDtor)dlsym(lib, "_ZN11CDSIOStreamD1Ev");
  S.vtable = dlsym(lib, "_ZTV10CDSIClient");
  if (!S.connCtor || !S.connAdd || !S.connStart || !S.cliCtor || !S.setNotif || !S.streamCtor || !S.streamWrite || !S.streamSend ||
      !S.streamDtor || !S.vtable) {
    if (g_log)
      logT("CarPlayMenu: HUD: DSI symbols missing");
    return false;
  }
  g_conn = calloc(1, 0x400);
  g_cli = (char *)calloc(1, 0x400);
  if (!g_conn || !g_cli)
    return false;
  S.connCtor(g_conn);
  S.cliCtor(g_cli, "DSYSMOSTServer", "MOSTSubSystem", 4, 5);
  void **vt = (void **)calloc(16, sizeof(void *));  // CDSIClient vtable: 8 slots (0x28 bytes with the header)
  memcpy(vt, (char *)S.vtable + 8, 8 * sizeof(void *));
  vt[3] = (void *)&onAttached;
  vt[4] = (void *)&onDetached;
  vt[7] = (void *)&onData;
  *(void ***)g_cli = vt;
  S.connAdd(g_conn, g_cli);
  int t;
  return pthread_create(&t, 0, connThread, 0) == 0;
}

}  // namespace hud
#include "hudshapes.h"
#include "hudart.h"  // v1.1: the turn pictures and lane arrows after the navigation app's look
#include "hudartpx.h"  // v1.6: the same pictures drawn at a terminal's own pixels
#include "probeart.h"  // v1.7.09: the tips as runs, for Test: lane probe
#include "hudcompass.h"  // v1.8.02: the compass without a route (tools/art/compass_px.py)
#include "hudday.h"      // v2.1: the day screen's pictures without the bitmap (generated)
#include "hudbmtest.h"  // v1.9.12: Test: bitmap's pictures (tools/art/bm_test.py)
#include "hudbm14.h"  // v1.9.14: the bitmap tests' pieces (tools/art/bm14.py)
#include "hudbm16.h"  // v1.9.16: the HUD bitmap guidance's pieces (tools/art/bm16.py)
namespace hud {

// ---- HUDTerminal: calls -------------------------------------------------------------------------------------------------------------
enum {
  kSetVisibility = 0x204,
  kSwitchVisibility = 0x20E,
  kSetText = 0x210,
  kSetLineWidth = 0x219,
  kSetFillColor = 0x21B,
  kAddPolygon = 0x21D,
  kRemoveAll = 0x220
};
// Where the picture is. The shapes below are drawn in the 6WA box (70,20)-(170,120) (F20, NBT-AAD), which needs a picture buffer of at
// least 170 x 120. The MINI F54's buffers are 120 x 72 (ImageGetSize, car 2026-11-13; 128 x 74 surfaces in its firmware): its BMW
// navigation draws turn arrows in about x 37..83, y 1..68 (captured in the car, HMI ID5_1703-490, 2026-11-11), and a test arrow there
// was visible while ours in the 6WA box was not (text was). So:
//   * kBox6wa: drawn as they are;
//   * kBoxMini: every point mapped to (35,15)-(85,65) by halving (toMini, the car-verified MINI drawing);
//   * kBoxFit: mapped linearly onto g_box (toBox).
// The start: MINI when its layout package is present, else 6WA. Then measureBox asks the cluster for the picture buffer's size and
// fits the box to the buffer (fitBox): 120 x 72 gives the MINI box, 170 x 120 or more the 6WA box. (The F25 X3 answers 0 x 0 for
// buffer 5, issue #9: its pictures are other instances, which the set-up gives; ghackt's hud_box mini was verified there.) Switch files decide instead:
// hud_box_6wa (the 6WA box), hud_box "mini" / "6wa" / "<x> <y> <size>" (ghackt's form, a square) / "<x0> <y0> <x1> <y1>" (PR #13,
// FreZZZeR: (35,15)-(85,65) verified on an F30 6WB with a 126 x 77 buffer).
enum {
  kBox6wa = 0,
  kBoxMini = 1,
  kBoxFit = 2
};
int g_boxMode;
bool g_boxFixed;  // a switch chose the box: measureBox leaves it alone
Box g_box;
// hud_hide (PR #13, FreZZZeR): handles (decimal) made invisible on every picture, for a surface the cluster shows itself over other
// content (an F30 6WB puts its own distance bar on 0x15/0x16 over the speed: "21 22", car-verified). On the F54 those are the bars.
u16 g_hide[8];
u32 g_nHide;
// hud_comma (ghackt, issue #12): the iPhone writes distances in the phone's locale, "1,5 km" in NL / DE / FR; the clusters' filters
// made the comma a space ("1 5 km", car-reported on an F31). The distance's comma goes as a point ("1.5"), as the plugin's own
// metres fallback writes it; with hud_comma it goes as it is. Commas in the street stay spaces.
bool g_comma;
// hud_colour_day: the effect colour while the HMI's CarPlay night mode says day (g_night 0). The F54's palette differs by day: its
// colour 5, orange at night, is green by day (car-reported 2026-11-18); which index is orange by day is not measured yet
// (hud_probe.sh colours in daylight). Without the file the effect colour is the same day and night.
int g_fxDay = -1;
u8 g_fillDim = 3;  // the context tone: grey (F54; 0x0A, the first choice, is transparent there); hud_mono draws everything in kFill
// Test switches (files in the settings folder, read when the HUD starts; all off by default, the drawing without them is unchanged):
//   hud_convex   the convex pieces of before instead of whole polygons. Whole polygons (hudshapes.h mergePieces, a few calls a picture
//                instead of up to 96, which is what makes the two effects below cheap) are always on since 2026-11-13: the F54 terminal
//                fills them cleanly (hud_probe.sh concave) and the pictures look the same (test switch hud_concave until then).
//   hud_union    "0": overlapping pieces of one tone are not joined (1.4.7's whole polygons: only pieces sharing an edge). Default on
//                since 1.4.8 (issue #12: on a 6WB every lane piece's outline showed inside the arrow).
//   hud_fill     progress fill: from the step's start the maneuver fills with the effect colour from the bottom up, in 8 steps, full
//                at the turn. Range (mib2q-carplay-rgi's bargraph rule): the iPhone's step length (maneuver_step_length), at most
//                the cap; unknown -> the cap. Optional content: "<cap metres> <colour index>", default "300 5".
//                F54 fill colours at night (car, 2026-11-13, hud_probe.sh colours): 0 4 6 7 white, 2 5 11..31 orange, 3 8 grey,
//                1 9 10 nothing (10, the first default, only cut the white away). The BMW navigation uses 4 and 5; day colours unchecked.
//   hud_blink    in the last fifth of that range the maneuver blinks, 600 ms per phase, route colour <-> effect colour: both phases
//                sit in the two picture buffers and SwitchVisibility swaps them, one MOST call a phase.
//   hud_colour   the effect colour index (menu "HUD effects > Effect colour"); else the second number of hud_fill; else 5.
// hud_fill and hud_blink are menu options since 2026-11-13 ("HUD effects").
// Colour indexes are the cluster's palette (F54 at night: 4 white = the route, 3 grey = the context tone, 5 orange; 10 = 0x0A transparent).
bool g_concave, g_fillOn, g_blinkOn;
u32 g_fxCap = 300;
u8 g_fxColour = 5;  // orange (F54), as the BMW navigation uses
// a switch file: present -> true; up to two numbers in it go to a and b
bool readSwitch(const char *name, u32 *a, u32 *b) {
  char path[96];
  snprintf(path, sizeof path, HUD_SWITCHES "%s", name);
  int fd = open(path, 0);
  if (fd < 0)
    return false;
  char t[32];
  long n = read(fd, t, sizeof t - 1);
  close(fd);
  if (n < 0)
    n = 0;
  t[n] = 0;
  u32 *out[2] = { a, b };
  u32 k = 0;
  for (char *q = t; *q && k < 2;) {
    if (*q >= '0' && *q <= '9') {
      u32 v = 0;
      while (*q >= '0' && *q <= '9')
        v = v * 10 + (u32)(*q++ - '0');
      if (out[k])
        *out[k] = v;
      k++;
    } else
      q++;
  }
  return true;
}
// value of one hex digit, -1 if c is not one
int hexv(char c) {
  return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1;
}
// a switch file's first word, lower case ("mini", "6wa"); empty without the file
void readWord(const char *name, char *w, u32 cap) {
  char path[96];
  snprintf(path, sizeof path, HUD_SWITCHES "%s", name);
  w[0] = 0;
  int fd = open(path, 0);
  if (fd < 0)
    return;
  char t[16];
  long n = read(fd, t, sizeof t - 1);
  close(fd);
  u32 k = 0;
  for (long i = 0; i < n && k + 1 < cap; i++) {
    char c = t[i];
    if (c >= 'A' && c <= 'Z')
      c = (char)(c - 'A' + 'a');
    if (c == '-')
      c = '_';  // "6wb-hud" = "6wb_hud" (hud_car, 1.4.0)
    if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_'))
      break;
    w[k++] = c;
  }
  w[k] = 0;
}
// a switch file's numbers (decimal or 0x hex), up to max: how many (-1: no file)
int readNums(const char *name, u32 *v, u32 max) {
  char path[96];
  snprintf(path, sizeof path, HUD_SWITCHES "%s", name);
  int fd = open(path, 0);
  if (fd < 0)
    return -1;
  char t[64];
  long n = read(fd, t, sizeof t - 1);
  close(fd);
  if (n < 0)
    n = 0;
  t[n] = 0;
  u32 k = 0;
  for (char *q = t; *q && k < max;) {
    if (*q >= '0' && *q <= '9') {
      u32 x = 0;
      if (q[0] == '0' && (q[1] == 'x' || q[1] == 'X'))
        for (q += 2; hexv(*q) >= 0; q++)
          x = x << 4 | (u32)hexv(*q);
      else
        while (*q >= '0' && *q <= '9')
          x = x * 10 + (u32)(*q++ - '0');
      v[k++] = x;
    } else
      q++;
  }
  return (int)k;
}
void logBox(const char *why) {
  char m[160];
  if (g_boxMode == kBoxFit)
    snprintf(m, sizeof m, "CarPlayMenu: HUD: picture box (%d,%d)-(%d,%d) (%s)", g_box.x0, g_box.y0, g_box.x1, g_box.y1, why);
  else
    snprintf(m, sizeof m, "CarPlayMenu: HUD: picture box %s (%s)",
             g_boxMode == kBoxMini ? "MINI (35,15)-(85,65)" : "6WA (70,20)-(170,120)", why);
  if (g_log)
    logT(m);
}
// hud_inst (ghackt, issue #1): "<drawn on> [<copy to>]", e.g. "0 2" (82/00, copies to 82/02), "2" (82/02 only), "0" (no copies)
// 1.4.0: "Car and HUD type" (main menu since 1.4.2; cpm.cpp writes the switch file hud_car): the car's cluster / HUD chosen in the menu
// instead of the guesses. It only stands in for what detection decides; hud_layout, hud_box / hud_box_6wa and hud_inst still decide
// over it. Words: "auto" (or no file), "6wa", "6wb", "6wb_hud", "mini".
//   6wa      BMW 6WA cluster, or an analog cluster with a windscreen HUD (issue #27): the BMW box (not the MINI one, even when the
//            unit carries the MINI layout package), the 6WA layout, the terminal and copies as detected
//   6wb      BMW 6WB cluster without a windscreen HUD: the 6WB layout, no copies to 82/02
//   6wb_hud  BMW 6WB cluster with a windscreen HUD (issues #2 / #25 / #26): the 6WB layout, drawn on 82/00, copies to 82/02
//   mini     MINI: the MINI box, the 6WA layout (a MINI cluster is not a 6WB), the terminal and copies as detected
//   mini_hud MINI with a head-up display (1.5.3, ghackt/Carplay-advanced-installer issue #45: MINI F56 with the factory HUD, HMI
//            ID5_2103-520-2051A Build 37, HUD-only, "MINI" chosen and the HUD still dark). As "mini", and every drawing call also
//            goes to the other HUDTerminal whenever the registry has one, without waiting for the navigation's set-up of it. Which
//            terminal is the HUD on a MINI is only known from the F54's firmware (82/00 "FB_HUD_Terminal_hud", 82/02
//            "FB_HUD_Terminal_kombi"); the F56 of issue #41 (no HUD) had 82/00 alone and showed it in its cluster. So both get the
//            picture: drawn on 82/00 (on 82/02 when it is the only one, as detected), copied to the other, with that one's own
//            handles once a set-up gave them.
enum { kCarAuto = 0, kCar6wa, kCar6wb, kCar6wbHud, kCarMini, kCarMiniHud };
int g_car = kCarAuto;
bool carMini() {  // a MINI, with or without a HUD
  return g_car == kCarMini || g_car == kCarMiniHud;
}
// v1.9.10 MINI port (shinjy0720/MINI-Custom-App-Installer, by permission; the owner, 2026-12-13): a MINI with one display for the
// arrows (the menu's "MINI": an analogue cluster with a HUD, or no HUD) gets what that build draws there in a car with this build's
// pictures (its picture buffer 120 x 72, the size of the 6WB HUD's picture cell 31/32): the turn pictures
// at the HUD's own pixels (miniPicture), the lanes in the lane cells 9 / 10 under it (184 x 17, drawn at y 73..89 as the 6WB HUD's
// 35 / 36; miniLaneDraw), the distance bar (miniBar), the BMW navigation's texts over ours drawn again (onData), and the position
// screen without a route (addrOn: the compass in the picture cell, its tape in the lane cells). "MINI + HUD" (a digital cluster and
// a HUD): as before. v1.9.11 (the owner, 2026-12-13, as that build): the car type alone, also when the picture buffer gives no size
// (that build's notes: an analogue MINI with a HUD may not answer); only a size answered and not 120 x 72 keeps the old drawing.
// Not tried on a MINI.
u32 g_fitW, g_fitH;  // the picture buffer's size as fitBox saw it (0: no answer)
bool g_mbShown;  // miniBar: the bar shown
bool g_mbRange;  // v2.7: and its range set
int g_mbVal;
bool miniHud() {
  return g_car == kCarMini && (!g_fitW || (g_fitW == 120 && g_fitH == 72));
}
// v2.7: a HUD with a small picture buffer and lane cells under it: a MINI's (120 x 72) or a 6WA's (126 x 77, waPoly)
bool smallHud() {
  return miniHud() || waPoly();
}
const char *carName() {
  return g_car == kCar6wa ? "BMW 6WA cluster" : g_car == kCar6wb ? "BMW 6WB cluster" : g_car == kCar6wbHud ? "BMW 6WB cluster + HUD"
       : g_car == kCarMini ? "MINI" : g_car == kCarMiniHud ? "MINI + HUD" : "automatic";
}
bool g_auto6wb, g_autoLearn;  // v1.9.06: Other (automatic) found a 6WB; the switch hud_auto_learn (fixedHandles)
void readCar() {
  char w[12];
  readWord("hud_car", w, sizeof w);
  g_car = kCarAuto;
  if (wordIs(w, "6wb_hud") || wordIs(w, "6wbhud"))
    g_car = kCar6wbHud;
  else if (wordIs(w, "6wb"))
    g_car = kCar6wb;
  else if (wordIs(w, "6wa"))
    g_car = kCar6wa;
  else if (wordIs(w, "mini_hud") || wordIs(w, "minihud"))  // before "mini": wordIs matches a prefix
    g_car = kCarMiniHud;
  else if (wordIs(w, "mini"))
    g_car = kCarMini;
  hudh::pairCheck() = carMini();  // v1.9.09 MINI port: picture pairs checked (hudhandles.h)
  char al[4];
  readWord("hud_auto_learn", al, sizeof al);  // v1.9.06 (see fixedHandles): only ever turns it on (the tests set it themselves)
  if (al[0])
    g_autoLearn = true;
  if (g_car != kCarAuto && g_log) {
    char m[120];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: car type %s (menu: Car and HUD type, switch hud_car)", carName());
    logT(m);
  }
}
// v1.6.03 (CPA_own, car 2026-12-03/04: the BMW navigation rebuilt its cluster layout at the night switch with new handles, 38-43;
// they were learnt and kept in hud_handles, and every later start drew into a 0 x 0 picture: no arrow, no lanes). With the car type
// set to a 6WB in the menu the handles are the 6WB profile's, measured cell by cell in this car: panel 0x17, texts 0x1a-0x1c,
// pictures 0x1f/0x20, bar 0x35, the same on both terminals. Nothing is learnt from the navigation's set-up, nothing kept, and a kept
// map is not read (the installer removes it). "Automatic" and the other car types learn as before.
// v1.9.06 (the owner, 2026-12-11: "I took it for granted that Automatic and 6WB do the same"): the menu's "Other (automatic)" (the
// word auto, as before) once the cluster is found to be a 6WB (use6wb) is the menu's 6WB: the fixed handles, the lane cells, the
// route's distance bar, the time left, the departure line and the position screen. A cluster found to be a 6WA after all (use6wa)
// goes back to learning. The other car types as before. The switch file hud_auto_learn (any content) keeps "Other (automatic)"
// learning on a 6WB as up to v1.9.05 (a 6WB whose cells are not this car's; and the older tests' fake clusters).
bool fixedHandles() {
  return g_car == kCar6wb || g_car == kCar6wbHud || g_auto6wb;
}
void readInst() {
  u32 in[2];
  int ni = readNums("hud_inst", in, 2);
  g_optNoHud = !g_noSides && optOff("hud_side_off");
  g_optNoClus = !g_noSides && optOff("cluster_side_off");
  if (ni < 0 && g_optNoHud && (g_car == kCar6wb || g_car == kCar6wbHud || g_car == kCarAuto)) {  // v3.0: a 6WB: as without a HUD
    g_mirrorFixed = 1;
    g_mirror = 0;
    if (g_car != kCarAuto) {
      g_inst = 0;
      g_instFixed = 1;
    }
    if (g_log)
      logT("CarPlayMenu: HUD: v3.0: nothing on the HUD (Show on the HUD off)");
    return;
  }
  if (ni < 0 && g_car == kCar6wbHud) {  // the menu's car type, when no hud_inst decides
    g_inst = 0;
    g_instFixed = 1;
    g_mirrorFixed = 1;
    g_mirror = 1;
    if (g_log)
      logT("CarPlayMenu: HUD: drawing on HUDTerminal 82/00, copies to 82/02 (car type BMW 6WB cluster + HUD)");
    return;
  }
  if (ni < 0 && g_car == kCar6wb) {
    g_mirrorFixed = 1;
    g_mirror = 0;
    if (g_log)
      logT("CarPlayMenu: HUD: no copies to the other terminal (car type BMW 6WB cluster, no HUD)");
    return;
  }
  if (ni < 0 && g_car == kCarMiniHud) {  // 1.5.3 (issue #45): the terminal drawn on as detected, copies whenever there is another
    g_mirrorFixed = 1;
    g_mirror = 1;
    if (g_log)
      g_log("CarPlayMenu: HUD: drawing on HUDTerminal 82/00 (82/02 if it is the only one), copies to the other one whenever the "
            "registry has it (car type MINI + HUD)");
    return;
  }
  if (ni >= 1 && slotOf((u8)in[0]) >= 0 && in[0] < 256) {
    g_inst = (u8)in[0];
    g_instFixed = 1;
    g_mirrorFixed = 1;
    g_mirror = ni >= 2 && in[1] != in[0] && slotOf((u8)in[1]) >= 0;
    logf1("CarPlayMenu: HUD: drawing on HUDTerminal 82/%02x, copies to the other terminal %u (switch hud_inst)", g_inst, g_mirror);
  } else if (ni >= 0 && g_log)
    logT("CarPlayMenu: HUD: hud_inst: only 0 and 2 are known terminals, ignored");
}
// 1.5.2 (issue #41, see g_tx): switch hud_tx "0" / "4" (fixed) or "auto"; automatic: the 4 kept in hud_tx_found, else 0. Also read
// by libcpprobe's clear (probe.cpp), so it draws with the type the sender used.
const char *const kTxFound = HUD_SWITCHES "hud_tx_found";
void readTx() {
  char w[8];
  readWord("hud_tx", w, sizeof w);
  g_txFixed = 0;
  g_tx = 0;
  g_txKept = 0;
  if ((w[0] == '0' || w[0] == '4') && !w[1]) {
    g_txFixed = 1;
    g_tx = (u32)(w[0] - '0');
    logf1("CarPlayMenu: HUD: transmission type %u (switch hud_tx)", g_tx);
    return;
  }
  if (w[0] && !wordIs(w, "auto") && g_log)
    g_log("CarPlayMenu: HUD: hud_tx: only 0, 4 or auto are known, ignored (automatic)");
  u32 k = 0;
  int fd = open(kTxFound, 0);
  if (fd >= 0) {
    char t[8];
    long n = read(fd, t, sizeof t - 1);
    close(fd);
    if (n > 0 && t[0] == '4')
      k = 4;
  }
  if (k == 4) {
    g_tx = 4;
    g_txKept = 4;
  }
  if (g_log)
    g_log(k == 4 ? "CarPlayMenu: HUD: transmission type 4 (automatic, kept in hud_tx_found: this terminal took 4 before)"
                 : "CarPlayMenu: HUD: transmission type 0 (automatic: 4 if the terminal refuses 0 with code 41; hud_tx fixes it)");
}
// 1.5.4 (ghackt issue #44): hud_street_max, hud_street_ruler (composeStreet). v1.8.03 (the owner): hud_next (Setup > Show the
// next turn) and hud_street_fit (Setup > Shorten long street names) taken out, the rows and what they did; old files are ignored.
extern bool g_streetRuler;
extern u32 g_streetMax;
void readStreetSwitches() {
  u32 mx = 0;
  g_streetMax = 0;
  if (readNums("hud_street_max", &mx, 1) == 1) {
    if (mx >= 6 && mx <= 64) {
      g_streetMax = mx;
      logf1("CarPlayMenu: HUD: the street fitted to %u half-width characters (switch hud_street_max)", mx);
    } else
      logf1("CarPlayMenu: HUD: hud_street_max %u: 6..64 only, ignored", mx);
  }
  g_streetRuler = readSwitch("hud_street_ruler", 0, 0);
  if (g_streetRuler && g_log)
    g_log("CarPlayMenu: HUD: street ruler: 1234567890... instead of the street (switch hud_street_ruler; the last digit seen whole "
          "goes into hud_street_max)");
  // CPA_own v1.5: upstream's "Large lane arrows" (hud_lanes_large) is left out: the lanes are ours on a 6WB (hudart.h).
}
void chooseBox() {
  readCar();
  readTx();
  readTextEnc();
  readBox2();
  readLineWidths();
  {
    char sw[8];
    readWord("hud_street", sw, sizeof sw);
    if (sw[0] == 'r') {
      g_streetDesc = false;
      if (g_log)
        logT("CarPlayMenu: HUD: street line: road names only (switch hud_street road)");
    }
  }
  int mono = open("/var/opt/hmi/data/rw/carplaymenu/hud_mono", 0);
  if (mono >= 0) {
    close(mono);
    g_fillDim = 4;
  }
  u32 cap = g_fxCap, col = g_fxColour, day = 0;
  g_concave = true;  // v1.3: hud_convex, hud_fill and hud_blink removed (they kept the new pictures off); their files are ignored
  if (readSwitch("hud_convex", 0, 0))
    logf1("CarPlayMenu: HUD: v1.3: switch hud_convex ignored (removed: the new pictures need concave polygons)", 0);
  {
    u32 un = 1;
    readNums("hud_union", &un, 1);
    unionOn() = un != 0;
  }
  g_fillOn = readSwitch("hud_fill", &cap, &col);
  g_blinkOn = readSwitch("hud_blink", 0, 0);  // the menu writes "1": no colour in it
  if (g_fillOn)
    logT("CarPlayMenu: HUD: v1.3: switch hud_fill ignored (removed with the HUD effects menu: it kept the new pictures off)");
  if (g_blinkOn)
    logT("CarPlayMenu: HUD: v1.3: switch hud_blink ignored (removed with the HUD effects menu: it kept the new pictures off)");
  g_fillOn = g_blinkOn = false;
  readSwitch("hud_colour", &col, 0);
  if (cap >= 50 && cap <= 5000)
    g_fxCap = cap;
  if (col < 20)
    g_fxColour = (u8)col;
  if (readNums("hud_colour_day", &day, 1) == 1 && day < 20)
    g_fxDay = (int)day;
  logf1("CarPlayMenu: HUD: test switches concave %u fill %u blink %u", g_concave, g_fillOn, g_blinkOn);
  if (!unionOn())
    logf1("CarPlayMenu: HUD: hud_union 0: overlapping pieces drawn apart (1.4.7)", 0);
  if (g_fillOn || g_blinkOn)
    logf1("CarPlayMenu: HUD: effect cap %u m, colour %u, by day %d", g_fxCap, g_fxColour, (u32)g_fxDay);
  {  // personal build v0.4: how long the camera warning's hold lasts after its last distance bar answer (seconds, 3..1800; else 300)
    u32 bh = 0;
    if (readNums("hud_bar_hold", &bh, 1) == 1 && bh >= 3 && bh <= 1800)
      g_barHoldMs = bh * 1000;
    u32 bt = 0;
    if (readNums("hud_bar_turn", &bt, 1) == 1 && bt >= 5 && bt <= 600)
      g_barTurnMs = bt * 1000;
    u32 ab = 0;
    if (readNums("hud_art_big", &ab, 1) == 1)
      g_artBig = ab ? 1 : 0;
    u32 px = 1;
    if (readNums("hud_px", &px, 1) == 1 && !px) {
      g_pxOn = 0;
      logf1("CarPlayMenu: HUD: every picture scaled as before (switch hud_px %u)", px);
    } else {
      g_pxOn = 1;
      logf1("CarPlayMenu: HUD: v1.6.04: the pictures at the terminals' own pixels (hud_px 0: scaled as before)", 0);
    }
    u32 ar = 1;
    if (readNums("hud_art", &ar, 1) == 1 && !ar) {
      g_artSwitch = 0;
      logf1("CarPlayMenu: HUD: v1.3: the old pictures (switch hud_art %u)", ar);
    }
    if (g_log) {
      char m[220];
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.5: lanes in the picture under the arrow, cluster and HUD; the arrow %s when there are "
               "no lanes (hud_art_big %u)", g_artBig ? "fills the box" : "keeps its size and place", g_artBig);
      logT(m);
    }
    u32 lo = 1;
    if (readNums("hud_log_other", &lo, 1) == 1 && lo <= 2)
      g_logOther = lo;  // v1.0: 1 the function blocks 52, e0 and ab only, 2 all
    u32 bmv = 150;
    if (readNums("hud_bar_move", &bmv, 1) == 1 && bmv <= 2000)
      g_barMoveM = bmv;
    logf1("CarPlayMenu: HUD: v1.0: hud_bar_move %u m; the navigation's position marker hidden", g_barMoveM);
    logf1("CarPlayMenu: HUD: v0.9: street kept for the camera warning's text; the HUD panel hidden and shown again after the warning", 0);
    logf1("CarPlayMenu: HUD: v0.9: other function blocks logged %u (hud_log_other), the registry in full", g_logOther);
    u32 bq = 0;
    if (readNums("hud_bar_quiet", &bq, 1) == 1 && bq >= 1 && bq <= 30)
      g_quietMs = bq * 1000;
    u32 bqm = 0;
    if (readNums("hud_bar_quiet_max", &bqm, 1) == 1 && bqm >= 5 && bqm <= 120)
      g_quietMaxMs = bqm * 1000;
    logf1("CarPlayMenu: HUD: v0.8: after the bar's 0 the picture is drawn at once and again when the BMW texts are quiet %u s (hud_bar_quiet), at most %u s after (hud_bar_quiet_max)",
          g_quietMs / 1000, g_quietMaxMs / 1000);
    u32 tmv = 100, bag = 5;
    if (readNums("hud_tail_move", &tmv, 1) == 1 && tmv <= 2000)
      g_tailMoveM = tmv;
    if (readNums("hud_bar_again", &bag, 1) == 1 && bag <= 60)
      g_againMs = bag * 1000;
    logf1("CarPlayMenu: HUD: v1.1: during the camera warning only the HUD (copies) yields, the cluster goes on; after the 0 drawn when the BMW texts are quiet or the car went %u m (hud_tail_move); once more %u s later (hud_bar_again)",
          g_tailMoveM, g_againMs / 1000);
    logf1("CarPlayMenu: HUD: personal build v3.0 (bugfinderx up to 1.6.4 checked, parts of 1.6.3 in + speed camera warning first: hold up to %u s, a new maneuver waits %u s for the bar, end reason in the log)",
          g_barHoldMs / 1000, g_barTurnMs / 1000);
    logf1("CarPlayMenu: HUD: log: time in front, terminal on each call and answer, copies logged; detailed lines always, up to %u", g_dbgMax);
  }
  // MINI or not: the coded brand first, as the menu decides its layout (brandMini in cpm.cpp; 02 = MINI, 00 BMW .. 05). Many BMW
  // units carry the MINI package too (a BMW F20 with HMI 1607 got the MINI box from it, cluster 6WA, 1.2.12); only without the
  // variable does the MINI layout's presence decide. The switches below, and the measured buffer (measureBox), still come after.
  const char *why;
  const char *br = getenv("HMI_BRAND");
  if (br && br[0] == '0' && br[1] >= '0' && br[1] <= '5' && !br[2]) {
    g_boxMode = br[1] == '2' ? kBoxMini : kBox6wa;
    why = br[1] == '2' ? "HMI_BRAND=02, a MINI" : "HMI_BRAND not MINI, whatever layouts the unit carries";
  } else {
    int f = open("/opt/hmi/data/ro/mini/id5/widget/generated/Spec_State_Merged.pbw", 0);
    if (f < 0)
      f = open("/opt/hmi/ID5/data/ro/mini/id5/widget/generated/Spec_State_Merged.pbw", 0);
    g_boxMode = f >= 0 ? kBoxMini : kBox6wa;
    if (f >= 0)
      close(f);
    why = g_boxMode == kBoxMini ? "a MINI" : "the default";
  }
  if (carMini()) {  // the menu's car type instead of the brand guess (the box switches below still decide over it)
    g_boxMode = kBoxMini;
    why = g_car == kCarMiniHud ? "car type MINI + HUD" : "car type MINI";
  } else if (g_car != kCarAuto) {
    g_boxMode = kBox6wa;
    why = "car type BMW";
  }
  int o = open("/var/opt/hmi/data/rw/carplaymenu/hud_box_6wa", 0);
  if (o >= 0) {
    close(o);
    g_boxMode = kBox6wa;
    g_boxFixed = true;
    why = "switch hud_box_6wa";
  }
  char w[8];
  readWord("hud_box", w, sizeof w);
  u32 bx[4];
  int nb = w[0] >= '0' && w[0] <= '9' ? readNums("hud_box", bx, 4) : 0;
  if (w[0] == 'm' || w[0] == '6') {
    g_boxMode = w[0] == 'm' ? kBoxMini : kBox6wa;
    g_boxFixed = true;
    why = "switch hud_box";
  } else if (nb == 3 && bx[2] >= 10 && bx[2] <= 400 && bx[0] < 1000 && bx[1] < 1000) {
    Box b = { (int)bx[0], (int)bx[1], (int)(bx[0] + bx[2]), (int)(bx[1] + bx[2]) };
    g_box = b;
    g_boxMode = kBoxFit;
    g_boxFixed = true;
    why = "switch hud_box";
  } else if (nb == 4 && bx[2] > bx[0] && bx[3] > bx[1] && bx[2] < 1000 && bx[3] < 1000) {
    Box b = { (int)bx[0], (int)bx[1], (int)bx[2], (int)bx[3] };
    g_box = b;
    g_boxMode = kBoxFit;
    g_boxFixed = true;
    why = "switch hud_box";
  }
  logBox(why);
  u32 hv[8];
  int nh = readNums("hud_hide", hv, 8);
  g_nHide = 0;
  for (int i = 0; i < nh; i++)
    if (hv[i] && hv[i] < 0x100)
      g_hide[g_nHide++] = (u16)hv[i];
  if (g_nHide)
    logf1("CarPlayMenu: HUD: hud_hide: %u handle(s) made invisible on every picture", g_nHide);
  g_comma = readSwitch("hud_comma", 0, 0);
  if (g_comma && g_log)
    logT("CarPlayMenu: HUD: the distance's decimal comma sent as it is (switch hud_comma)");
  readStreetSwitches();
  readInst();
}
// The handles of the terminal drawn on: the 6WA profile (F20, NBT-AAD; also the MINI F54) until the navigation's set-up (hudhandles.h)
// or a map kept from an earlier start gives them, or detectLayout finds the 6WB layout. hBar: the distance bar (known from a set-up only).
u16 hFrame = 1, hStreet = 2, hDist = 3, hUnit = 4, hBufA = 5, hBufB = 6, hBar;
bool g_mapKnown;  // the handles came from a set-up (this start's or a kept one): detectLayout's 6WB handles do not replace them
// The other terminal's handles for its copies (g_mirror): from its own set-up; until then the same numbers.
hudh::Map g_mmap;
bool g_mmapKnown;
// 1.3.9 (issue #26: on a 6WB the windscreen HUD on 82/02 showed the top of the arrow and cut the rest off with a straight line, while
// the cluster on 82/00 showed it whole): the copies' picture is put into its own box of the plane. The 6WB picture lies in
// (66,18)-(166,143) (hudshapes.h wideOne); the copies' AddPolygon points are mapped linearly from there into g_box2:
//   * switch hud_box_2 "<x0> <y0> <x1> <y1>" (plane coordinates), or "full" for the cluster's box unchanged;
//   * else, when 82/02 answers ImageGetSize for its picture buffer with less than the plane (221 x 158), the box fitted into it;
//   * else (82/02 answering the full plane, or nothing) the upper part where that HUD showed the picture: (88,12)-(144,82), the
//     arrow at 56 % of the cluster's size with the same 4:5 proportions, above the line where the photo cut it (about y 90).
// Only on a 6WB, only the copies, only the picture buffers; the cluster's own picture is not touched.
const int kSrcX0 = 66, kSrcY0 = 18;  // the 6WB picture's box (66,18)-(166,143): 100 x 125
Box2 g_box2 = { 88, 12, 144, 82 };
// 1.4.7 (ghackt issue #9: F33 LCI, F32 and a Korean F32 LCI, 6WB with windscreen HUD: "copied arrows look coarse"; their log: the
// copies' box (35,4)-(85,67), half the cluster picture's 100 px): the outlines were 6 px on both, so on the HUD twice as thick next to
// the arrow, and lanes blobby. The copies' SetLineWidth is now scaled with their box (6 x 50 / 100 = 3), at least 1.
//   * switch hud_linewidth: the cluster's outline width (0..20, default 6, JayJay's: "6 looks right, 0x16 far too thick");
//   * switch hud_linewidth_2: the copies' width, fixed (0..20), instead of the scaled one;
//   * switch hud_box_1 "<x0> <y0> <x1> <y1>": the cluster's own picture moved from (66,18)-(166,143) into that box of the plane (6WB),
//     as hud_box_2 does for the copies (the copies still start from the cluster's box: hud_box_2 is independent of it).
// Only on a 6WB; the 6WA, MINI and the full-plane copies (hud_box_2 "full") keep what they had.
u32 g_lw = 3;  // v1.3: ghackt 1.5.1 (issue #24): 3 (was 6); on a 6WB with the new pictures nothing is outlined anyway
int g_lw2 = -1;          // -1: scaled with the copies' box
Box2 g_box1;             // the cluster's picture box in use (x1 == 0: not set); v1.3: box1Ready() works it out
Box2 g_box1Set;          // v1.3: hud_box_1 as the switch file has it (x1 == 0: no file)
bool g_box1Auto;         // v1.3: g_box1 is the automatic one (no hud_box_1): the new pictures only, the old ones stay where they were
bool g_lwLogged;
int g_box2Mode;              // 0 the default, 1 hud_box_2, 2 hud_box_2 "full" (no change), 3 fitted to 82/02's answer
volatile u16 g_mw, g_mh;     // 82/02's picture buffer size (its ImageGetSize answer)
volatile int g_box2Due;      // the box is worked out again (a new answer) before the next copy
bool g_mirrorAsked;          // the size question went to 82/02 this session
const u8 kFill = 4;  // the BMW navigation's colour on 6WA, F54 and 6WB alike (JayJay's 6WB recording: 21B 04 / 0A)
// 6WB: texts in ISO-8859-15 (encoding 01, as verified there; the big distance font has no comma) and the picture moved from the 6WA
// box (70,20)-(170,120) into the plane, centred on x 116 like JayJay's arrows: (66,40)-(166,140) of 221 x 158
bool g_6wb;
// v1.7.06 (CPA_own, the owner 2026-12-06): with the menu's car type 6WB or 6WB + HUD (the fixed cells measured in this car) the
// lanes leave the picture for each terminal's lane cell (cells 35 / 36: the cluster's lane row 283 x 40, the HUD's lane cell 184 x 17
// at y 73..89), and the arrow takes the whole box (the cluster's 158, the HUD's 72; before, 2/3 of it with the lanes under it)
bool laneCellMode() {
  return g_6wb && fixedHandles();
}
// the arrow's square in box b: the whole box (laneCellMode), else 2/3 of its height (v1.3-v1.7.05)
int arrowSide(int bw, int bh) {
  if (laneCellMode())
    return bw < bh ? bw : bh;
  return (bh * 2 + 1) / 3;
}

// a MOST message through DSYSMOSTServer: destination, FBlock, instance, function, OpType, data; tx: the transmission type (0; the
// BMW navigation's HUDTerminal calls use 4, as nbt-android-auto saw on a 6WB, where 0 works too; the HUDTerminal calls pass g_tx,
// 1.5.2). The TXControl variant (1) and its value (0) stay as they are.
// v1.9.12: a call longer than Buf holds (Test: bitmap's C05 calls, up to one MOST High block of 56 KB) in one static byte buffer
// with send's layout, filled under the lock (only that test's thread sends such calls)
const u32 kHugeData = 57344;
u8 g_huge[kHugeData + 64];
void putLe(u8 *o, u32 v, u32 k) {
  for (u32 i = 0; i < k; i++)
    o[i] = (u8)(v >> (8 * i));
}
bool sendHuge(u16 dst, u8 fb, u8 inst, u16 fkt, u8 op, const u8 *d, u32 n, u32 tx) {
  if (n > kHugeData)
    return false;
  lock();
  u8 *o = g_huge;
  putLe(o, g_client, 4);
  putLe(o + 4, tx, 4);
  putLe(o + 8, 1, 4);
  putLe(o + 12, 0, 4);  // transmission, TXControl variant, value
  putLe(o + 16, dst, 2);
  putLe(o + 18, g_self, 2);
  o[20] = fb;
  o[21] = inst;
  putLe(o + 22, fkt, 2);
  o[24] = op;
  o[25] = o[26] = o[27] = 0;
  putLe(o + 28, ++g_sent, 4);
  putLe(o + 32, n, 4);
  memcpy(o + 36, d, n);
  bool ok = requestRaw(kReqProcessMessage, o, 36 + n);
  unlock();
  return ok;
}
bool send(u16 dst, u8 fb, u8 inst, u16 fkt, u8 op, const u8 *d, u32 n, u32 tx = 0) {
  if (!g_registered || !dst || g_listenOnly)  // the HUD-only menu's set-up listener never sends a MOST message (1.4.9)
    return false;
  if (fb == kFBlock && op == kOpStartResultAck && fkt != 0xC04 && sideOff(inst))  // v3.0: the drawing alone, not the size questions
    return true;
  if (n + 64 > sizeof(Buf().b))
    return sendHuge(dst, fb, inst, fkt, op, d, n, tx);
  Buf p;
  p.u32_(g_client);
  p.u32_(tx);
  p.u32_(1);
  p.u32_(0);  // transmission, TXControl variant, value
  p.u16_(dst);
  p.u16_(g_self);
  p.u8_(fb);
  p.u8_(inst);
  p.u16_(fkt);
  p.u8_(op);
  p.u32_(++g_sent);
  p.u32_(n);
  p.bytes(d, n);
  lock();
  bool ok = request(kReqProcessMessage, p);
  unlock();
  return ok;
}
// one of our handles in the other terminal's numbering (its set-up's map; unknown handles stay as they are)
u16 mirrorHandle(u16 h) {
  if (!g_mmapKnown)
    return h;
  const hudh::Map &m = g_mmap;
  return h == hFrame          ? m.frame
         : h == hStreet       ? m.street
         : h == hDist         ? m.dist
         : h == hUnit         ? m.unit
         : h == hBufA         ? m.bufA
         : h == hBufB         ? m.bufB
         : h == hBar && m.bar ? m.bar
                              : h;
}
const u16 kAddPolygonFkt = 0x21D;
// the copies' box from 82/02's picture buffer size: the 4:5 box as large as fits with 1/8 left free, centred. Only constant divisions.
void fitBox2(u32 w, u32 h) {
  int W = (int)(w - (w >> 3)), H = (int)(h - (h >> 3)), dw, dh;
  if (H * 4 <= W * 5) {
    dh = H;
    dw = H * 4 / 5;
  } else {
    dw = W;
    dh = W * 5 / 4;
  }
  g_box2.x0 = ((int)w - dw) >> 1;
  g_box2.y0 = ((int)h - dh) >> 1;
  g_box2.x1 = g_box2.x0 + dw;
  g_box2.y1 = g_box2.y0 + dh;
}
void logBox2(const char *why) {
  char m[160];
  if (g_box2Mode == 2)
    snprintf(m, sizeof m, "CarPlayMenu: HUD: copies' picture as on the cluster (%s)", why);
  else
    snprintf(m, sizeof m, "CarPlayMenu: HUD: copies' picture box (%d,%d)-(%d,%d) of the plane (%s)", g_box2.x0, g_box2.y0, g_box2.x1,
             g_box2.y1, why);
  if (g_log)
    logT(m);
}
// hud_box_2 (read with the other switches)
void readBox2() {
  char w[8];
  readWord("hud_box_2", w, sizeof w);
  u32 b[4];
  int nb = w[0] >= '0' && w[0] <= '9' ? readNums("hud_box_2", b, 4) : 0;
  if (w[0] == 'f') {
    g_box2Mode = 2;
    logBox2("switch hud_box_2");
  } else if (nb == 4 && b[2] > b[0] + 8 && b[3] > b[1] + 8 && b[2] < 1000 && b[3] < 1000) {
    g_box2.x0 = (int)b[0];
    g_box2.y0 = (int)b[1];
    g_box2.x1 = (int)b[2];
    g_box2.y1 = (int)b[3];
    g_box2Mode = 1;
    logBox2("switch hud_box_2");
  }
}
// hud_linewidth, hud_linewidth_2, hud_box_1 (1.4.7; read with the other switches)
void readLineWidths() {
  u32 v[4];
  if (readNums("hud_linewidth", v, 1) == 1 && v[0] <= 20) {
    g_lw = v[0];
    logf1("CarPlayMenu: HUD: cluster outlines %u px (switch hud_linewidth)", g_lw);
  }
  if (readNums("hud_linewidth_2", v, 1) == 1 && v[0] <= 20) {
    g_lw2 = (int)v[0];
    logf1("CarPlayMenu: HUD: copies' outlines %u px (switch hud_linewidth_2)", v[0]);
  }
  if (readNums("hud_box_1", v, 4) == 4 && v[2] > v[0] + 8 && v[3] > v[1] + 8 && v[2] < 1000 && v[3] < 1000) {
    g_box1Set.x0 = (int)v[0];
    g_box1Set.y0 = (int)v[1];
    g_box1Set.x1 = (int)v[2];
    g_box1Set.y1 = (int)v[3];
    g_box1 = g_box1Set;
    char m[120];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: cluster picture box (%d,%d)-(%d,%d) of the plane (switch hud_box_1)", g_box1.x0,
             g_box1.y0, g_box1.x1, g_box1.y1);
    if (g_log)
      logT(m);
  }
}
// v1.3: the cluster's box for the new pictures on every 6WB, so they need no switch: the plane as the cluster answered for its
// picture buffer (else the 6WB plane's 221 x 158); hud_box_1 as set but kept inside that plane (a box past its edge would be cut
// off); without hud_box_1, or with one that leaves too little inside, the largest square of the plane, centred. Logged on a change.
void box1Ready() {
  int W = 221, H = 158;
  if (g_w1f && g_w1f < 1024 && g_h1f && g_h1f < 1024) {
    W = (int)g_w1f;
    H = (int)g_h1f;
  }
  Box2 b = g_box1Set;
  bool set = b.x1 != 0 && !laneCellMode();  // v1.7.08: the 6WB's lane cell mode: the arrow centred in the plane, hud_box_1 not read
  if (set) {
    b.x0 = b.x0 < 0 ? 0 : b.x0;
    b.y0 = b.y0 < 0 ? 0 : b.y0;
    b.x1 = b.x1 > W ? W : b.x1;
    b.y1 = b.y1 > H ? H : b.y1;
    if (b.x1 < b.x0 + 9 || b.y1 < b.y0 + 9)
      set = false;
  }
  if (!set) {
    int sd = W < H ? W : H;
    b.x0 = (W - sd) / 2;
    b.y0 = (H - sd) / 2;
    b.x1 = b.x0 + sd;
    b.y1 = b.y0 + sd;
  }
  bool same = b.x0 == g_box1.x0 && b.y0 == g_box1.y0 && b.x1 == g_box1.x1 && b.y1 == g_box1.y1 && g_box1Auto == !set;
  g_box1 = b;
  g_box1Auto = !set;
  if (same)
    return;
  char m[220];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.3: new pictures in (%d,%d)-(%d,%d) of the %d x %d plane (%s)", b.x0, b.y0, b.x1, b.y1, W,
           H, !g_box1Set.x1 ? "automatic: no hud_box_1" : laneCellMode() ? "centred: hud_box_1 not read in the 6WB's lane cell mode (v1.7.08)"
           : !set ? "automatic: hud_box_1 has too little inside the plane"
           : b.x0 == g_box1Set.x0 && b.y0 == g_box1Set.y0 && b.x1 == g_box1Set.x1 && b.y1 == g_box1Set.y1 ? "switch hud_box_1"
           : "switch hud_box_1, kept inside the plane");
  if (g_log)
    logT(m);
}
// a size answer from 82/02 for its picture buffer: smaller than the plane = the box fitted to it (unless the switch decided)
void mirrorSize(u16 w, u16 h) {
  g_mw = w;
  g_mh = h;
  if (g_box2Mode == 1 || g_box2Mode == 2 || !w || !h || w > 1023 || h > 1023)
    return;
  if (w >= 221 && h >= 158)
    return;  // the full plane: the default box stays
  g_box2Due = 1;
}
// the copies' box worked out from a new size answer, before it is used
void box2Ready() {
  if (laneCellMode()) {  // v1.7.08: the 6WB's lane cell mode: the largest square of 82/02's picture buffer, centred (120 x 72: 24..96)
    int W = g_mw && g_mw < 1024 ? (int)g_mw : 120, H = g_mh && g_mh < 1024 ? (int)g_mh : 72;
    if (W >= 221 && H >= 158)  // the full plane answered: the HUD's buffer measured in this car
      W = 120, H = 72;
    int sd = W < H ? W : H;
    Box2 b = {(W - sd) >> 1, (H - sd) >> 1, ((W - sd) >> 1) + sd, ((H - sd) >> 1) + sd};
    g_box2Due = 0;
    if (g_box2Mode == 4 && b.x0 == g_box2.x0 && b.y0 == g_box2.y0 && b.x1 == g_box2.x1 && b.y1 == g_box2.y1)
      return;
    g_box2 = b;
    g_box2Mode = 4;
    logBox2("centred in the HUD's picture buffer, hud_box_2 not read (v1.7.08)");
    return;
  }
  if (g_box2Due) {
    g_box2Due = 0;
    fitBox2(g_mw, g_mh);
    g_box2Mode = 3;
    logf1("CarPlayMenu: HUD: 82/02's picture buffer is %u x %u", g_mw, g_mh);
    logBox2("fitted to 82/02's picture buffer");
  }
}
// the copies' outline width (1.4.7): hud_linewidth_2, else the cluster's scaled with the copies' box (rounded, at least 1)
u32 lineWidth2() {
  box2Ready();
  u32 w;
  if (g_lw2 >= 0)
    w = (u32)g_lw2;
  else if (g_box2Mode == 2 || !g_lw)
    w = g_lw;
  else {
    int dw = g_box2.x1 - g_box2.x0;
    int v = ((int)g_lw * dw * 2 + 100) / 200;  // round(lw * dw / 100)
    w = v < 1 ? 1 : v > (int)g_lw ? g_lw : (u32)v;
  }
  if (!g_lwLogged) {
    g_lwLogged = true;
    logf1("CarPlayMenu: HUD: outlines %u px on the cluster, %u px on the copies", g_lw, w);
  }
  return w;
}
// AddPolygon points (handle, item, type, count, points) mapped from the 6WB picture's box into box b
void mapPoints(u8 *m, u32 n, const Box2 &b) {
  u32 k = m[5];
  if (6 + 4 * k > n)
    return;
  int dw = b.x1 - b.x0, dh = b.y1 - b.y0;
  for (u32 i = 0; i < k; i++) {
    u8 *p = m + 6 + 4 * i;
    int x = (s16)(p[0] << 8 | p[1]), y = (s16)(p[2] << 8 | p[3]);
    x = b.x0 + (x - kSrcX0) * dw / 100;
    y = b.y0 + (y - kSrcY0) * dh / 125;
    x = x < 0 ? 0 : x > 1023 ? 1023 : x;
    y = y < 0 ? 0 : y > 1023 ? 1023 : y;
    p[0] = (u8)(x >> 8);
    p[1] = (u8)x;
    p[2] = (u8)(y >> 8);
    p[3] = (u8)y;
  }
}
// v1.1: the new pictures' points (hudart.h) are in 1/16 of a 6WA box unit, marked by bit 0x4000 of the item number: mapped
// from the 6WA box (70,20)-(170,120) into box b, so the cluster's 158 px box gets them at its own pixels.
// v1.2: the lanes go into the same picture (kArtLane: a lane cell's points in 1/16 of its 34 x 38 cell pixels, the lane's place
// i and count n in the item number), and each terminal places them in its own box b and plane width W: the arrow a square of 2/3 of
// the box's height at its top, centred (kArtBig: the whole box, hud_art_big with no lanes), the lanes in the rest under it across
// the whole plane, a cell min(11/12 of that height, W/5, W/n), at the box's bottom. The item number left is the low 7 bits.
const u16 kArtFine = 0x4000, kArtLane = 0x2000, kArtBig = 0x1000;
bool fineMsg(const u8 *m, u32 n) {
  return n >= 6 && (m[2] & 0x40);
}
__attribute__((noinline)) u32 div608(u32 v) {  // rounded: v / 608 (a lane cell's 38 px in 1/16)
  return (v + 304) / 608;
}
__attribute__((noinline)) u32 div1600(u32 v) {  // rounded: v / 1600 (the 6WA box's 100 units in 1/16)
  return (v + 800) / 1600;
}
// v1.4: the lanes in square boxes of a sixth of the plane's width (at most a third of the box's height), at most 6, centred on the
// plane, at the box's foot; each lane's arrow a pixel smaller than its box, on its floor. The arrow above them keeps the rest of the
// height whatever the lanes (the HUD's 72: 51), centred; whole: the cluster with its lane row (hud_lane_row 1), the arrow fills
// the box. A box's separator or dots: in 1/16 of its 38 units (the box's side), the fields swapped (laneItem).
int laneBoxSide(const Box2 &b, int W) {
  int c = W / 6, c3 = (b.y1 - b.y0) / 3;
  if (c > c3)
    c = c3;
  return c < 4 ? 4 : c;
}
// CPA_own v1.5 car test (2026-12-01, the owner's choice): the picture as v1.3 drew it. The arrow a square of 2/3 of the box's
// height at its top, centred, whatever the lanes; the lanes in the rest under it, a cell min(11/12 of that height, W/5, W/n), so
// fewer lanes are drawn larger (v1.4's fixed sixth of the width made them small). The boxes, colours and dots of v1.4 stay.
int laneCellV13(const Box2 &b, int W, int nb) {
  int bh = b.y1 - b.y0, side = (bh * 2 + 1) / 3;
  int c = (bh - side) * 11 / 12, w5 = W / 5;
  if (c > w5)
    c = w5;
  while (c > 4 && c * nb > W)
    c--;
  return c < 4 ? 4 : c;
}
// v1.6: the pictures drawn at a terminal's own pixels (hudartpx.h, tools/hud_art_px.py). Scaling one drawing here rounded its
// points per terminal (a straight arrow's head not a mirror image of itself, notches at bends, gaps left as dots on the HUD). A
// terminal whose arrow square is exactly art::px::kSide (105: the cluster's 158 px box; 48: the HUD's 72 px box) gets that size's
// polygon, its corners on whole pixels, instead; so does a lane cell exactly art::px::kLaneH high (43 / 21: up to 5 lanes). Every
// other size (another box, 6 to 8 lanes, hud_art_big) is scaled as before. artSend names the polygon's slot in g_pxSlot for the
// call; the exit number's polygons are offsets from the ring's centre (g_pxRb). Returns the message's new length, 0: scaled.
// Switch hud_px 0: off.
int g_pxSlot = -1, g_pxRb = -1;
bool g_pxMx;
// v1.6.05: the slots keep the cluster's, the HUD's and the scaled drawing's polygon counts equal, so the terminal with fewer gets its
// last polygon again (hud_art_px.py "the repeat: the same points again"): such a repeat (the slot before has the same points for
// this terminal) is not sent to it. The same pixels, fewer calls.
bool g_pxRepeat;
u32 mapFine(u8 *m, u32 n, const Box2 &b, int W, bool whole = false) {
  g_pxRepeat = false;
  u16 it = (u16)(m[2] << 8 | m[3]);
  m[2] = 0;
  m[3] = (u8)(it & 0x7f);
  u32 k = m[5];
  if (6 + 4 * k > n)
    return 0;
  int pxA = 0, pxLeft = 0, pxC = 0;  // a lane's cell for the pixel pictures: its height, left edge and pitch
  int bw = b.x1 - b.x0, bh = b.y1 - b.y0;
  int c = laneBoxSide(b, W);  // the lane row's (v1.4); the picture's cells are laneCellV13, by the count
  int side = arrowSide(bw, bh);  // v1.5 car test: v1.3's arrow (v1.4 / first v1.5: bh - c - 1); v1.7.06: the whole box
  if (side > bw)
    side = bw;
  int x0, y0, sx, sy;  // a point: x0 + (x * sx + d / 2) / d, d = 1600 (the arrow) or 38 * 16 (a lane cell, a lane's box)
  bool lane = it & kArtLane;
  if (!lane) {
    if ((it & kArtBig) || whole) {
      int s = bw < bh ? bw : bh;
      x0 = b.x0 + (bw - s) / 2;
      y0 = b.y0;
      sx = sy = s;
    } else {
      x0 = (b.x0 + b.x1 - side) / 2;
      y0 = b.y0;
      sx = sy = side;
    }
  } else {
    int i = (it >> 10) & 7, nb = ((it >> 7) & 7) + 1;
    bool box = i >= nb;  // a box's own drawing: the count in the first field, the box in the second (laneItem)
    if (box) {
      int j = nb - 1;
      nb = i;
      i = j;
    }
    c = laneCellV13(b, W, nb);
    // v1.5.02: centred under the arrow's box (hud_box_1 (37,0)-(195,158) put them 5-6 px left of it), kept on the plane
    int lx = (b.x0 + b.x1 - c * nb) / 2;
    if (lx + c * nb > W)
      lx = W - c * nb;
    if (lx < 0)
      lx = 0;
    int left = lx + i * c;
    if (box) {  // the box itself
      x0 = left;
      y0 = b.y1 - c;
      sx = sy = c;
    } else {
      int a = c - 1;
      x0 = left + (c - a * art::kLaneW / art::kLaneH) / 2;
      y0 = b.y1 - a;
      sx = sy = a;
      pxA = a;
      pxLeft = left;
      pxC = c;
    }
  }
  if (g_pxSlot >= 0 && g_pxOn && (lane ? pxA > 0 : !((it & kArtBig) || whole))) {
    int z = -1;
    for (int j = 0; j < 2; j++)
      if (lane ? pxA == art::px::kLaneH[j] : side == art::px::kSide[j])
        z = j;
    const art::px::Slot &sl = art::px::kSlot[g_pxSlot];
    if (z >= 0 && sl.n[z] >= 3 && sl.n[z] <= kPolyPts) {
      g_pxRepeat = g_pxSlot > 0 && art::px::kSlot[g_pxSlot - 1].at[z] == sl.at[z] && art::px::kSlot[g_pxSlot - 1].n[z] == sl.n[z];
      const short *pp = (z ? art::px::kPts1 : art::px::kPts0) + 2 * sl.at[z];
      int wd = lane ? art::px::kLaneW[z] : side;
      int ox = lane ? pxLeft + (pxC - wd) / 2 : (b.x0 + b.x1 - side) / 2, oy = lane ? b.y1 - pxA : b.y0;
      int ax = 0, ay = 0;
      bool mx = g_pxMx;
      if (g_pxRb >= 0 && !lane) {  // an exit number: never mirrored, at the ring's centre (the mirrored ring's)
        const unsigned char *cc = art::px::kRbCentre[g_pxRb] + 3 * z;
        ax = mx ? cc[2] : cc[0];
        ay = cc[1];
        mx = false;
      }
      u32 pk = sl.n[z];
      m[5] = (u8)pk;
      for (u32 i = 0; i < pk; i++) {
        int x = pp[2 * i] + ax, y = pp[2 * i + 1] + ay + oy;
        x = (mx ? wd - 1 - x : x) + ox;
        x = x < 0 ? 0 : x > 1023 ? 1023 : x;
        y = y < 0 ? 0 : y > 1023 ? 1023 : y;
        u8 *p = m + 6 + 4 * i;
        p[0] = (u8)(x >> 8);
        p[1] = (u8)x;
        p[2] = (u8)(y >> 8);
        p[3] = (u8)y;
      }
      static bool said[2][2];
      if (!said[z][lane ? 1 : 0]) {
        said[z][lane ? 1 : 0] = true;
        logf1(lane ? "CarPlayMenu: HUD: v1.6: the lanes at this terminal's own pixels (cells %u px high)"
                   : "CarPlayMenu: HUD: v1.6: the arrow at this terminal's own pixels (%u px)", (u32)(lane ? pxA : side));
      }
      return 6 + 4 * pk;
    }
  }
  for (u32 i = 0; i < k; i++) {
    u8 *p = m + 6 + 4 * i;
    int x = (s16)(p[0] << 8 | p[1]), y = (s16)(p[2] << 8 | p[3]);
    if (!lane) {
      x -= 70 * art::kF;
      y -= 20 * art::kF;
    }
    static_assert(art::kLaneH * 16 == 608, "a lane cell's height in 1/16");
    // unsigned and in separate branches: each a division by a constant (one shared division by a variable would need
    // __aeabi_idiv, which the car's libc lacks)
    u32 ux = x < 0 ? 0 : (u32)x, uy = y < 0 ? 0 : (u32)y;
    if (lane) {
      ux = div608(ux * (u32)sx);
      uy = div608(uy * (u32)sy);
    } else {
      ux = div1600(ux * (u32)sx);
      uy = div1600(uy * (u32)sy);
    }
    x = x0 + (int)ux;
    y = y0 + (int)uy;
    x = x < 0 ? 0 : x > 1023 ? 1023 : x;
    y = y < 0 ? 0 : y > 1023 ? 1023 : y;
    p[0] = (u8)(x >> 8);
    p[1] = (u8)x;
    p[2] = (u8)(y >> 8);
    p[3] = (u8)y;
  }
  return 0;
}
// v1.2: each terminal's plane width for the lanes: the cluster's 0x1F as it answered (else the 6WB plane's 221), the copies' picture
// buffer as 82/02 answered (else their box centred: twice its left edge plus its width)
int planeW1() {
  return g_w1f && g_w1f < 1024 ? (int)g_w1f : 221;
}
int planeW2() {
  return g_mw && g_mw < 221 ? (int)g_mw : g_box2.x0 * 2 + (g_box2.x1 - g_box2.x0);
}
// 1.5.0 (issue #16): after a box's mapping (hud_box_1 on the cluster: 1.6 px a unit there; the copies' box: 0.7 px a unit on the
// HUD), points that fell together, spikes and half-pixel teeth (a triangle of half a square pixel or less) out, so a scaled outline
// has no bumps. Filled (type 3) and the closed outline (type 2, its first point again at the end, put back). The new length, or n
// unchanged when there is nothing to clean or too little would be left.
const u32 kPolyMsg = 6 + 4 * (kPolyPts + 1);  // the largest AddPolygon (a whole polygon's outline): 394 bytes
u32 cleanMapped(u8 *m, u32 n) {
  u32 k = m[5];
  if (n < 6 + 4 * k || k < 4 || k > kPolyPts + 1 || (m[4] != 2 && m[4] != 3))
    return n;
  static Pt q[kPolyPts + 1];
  for (u32 i = 0; i < k; i++)
    q[i] = Pt{ (s16)(m[6 + 4 * i] << 8 | m[7 + 4 * i]), (s16)(m[8 + 4 * i] << 8 | m[9 + 4 * i]) };
  bool closed = m[4] == 2;
  u32 c = k;
  if (closed) {
    if (!samePt(q[0], q[c - 1]))
      return n;
    c--;
  }
  for (bool ch = true; ch && c > 3;) {
    ch = false;
    c = tidy(q, c);
    for (u32 i = 0; i < c && c > 3; i++)
      if (triAt(q, c, i) <= 1) {
        dropPt(q, c, i);
        ch = true;
        break;
      }
  }
  if (c < 3)
    return n;
  u32 out = closed ? c + 1 : c;
  m[5] = (u8)out;
  for (u32 i = 0; i < out; i++) {
    const Pt &p = q[i < c ? i : 0];
    m[6 + 4 * i] = (u8)((u16)p.x >> 8);
    m[7 + 4 * i] = (u8)p.x;
    m[8 + 4 * i] = (u8)((u16)p.y >> 8);
    m[9 + 4 * i] = (u8)p.y;
  }
  return 6 + 4 * out;
}
// one AddPolygon copy (handle, item, type, count, points): its points mapped from the 6WB picture's box into g_box2
void box2Points(u8 *m, u32 n) {
  box2Ready();
  if (g_box2Mode == 2)
    return;
  mapPoints(m, n, g_box2);
}
// v0.7: which picture buffer each terminal shows, from the answers to Visibility (204) and SwitchVisibility (20E) of anyone:
// a change is logged in the camera window (who asked, and what is shown now), so a picture that comes back without being drawn
// can be told from one we drew. 1 shown, 0 hidden, -1 not known.
int g_vis[2][2] = {{-1, -1}, {-1, -1}};
void visSeen(u8 inst, u16 fkt, u8 op, const u8 *p, u32 len) {
  int sl = slotOf(inst);
  if (sl < 0 || op != kOpResultAck || (fkt != 0x204 && fkt != 0x20E) || len < 32)
    return;
  u32 dn = rd32(p + 28);
  if (32 + dn > len)
    return;
  const u8 *d = p + 32;
  u16 src = rd16(p + 14), dst = rd16(p + 12);
  int a = g_vis[sl][0], b = g_vis[sl][1];
  u16 ba = sl == slotOf(g_inst) ? hBufA : mirrorHandle(hBufA), bb = sl == slotOf(g_inst) ? hBufB : mirrorHandle(hBufB);
  auto idx = [ba, bb](u16 h) { return h == ba ? 0 : h == bb ? 1 : -1; };
  if (fkt == 0x204 && dn >= 3) {
    int i = idx((u16)(d[0] << 8 | d[1]));
    if (i < 0)
      return;
    g_vis[sl][i] = d[2] ? 1 : 0;
  } else if (fkt == 0x20E && dn >= 4) {
    int i = idx((u16)(d[0] << 8 | d[1])), j = idx((u16)(d[2] << 8 | d[3]));
    if (i < 0 && j < 0)
      return;
    if (i >= 0)
      g_vis[sl][i] = 0;
    if (j >= 0)
      g_vis[sl][j] = 1;
  } else
    return;
  if ((a != g_vis[sl][0] || b != g_vis[sl][1]) && camWindow() && verbose() && g_dbg < g_dbgMax) {
    g_dbg++;
    char m[200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: picture shown on 82/%02x now: %u %s, %u %s (fkt %03x answered to %04x%s)", inst, ba,
             g_vis[sl][0] < 0 ? "?" : g_vis[sl][0] ? "on" : "off", bb, g_vis[sl][1] < 0 ? "?" : g_vis[sl][1] ? "on" : "off", fkt,
             dst == g_self ? src : dst, dst == g_self ? ", ours" : ", not ours");
    logT(m);
  }
}
// only the answer for the copies' picture buffer counts
void mirrorAnswer(u16 h, u16 w, u16 ht) {
  if (h == mirrorHandle(hBufA))
    mirrorSize(w, ht);
  if (h == 0x2c || h == 0x2d) {  // v2.3: the bitmap's cells (hudbg.h bgAskCells)
    g_bgCellW[h - 0x2c] = w;
    g_bgCellH[h - 0x2c] = ht;
  }
  if (h == 0x27) {  // v2.4
    g_bgCellW[2] = w;
    g_bgCellH[2] = ht;
  }
  if (h == 0x28) {  // v3.0
    g_gearCellW = w;
    g_gearCellH = ht;
  }
}
// the other terminal's host while it gets copies (g_mirror), else 0
// v1.3: copies to a second terminal (a 6WB with its windscreen HUD on 82/02), whatever the camera warning says
bool hasCopies() {
  int sl = slotOf(g_inst);
  return g_mirror && sl >= 0 && g_hostOf[1 - sl];
}
// v1.3: the worker's step while the camera warning holds: true = draw nothing this tick (one terminal only), logged once a warning
bool waitAll(bool heldNow) {
  if (!heldNow || hasCopies())
    return false;
  if (g_bgWa) {  // v2.6: the 6WA's bitmap out of the warning's way, drawn again after it
    bgHide(false);
    g_bgDirty = true;
  }
  static u32 saidOne;
  if (saidOne != g_barSince && g_log) {
    saidOne = g_barSince;
    logT("CarPlayMenu: HUD: v1.3: no HUD copies here: the whole CarPlay drawing waits for the speed camera warning");
  }
  return true;
}
u16 mirrorHost() {
  if (held())  // v1.1: the HUD yields to the camera warning, the cluster goes on
    return 0;
  int sl = slotOf(g_inst);
  return g_mirror && sl >= 0 ? g_hostOf[1 - sl] : 0;
}
// Every drawing call goes to the terminal drawn on and, while g_mirror, to the other one with its handles: all of them start with a
// handle, SwitchVisibility (20E) with two. Not the size question (C04): its answer steers this terminal only. primary: only here.
// v1.1: the sizes the terminals answered (C04 to the map test, or to the plugin's own questions), per terminal slot and cell 0x00..0x3f
volatile u16 g_cellW[2][64], g_cellH[2][64];
void cellSized(u8 inst, const u8 *p, u32 len) {
  int sl = slotOf(inst);
  if (len < 32 || sl < 0)
    return;
  u32 dn = rd32(p + 28);
  const u8 *dd = p + 32;
  if (dn < 6 || 32 + dn > len)
    return;
  u16 h = (u16)(dd[0] << 8 | dd[1]);
  const u8 *z = dd + (dn >= 7 ? 3 : 2);
  int w = z[0] << 8 | z[1], ht = z[2] << 8 | z[3];
  if (h >= 64 || w <= 0 || ht <= 0 || w > 1023 || ht > 1023)
    return;
  bool news = g_cellW[sl][h] != w || g_cellH[sl][h] != ht;
  g_cellW[sl][h] = (u16)w;
  g_cellH[sl][h] = (u16)ht;
  if (news) {
    char m[120];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.1 cell 0x%02x on 82/%02x is %d x %d", h, inst, w, ht);
    logT(m);
  }
}
// tx: the transmission type, kTxInUse = g_tx (1.5.2, issue #41; the copies go with the same type).
const u32 kTxInUse = ~0u;
bool call(u16 fkt, const u8 *d, u32 n, bool primary = false, u32 tx = kTxInUse) {
  if (!g_registered || !g_host)
    return false;
  if (waSkips(fkt, d, n))  // v2.6: the 6WA's bitmap has it
    return true;
  if (tx == kTxInUse)
    tx = g_tx;
  const u8 *pd = d;  // what this terminal gets: the cluster's own box (hud_box_1, 6WB) moves its picture's points (1.4.7)
  u32 pn = n;
  bool skipOwn = false, ok = true;
  u16 mh;
  if (fkt == kAddPolygonFkt && g_6wb && g_box1.x1 && n >= 6 && n <= kPolyMsg) {  // 1.5.0: up to the largest (was 300: 73 points)
    u16 b0 = (u16)(d[0] << 8 | d[1]);
    if (b0 == hBufA || b0 == hBufB) {
      static u8 own[kPolyMsg];
      memcpy(own, d, n);
      u32 pxn = 0;  // v1.6: this terminal's own pixel polygon: sent as it is
      if (fineMsg(own, n))
        pxn = mapFine(own, n, g_box1, planeW1());  // v1.1
      else if (!g_box1Auto)
        mapPoints(own, n, g_box1);  // v1.3: the automatic box is for the new pictures only
      pn = pxn ? pxn : cleanMapped(own, n);  // 1.5.0: no bumps from the scaling
      pd = own;
      skipOwn = pxn && g_pxRepeat;  // v1.6.05
    }
  }
  if (skipOwn)
    goto copies;
  dbgOut(fkt, pd, pn, g_inst);
  if (fkt == 0x210 && slotOf(g_inst) >= 0) {
    g_txtPend[slotOf(g_inst)]++;
    g_txtSentMs[slotOf(g_inst)] = nowMs();
  }
  noteSent(fkt, pd, pn);
  ok = send(g_host, kFBlock, g_inst, fkt, kOpStartResultAck, pd, pn, tx);
  if (ok && slotOf(g_inst) >= 0) {  // v1.6: the picture line
    g_picCalls[slotOf(g_inst)]++;
    g_picBytes += pn;
  }
copies:
  mh = primary || fkt == 0xC04 ? 0 : mirrorHost();
  if (mh && n >= 2 && n <= kPolyMsg) {
    static u8 m[kPolyMsg];
    u32 mn = n;
    memcpy(m, d, n);
    u16 h = mirrorHandle((u16)(d[0] << 8 | d[1]));
    m[0] = (u8)(h >> 8);
    m[1] = (u8)h;
    if (fkt == 0x20E && n >= 4) {
      h = mirrorHandle((u16)(d[2] << 8 | d[3]));
      m[2] = (u8)(h >> 8);
      m[3] = (u8)h;
    }
    u16 h0 = (u16)(d[0] << 8 | d[1]);
    // v1.9.16: with the bitmap guidance the HUD gets none of our picture buffers' calls (its cell 44 shows the picture), and
    // without a route an empty distance text (the bitmap has the driving time)
    if (g_bgOn && (h0 == hBufA || h0 == hBufB)) {
      usleep(20000);
      return ok;
    }
    // v2.4: the extended bitmap has a distance bar of its own: the HUD's stays off
    if (g_bgOn && g_bgExt && h0 == 0x35 && (fkt == 0x227 || fkt == 0x229 || fkt == kSetVisibility)) {
      usleep(20000);
      return ok;
    }
    if (fkt == kSetVisibility && h0 == 0x35 && n >= 3)
      g_hudBarOff = !m[2];  // v2.5
    if (g_bgOn && fkt == kSetText && h0 == hDist && n >= 3 && bgNoDistText()) {
      mn = m[2] == 0 ? 5 : 4;
      m[3] = 0;
      m[4] = 0;
    }
    // v2.3 (issue #13): with large cells the picture has the distance: the HUD's own distance and unit stay empty while it shows
    if (fkt == kSetText && (h0 == hDist || h0 == hUnit) && n >= 3) {
      if (bgBigHidesDist()) {
        mn = m[2] == 0 ? 5 : 4;
        m[3] = 0;
        m[4] = 0;
      } else if (n > (m[2] == 0 ? 5u : 4u))
        g_bgDistBlank = false;
    }
    if (fkt == kAddPolygonFkt && g_6wb && n >= 6 && (h0 == hBufA || h0 == hBufB)) {
      u32 pxn = 0;  // v1.6
      if (fineMsg(m, n)) {  // v1.1
        box2Ready();
        if (g_box2Mode == 2)
          pxn = mapFine(m, n, g_box1, planeW1());  // v1.3: hud_box_2 "full": the copies as the cluster's own
        else
          pxn = mapFine(m, n, g_box2, planeW2());
      } else
        box2Points(m, n);
      mn = pxn ? pxn : cleanMapped(m, n);  // 1.5.0: the HUD's 0.7 px a unit made bumps and spikes
      if (pxn && g_pxRepeat) {  // v1.6.05: a repeat for this terminal: not sent
        usleep(20000);
        return ok;
      }
    }
    if (fkt == kSetLineWidth && g_6wb && n == 3 && (h0 == hBufA || h0 == hBufB))
      m[2] = (u8)lineWidth2();  // the copies' outlines scaled with their box (1.4.7, issue #9)
    noteSent(fkt, m, mn);
    dbgOut(fkt, m, mn, instOf(1 - slotOf(g_inst)));  // v0.7: the copies are logged too
    if (fkt == 0x210) {
      g_txtPend[1 - slotOf(g_inst)]++;
      g_txtSentMs[1 - slotOf(g_inst)] = nowMs();
    }
    usleep(5000);
    if (send(mh, kFBlock, instOf(1 - slotOf(g_inst)), fkt, kOpStartResultAck, m, mn, tx)) {
      g_picCalls[1 - slotOf(g_inst)]++;
      g_picBytes += mn;
    }
  }
  usleep(20000);  // like the navigation: one call at a time, no bursts
  return ok;
}
// 1.3.9: the size question for the copies' picture buffer on the other terminal (both forms, transmission 0 and 4, as askSizes)
void askMirrorSize() {
  int sl = slotOf(g_inst);
  if (sl < 0 || !g_hostOf[1 - sl])
    return;
  u16 h = mirrorHandle(hBufA);
  u8 a[3] = { (u8)(h >> 8), (u8)h, 1 };
  for (u32 tx = 0; tx <= 4; tx += 4) {
    send(g_hostOf[1 - sl], kFBlock, instOf(1 - sl), 0xC04, kOpStartResultAck, a, 3, tx);
    send(g_hostOf[1 - sl], kFBlock, instOf(1 - sl), 0xC04, kOpStartResultAck, a, 2, tx);
  }
}
// "Media gestures": AudioMaster VolumeActual Increment (steps > 0) or Decrement, with the number of steps (u8)
bool volume(int steps) {
  u8 n = (u8)(steps > 0 ? (steps > 255 ? 255 : steps) : (-steps > 255 ? 255 : -steps));
  return send(g_amHost, kAudioMaster, 0, kVolumeActual, steps > 0 ? kOpIncrement : kOpDecrement, &n, 1);
}
void be16(u8 *o, u16 v) {
  o[0] = (u8)(v >> 8);
  o[1] = (u8)v;
}
// handle 0 is no instance ("instance 0 is forbidden", the navigation's trace): a text switched off by hud_text_handles
bool callH(u16 fkt, u16 h) {
  if (!h)
    return true;
  u8 d[2];
  be16(d, h);
  return call(fkt, d, 2);
}
bool callHB(u16 fkt, u16 h, u8 b, bool primary = false) {
  if (!h)
    return true;
  u8 d[3];
  be16(d, h);
  d[2] = b;
  return call(fkt, d, 3, primary);
}
bool switchVis(u16 hide, u16 show) {
  u8 d[4];
  be16(d, hide);
  be16(d + 2, show);
  return call(kSwitchVisibility, d, 4);
}
// 1.3.9 (issue #26: Chinese street names showed as "?????" on a 6WB cluster and its HUD): which MOST string coding a 6WB text goes
// in when it does not fit ISO-8859-15 (the coding byte after the handle: 00 UTF-16BE, 01 ISO-8859-15, 02 UTF-8, as in the MOST
// string type). kEncWide16 first (the 6WA's and the MINI's own coding, which showed Cyrillic there), then kEncWide8 if the cluster
// refuses that, then kEncLatin (only what ISO-8859-15 has; the rest left out, never '?'). Latin-only texts keep 01, JayJay's
// verified 6WB coding. Switch hud_text_enc: "auto" (default), "utf16", "utf8", "latin" (fixed, no fallback).
enum { kEncWide16 = 0, kEncWide8 = 1, kEncLatin = 2 };
// 1.3.11 (st1ng issue #27, Korea): Hangul. A cluster or HUD without Hangul in its font may refuse the text or draw nothing. If a
// text with Hangul is refused (within 3 s), the texts go again with Hangul romanized (Revised Romanization, syllable by syllable,
// without the sound changes between syllables; each word capitalised: 강남대로 -> Gangnamdaero). hud_text_enc "roman" always.
volatile int g_roman;        // Hangul romanized
volatile u32 g_hangulMs;     // when the last text with Hangul went out unromanized
volatile u32 g_hangulFrom;   // v2.4: the first one since the last refusal (hangulCar)
// one Hangul syllable (U+AC00..U+D7A3) in Latin letters, into o (at least 8 bytes); its length. Divisions by constants only.
u32 romanSyllable(u32 c, char *o) {
  static const char *const kL[19] = { "g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h" };
  static const char *const kV[21] = { "a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae",
                                      "oe", "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i" };
  static const char *const kT[28] = { "", "k", "k", "k", "n", "n", "n", "t", "l", "k", "l", "l", "l", "l",
                                      "p", "l", "m", "p", "p", "t", "t", "ng", "t", "t", "k", "t", "p", "t" };
  u32 x = c - 0xac00, t = x % 28, v = (x / 28) % 21, l = x / 588, n = 0;
  for (const char *p = kL[l]; *p; p++)
    o[n++] = *p;
  for (const char *p = kV[v]; *p; p++)
    o[n++] = *p;
  for (const char *p = kT[t]; *p; p++)
    o[n++] = *p;
  return n;
}
inline bool isHangul(u32 c) {
  return c >= 0xac00 && c <= 0xd7a3;
}
volatile int g_encStep;      // auto: the coding a wide text is tried in now
int g_encFixed = -1;         // hud_text_enc: the coding fixed (-1: auto)
int g_encTest = -1;          // v1.7.10 Test: HUD texts: the distance's coding for one write (-1: as always)
bool g_encTestAll;           // v1.7.12 Test: HUD text shift: g_encTest for every text, not the distance only
volatile u32 g_wideMs;       // when the last 6WB text in a wide coding went out (a refusal within 3 s is taken for it)
volatile int g_textRedo;     // a wide text was refused: the texts again in the next coding (worker)
// a word at the start of a switch file (no strncmp in the plugin's build)
bool wordIs(const char *b, const char *w) {
  for (; *w; b++, w++)
    if (*b != *w)
      return false;
  return true;
}
void readTextEnc() {
  char path[96];
  snprintf(path, sizeof path, HUD_SWITCHES "%s", "hud_text_enc");
  int fd = open(path, 0);
  if (fd < 0)
    return;
  char b[16] = { 0 };
  long n = read(fd, b, sizeof b - 1);
  close(fd);
  (void)n;
  const char *name = 0;
  if (wordIs(b, "utf16") || wordIs(b, "utf-16"))
    g_encFixed = kEncWide16, name = "UTF-16";
  else if (wordIs(b, "utf8") || wordIs(b, "utf-8"))
    g_encFixed = kEncWide8, name = "UTF-8";
  else if (wordIs(b, "latin") || wordIs(b, "iso"))
    g_encFixed = kEncLatin, name = "ISO-8859-15 only (the rest left out)";
  else if (wordIs(b, "roman"))
    g_roman = 2, name = "Hangul romanized (switch value roman), the rest as before";
  if (name && g_log) {
    char m[120];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: 6WB texts outside ISO-8859-15: %s (switch hud_text_enc)", name);
    logT(m);
  }
}
// a SetText on the terminal drawn on was refused: if a wide one went out just before, the next coding (auto only)
void textRefused(u32 now) {
  if (!g_roman && g_hangulMs && now - g_hangulMs <= 3000) {  // 1.3.11: a text with Hangul refused: romanized next
    g_roman = 1;
    g_hangulMs = g_hangulFrom = 0;
    g_wideMs = 0;
    g_textRedo = 1;
    if (g_log)
      logT("CarPlayMenu: HUD: the cluster refused a text with Hangul: Hangul romanized next (switch hud_text_enc roman)");
    return;
  }
  if (g_encFixed >= 0 || !g_wideMs || now - g_wideMs > 3000 || g_encStep >= kEncLatin)
    return;
  g_encStep++;
  g_wideMs = 0;
  g_textRedo = 1;
  if (g_log)
    logT(g_encStep == kEncWide8 ? "CarPlayMenu: HUD: the cluster refused a text in UTF-16: UTF-8 next"
                                 : "CarPlayMenu: HUD: the cluster refused a text in UTF-8: ISO-8859-15 only, the rest left out");
}

// One character of a text for the cluster's font (a code point; 0: left out). Typographic characters that apps put into street names
// (Yandex Navi's street names stopped showing while Apple's and Google's did, 2026-11-18; a cluster may refuse a text with a
// character its font lacks) become their plain forms: no-break and other spaces a space, dashes '-', quotes ' and ", the ellipsis
// '.'; invisible format characters (soft hyphen, zero width, direction marks, BOM) are left out. A comma: in the distance a point
// (hud_comma: the comma), elsewhere a space.
u32 textChar(u32 c, bool dist) {
  if (c == ',')
    return dist ? (g_comma ? ',' : '.') : ' ';
  if (c < 0x20 || c == 0x7f || (c >= 0x80 && c < 0xa0) || c > 0xffff)
    return ' ';
  if (c == 0xa0 || (c >= 0x2000 && c <= 0x200a) || c == 0x202f || c == 0x205f || c == 0x3000)
    return ' ';
  if (c == 0xad || (c >= 0x200b && c <= 0x200f) || (c >= 0x202a && c <= 0x202e) || (c >= 0x2060 && c <= 0x2069) || c == 0xfeff)
    return 0;
  if ((c >= 0x2010 && c <= 0x2015) || c == 0x2212)
    return '-';
  if (c == 0x2018 || c == 0x2019 || c == 0x201a || c == 0x2032)
    return '\'';
  if (c == 0x201c || c == 0x201d || c == 0x201e || c == 0xab || c == 0xbb)
    return '"';
  if (c == 0x2026)
    return '.';
  return c;
}
// handle, coding (00 UTF-16BE, 01 ISO-8859-15, 02 UTF-8), the text, its end (00 00 / 00). The street names come from the iPhone in UTF-8; the MINI F54 cluster shows Latin with diacritics and
// Cyrillic (tested in the car with "ŽĐ Бул"), so they are converted, not stripped. Up to 32 characters; outside the BMP, control
// characters and broken sequences become a space. hud_text_handles may set a text's handle to 0: not drawn.
void tSend(u8 inst, u16 fkt, const u8 *d, u32 k);
// v1.8.02 (the owner, 2026-12-09: the text shift fix in every case): the HUD's distance and unit sit too far right from the ignition
// until a c07 (v1.7.14). Before the first text this session (the process: one per CarPlay connection) writes to the HUD, the c07
// goes first; the text written right after it lands in place (car 2026-12-08: c07, then texts written as always: right). The route's
// first picture and the position's first showing still do their own c07 and texts again (v1.7.14, v1.8.01), as before.
bool g_shiftFixed;
u32 g_textAstral;  // v1.8.02 Test only: a code point beyond U+FFFF goes as a UTF-16 pair (otherwise a space, as always)
// v2.1 (the owner, 2026-12-18): while the USB rows run (usbStep), the street line shows their progress; what the rest of hud.h
// writes there meanwhile is kept in g_streetReal and written back when it is over
volatile bool g_usbOn;
char g_usbText[40], g_streetReal[96];
// v2.4 (issue #16, an F30's 6WB): the cluster's (and the HUD's) street line has two road sign cells before it (24, 25). While one of
// them is visible, as some clusters have them from the start, the line's room is short and its text right-aligned: a long name loses
// its first letters. We draw no road signs: both hidden before the first street text and again after the BMW navigation drew
// (the whole line then shows at once; nothing changes where they were hidden already)
bool g_signsOff;
void signsOff() {
  static u32 navAt;
  if (!g_6wb || hStreet != 0x1a || (g_signsOff && g_navMs == navAt))
    return;
  navAt = g_navMs;
  callHB(kSetVisibility, 0x18, 0);
  callHB(kSetVisibility, 0x19, 0);
  g_signsOff = !held();  // during a camera warning the HUD gets nothing: again with the next text
}
// v2.4: whether this car's font has Hangul (then it has the note sign too): a text with Hangul was sent and not refused for 3 s; kept in
// hud_hangul
int g_hangulCar = -1;  // -1 not read yet
bool hangulCar() {
  if (g_hangulCar < 0) {
    int fd = open(HUD_SWITCHES "hud_hangul", 0);
    g_hangulCar = fd >= 0;
    if (fd >= 0)
      close(fd);
  }
  if (!g_hangulCar && g_hangulFrom && !g_roman && nowMs() - g_hangulFrom > 3000) {
    g_hangulCar = 1;
    int fd = open(HUD_SWITCHES "hud_hangul", 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
    if (fd >= 0) {
      long w = write(fd, "1\n", 2);
      (void)w;
      close(fd);
    }
  }
  return g_hangulCar == 1 && !g_roman;
}
bool setText(u16 h, const char *s) {
  if (!h)
    return true;
  if (h == hStreet && s[0])
    signsOff();
  if (h == hStreet && s != g_usbText) {
    u32 i = 0;
    for (; s[i] && i + 1 < sizeof g_streetReal; i++)
      g_streetReal[i] = s[i];
    g_streetReal[i] = 0;
    if (g_usbOn)
      s = g_usbText;
  }
  if (!g_shiftFixed && (h == hDist || h == hUnit || h == hStreet) && fixedHandles() && g_mirror && g_hostOf[1] && !held()) {
    g_shiftFixed = true;
    u8 c7[5] = {0x00, 0x26, 0x00, 0x17, 0x02};
    tSend(2, 0xC07, c7, 5);
    logT("CarPlayMenu: HUD: v1.8.02 c07 to the HUD before this connection's first text (the HUD's text shift)");
  }
  if ((h == hDist || h == hUnit || h == hStreet) && held())  // v1.1: written to the cluster only (mirrorHost); again on both afterwards
    g_barWas = true;
  // the code points first (at most 32), then the coding: UTF-16BE (6WA, MINI); on a 6WB ISO-8859-15 when they all fit, else the
  // coding hud_text_enc / the fallback gives (1.3.9, issue #26)
  u32 cp[32], k = 0;
  bool latin = true;
  const u8 *q = (const u8 *)s;
  while (*q && k < 32) {
    u32 c = *q++, more = 0;
    if (c >= 0xf0) {
      c &= 0x07;
      more = 3;
    } else if (c >= 0xe0) {
      c &= 0x0f;
      more = 2;
    } else if (c >= 0xc0) {
      c &= 0x1f;
      more = 1;
    } else if (c >= 0x80) {
      c = ' ';
    }
    for (; more && (*q & 0xc0) == 0x80; more--)
      c = c << 6 | (*q++ & 0x3f);
    c = more ? ' ' : g_textAstral && c > 0xffff && c < 0x110000 ? c : c == 0xbb && !k && *q == ' ' ? c : textChar(c, h == hDist);  // v2.4: the song's mark
    if (!c)
      continue;
    if (c > 0xff && c != 0x20ac)
      latin = false;
    cp[k++] = c;
  }
  bool hangul = false;
  for (u32 i = 0; i < k; i++)
    if (isHangul(cp[i]))
      hangul = true;
  if (hangul && g_roman) {  // 1.3.11: Hangul in Latin letters, each word capitalised; at most 32 characters as before
    u32 r[32], m = 0;
    bool wordStart = true;
    for (u32 i = 0; i < k && m < 32; i++) {
      if (isHangul(cp[i])) {
        char syl[8];
        u32 sn = romanSyllable(cp[i], syl);
        for (u32 j = 0; j < sn && m < 32; j++) {
          char ch = syl[j];
          r[m++] = (u32)(wordStart && j == 0 && ch >= 'a' && ch <= 'z' ? ch - 32 : ch);
        }
        wordStart = false;
      } else {
        r[m++] = cp[i];
        wordStart = cp[i] == ' ';
      }
    }
    k = m;
    latin = true;
    for (u32 i = 0; i < k; i++) {
      cp[i] = r[i];
      if (r[i] > 0xff && r[i] != 0x20ac)
        latin = false;
    }
    hangul = false;
  }
  if (hangul) {
    g_hangulMs = nowMs() ? nowMs() : 1;
    if (!g_hangulFrom)
      g_hangulFrom = g_hangulMs;
  }
  int enc = g_encTest >= 0 && (h == hDist || g_encTestAll) ? g_encTest : !g_6wb ? kEncWide16 : latin ? kEncLatin : g_encFixed >= 0 ? g_encFixed : g_encStep;
  u8 d[2 + 1 + 32 * 3 + 2];
  u32 n = 0;
  be16(d, h);
  n = 2;
  d[n++] = enc == kEncWide16 ? 0 : enc == kEncWide8 ? 2 : 1;
  for (u32 i = 0; i < k; i++) {
    u32 c = cp[i];
    if (enc == kEncLatin) {
      if (c == 0x20ac)
        d[n++] = 0xa4;  // ISO-8859-15: the euro sign, the rest of Latin-1
      else if (c <= 0xff)
        d[n++] = (u8)c;
      else if (n > 3 && d[n - 1] != ' ')
        d[n++] = ' ';  // not in ISO-8859-15: left out (one space between the parts that are), never '?'
    } else if (enc == kEncWide8) {
      if (c < 0x80)
        d[n++] = (u8)c;
      else if (c < 0x800) {
        d[n++] = (u8)(0xc0 | c >> 6);
        d[n++] = (u8)(0x80 | (c & 0x3f));
      } else if (c > 0xffff) {  // v1.8.02 Test only (g_textAstral)
        if (n + 4 + 2 > sizeof d)
          break;
        d[n++] = (u8)(0xf0 | c >> 18);
        d[n++] = (u8)(0x80 | (c >> 12 & 0x3f));
        d[n++] = (u8)(0x80 | (c >> 6 & 0x3f));
        d[n++] = (u8)(0x80 | (c & 0x3f));
      } else {
        d[n++] = (u8)(0xe0 | c >> 12);
        d[n++] = (u8)(0x80 | (c >> 6 & 0x3f));
        d[n++] = (u8)(0x80 | (c & 0x3f));
      }
    } else if (c > 0xffff) {  // v1.8.02 Test only (g_textAstral): a UTF-16 pair; the buffer's room kept for the end
      if (n + 4 + 2 > sizeof d)
        break;
      u32 v = c - 0x10000, hi = 0xd800 | v >> 10, lo = 0xdc00 | (v & 0x3ff);
      d[n++] = (u8)(hi >> 8);
      d[n++] = (u8)hi;
      d[n++] = (u8)(lo >> 8);
      d[n++] = (u8)lo;
    } else {
      d[n++] = (u8)(c >> 8);
      d[n++] = (u8)c;
    }
  }
  if (enc == kEncLatin)
    while (n > 3 && d[n - 1] == ' ')
      n--;
  d[n++] = 0;
  if (enc == kEncWide16)
    d[n++] = 0;
  if (g_6wb && enc != kEncLatin)
    g_wideMs = nowMs() ? nowMs() : 1;
  return call(kSetText, d, n);
}
// v1.9.09 MINI port (shinjy0720/MINI-Custom-App-Installer, patch hud_poly_clean, by permission; MINI car types only): the MINI's
// cluster takes an AddPolygon whose points overlap (refused 0) and draws nothing: the same point twice in a row (a large drawing made
// small), a spike there and back (A-B-A), and a keyhole (a hole joined by a bridge of width 0). The first two are dropped; a keyhole's
// bridge loses two points and becomes a very narrow slit (still one polygon); if that tangles the outline, the other two points are
// tried, else it goes as it was. Returns the new point count. No division (no __aeabi).
bool pcSame(const Pt &a, const Pt &b) { return a.x == b.x && a.y == b.y; }
int pcSide(const Pt &a, const Pt &b, const Pt &c) {
  long v = (long)(b.x - a.x) * (c.y - a.y) - (long)(b.y - a.y) * (c.x - a.x);
  return (v > 0) - (v < 0);
}
bool pcTangled(const Pt *q, u32 k) {  // two edges that are not neighbours cross
  for (u32 i = 0; i < k; i++)
    for (u32 j = i + 2; j < k; j++) {
      if (i == 0 && j == k - 1)
        continue;
      const Pt &a = q[i], &b = q[i + 1], &c = q[j], &d = q[j + 1 == k ? 0 : j + 1];
      if (pcSame(a, c) || pcSame(a, d) || pcSame(b, c) || pcSame(b, d))
        continue;
      if (pcSide(a, b, c) * pcSide(a, b, d) < 0 && pcSide(c, d, a) * pcSide(c, d, b) < 0)
        return true;
    }
  return false;
}
u32 pcDrop(Pt *q, u32 k, u32 a, u32 b) {  // points a and b taken out
  u32 m = 0;
  for (u32 i = 0; i < k; i++)
    if (i != a && i != b)
      q[m++] = q[i];
  return m;
}
u32 g_pcFixed;  // polygons changed (log, tests)
u32 polyClean(Pt *q, u32 k) {
  u32 k0 = k;
  for (bool ch = true; ch && k >= 3;) {  // the same point twice, a spike
    ch = false;
    for (u32 i = 0; i < k && k >= 3; i++) {
      u32 n1 = i + 1 >= k ? i + 1 - k : i + 1, n2 = i + 2 >= k ? i + 2 - k : i + 2;
      if (pcSame(q[i], q[n1])) {
        k = pcDrop(q, k, n1, n1);
        ch = true;
        break;
      }
      if (k >= 4 && pcSame(q[i], q[n2])) {
        k = pcDrop(q, k, n1, n2);
        ch = true;
        break;
      }
    }
  }
  static Pt t[kPolyPts];
  for (int pass = 0; pass < 6 && k >= 5; pass++) {  // keyhole -> slit
    u32 fi = k, fj = k;
    for (u32 i = 0; i < k && fi == k; i++)
      for (u32 j = i + 2; j < k; j++)
        if (!(i == 0 && j == k - 1) && pcSame(q[i], q[j])) {
          fi = i;
          fj = j;
          break;
        }
    if (fi == k)
      break;
    u32 i = fi, j = fj;
    u32 i1 = i + 1 >= k ? 0 : i + 1, j1 = j == 0 ? k - 1 : j - 1;
    bool key = pcSame(q[i1], q[j1]);
    u32 tries[2][2] = {{j1, j}, {i, i1}};  // the bridge's two points back, else the two there
    if (!key) {  // touching at one point only (two loops): one point out
      tries[0][0] = tries[0][1] = j;
      tries[1][0] = tries[1][1] = i;
    }
    bool done = false;
    for (int w = 0; w < 2 && !done; w++) {
      for (u32 m = 0; m < k; m++)
        t[m] = q[m];
      u32 n = pcDrop(t, k, tries[w][0], tries[w][1]);
      if (n >= 3 && !pcTangled(t, n)) {
        for (u32 m = 0; m < n; m++)
          q[m] = t[m];
        k = n;
        done = true;
      }
    }
    if (!done)
      break;
  }
  if (k != k0)
    g_pcFixed++;
  return k;
}
bool carMini();
// One polygon as it goes to the cluster: filled (type 3)
bool sendPoly(u16 h, u16 idx, const Pt *qIn, u32 k) {
  static u8 d[kPolyMsg];  // 1.5.0: room for the outline of a whole polygon of kPolyPts points
  static Pt qc[kPolyPts];
  const Pt *q = qIn;
  if (carMini()) {  // v1.9.09 MINI port: polyClean (above)
    if (k > kPolyPts)
      k = kPolyPts;
    for (u32 i = 0; i < k; i++)
      qc[i] = qIn[i];
    k = polyClean(qc, k);
    if (k < 3)
      return true;
    q = qc;
  }
  be16(d, h);
  be16(d + 2, idx);
  d[4] = 3;
  d[5] = (u8)k;
  for (u32 i = 0; i < k; i++) {
    be16(d + 6 + 4 * i, (u16)q[i].x);
    be16(d + 8 + 4 * i, (u16)q[i].y);
  }
  // 6WB: filled only since v1.0 (before, each polygon also went as a closed outline, item idx + 0x100; v1.2: hud_outline removed)
  return call(kAddPolygon, d, 6 + 4 * k);
}
// v1.6 (bugfinderx 1.6.2, st1ng issue #46): a rounded outline that touches itself at one point with two lobes of the same turn (two parts of a thin
// lane arrow rounded onto one pixel) goes as two polygons, each simple; a hole's slit (a loop the other way round: a ring as
// mergePieces makes it) stays. The parts after the first take the items from kExtraItem0 on (the pieces' indices stay below it).
const u32 kExtraItem0 = 192;
u32 g_extraItem = kExtraItem0;  // reset for each picture (drawPicture)
bool sendSplit(u16 h, u16 idx, Pt *q, u32 k, int depth) {
  s64 whole = area2(q, k);
  for (u32 i = 0; depth < 4 && i < k; i++)
    for (u32 j = i + 1; j < k; j++) {
      if (!samePt(q[i], q[j]))
        continue;
      Pt a[kPolyPts], b[kPolyPts];
      u32 na = 0, nb = 0;
      for (u32 m = i; m < j; m++)
        a[na++] = q[m];
      for (u32 m = j; m < k; m++)
        b[nb++] = q[m];
      for (u32 m = 0; m < i; m++)
        b[nb++] = q[m];
      s64 sa = na >= 3 ? area2(a, na) : 0, sb = nb >= 3 ? area2(b, nb) : 0;
      if ((sa < 0) != (whole < 0) || (sb < 0) != (whole < 0))
        continue;  // a hole's slit: as it is
      na = validPoly(a, na);
      nb = validPoly(b, nb);
      bool ok = true;
      if (na >= 3)
        ok = sendSplit(h, idx, a, na, depth + 1);
      if (nb >= 3) {
        u16 id = idx;
        if (na >= 3) {
          if (g_extraItem > 255)
            return ok;  // no item left: the first part alone
          id = (u16)g_extraItem++;
        }
        ok = sendSplit(h, id, b, nb, depth + 1) && ok;
      }
      return ok;
    }
  return sendPoly(h, idx, q, k);
}
// filled (type 3). Convex pieces of up to kPiecePts points, or with whole (a whole polygon, up to kPolyPts: not hulled)
bool polygon(u16 h, u16 idx, const Pt *p, u32 k, bool whole = false) {
  static Pt q[kPolyPts];
  if (k > (whole ? kPolyPts : kPiecePts))
    return false;
  for (u32 i = 0; i < k; i++)
    q[i] = p[i];
  if (g_boxMode != kBox6wa) {  // the MINI cluster's picture area (half size), or the box fitted to the buffer
    k = g_boxMode == kBoxMini ? (whole ? toMiniPoly(q, k) : toMini(q, k)) : whole ? toBoxPoly(q, k, g_box) : toBox(q, k, g_box);
    if (k < 3)
      return true;
  }
  if (g_6wb) {  // the 6WB's junction-view plane 0x1F/0x20 (hudshapes.h toWide: x 1:1, y 5/4 against its perspective, as 1.2.12)
    k = whole ? toWidePoly(q, k) : toWide(q, k);
    if (k < 3)
      return true;
  }
  if (whole && (g_boxMode != kBox6wa || g_6wb)) {  // v1.6 (bugfinderx 1.6.2, st1ng issue #46): rounded: valid outlines only (hudshapes.h validPoly)
    k = validPoly(q, k);
    if (k < 3)
      return true;
    return sendSplit(h, idx, q, k, 0);
  }
  return sendPoly(h, idx, q, k);
}

// Maneuver pictures: hudshapes.h (all 54 iAP2 / CPManeuverType types, junction side roads).

// ---- guidance state (librghook's file) --------------------------------------------------------------------------------------------
struct Guide {
  bool active, hold, arrived;  // arrived: route state 2 (1.4.6: the only state 0..6 that ends a picture at once besides a gap's end)
  u32 type, index, dist, step, units, side, jtype, nang, nl;
  int angle, ang[8];
  char distS[24], road[96];
  u32 rem;  // v1.7.10: distance_remaining (0x5201 field 7): metres to the destination (0: not sent)
  // v1.8.02: the route itself (route state 1, 5, 6), with or without a maneuver yet; the destination's name (field 4), the arrival
  // time (field 5, seconds since 1970 UTC, 0: not sent), the remaining distance as the iPhone writes it (field 8) and its units (9)
  bool routeOn;
  u32 eta, remUnits;
  u32 rs, loadMs;  // v1.8.03: the route state as sent; when rghook last saw state 3 (Loading) this session (0: not yet)
  char dest[96], remS[24];
  u32 roadFrom;  // 1.3.11: 0 the road after the maneuver, 1 the current road, 2 the maneuver's description, 3 none
  Lane lanes[8];
  // 1.5.4 (ghackt issue #44): the maneuver after this one (librghook's next_maneuver_*): type, exit angle, driving side, its step
  // length (metres from this maneuver to it) and that distance in the iPhone's units ("2.0 km")
  bool hasNext;
  u32 nType, nSide, nStep;
  int nAngle;
  char nStr[16];
  u32 ms;  // v1.9.16: the maneuver state (0x5201 field 2: 0 continue, 1 initial, 2 prepare, 3 execute; rghook writes it), +1 (0 none)
};
// 1.3.11 (st1ng issue #27, 1903 Build 41 in Korea, and the F10 of issue #25: no street on the HUD, "no street from the iPhone
// (maneuver_road and current_road empty)"): the street line falls back to the iPhone's ManeuverDescription (0x5202 field 2, which
// librghook already passed as maneuver_description), so the line is not left empty when the iPhone names no road. Switch hud_street
// "road": only road names, as before (g_streetDesc, declared at the top).
bool keyIs(const char *l, const char *k) {
  u32 i = 0;
  while (k[i] && l[i] == k[i])
    i++;
  return !k[i] && l[i] == ':';
}
const char *valOf(const char *l) {
  const char *c = l;
  while (*c && *c != ':')
    c++;
  if (*c)
    c++;
  while (*c && *c != ':')
    c++;
  return *c ? c + 1 : c;
}
// parses a decimal number with an optional leading "-" (reported through neg)
u32 num(const char *s, int *neg = 0) {
  bool m = *s == '-';
  if (m)
    s++;
  u32 v = 0;
  while (*s >= '0' && *s <= '9')
    v = v * 10 + (u32)(*s++ - '0');
  if (neg)
    *neg = m;
  return v;
}
void copyS(char *d, u32 cap, const char *s) {
  u32 i = 0;
  while (s[i] && s[i] != '\n' && i + 1 < cap) {
    d[i] = s[i];
    i++;
  }
  d[i] = 0;
}
bool g_noFile;  // no file: no iPhone session with guidance
// v1.4: a roundabout the iPhone sends as a straight maneuver (Naver: type 3 with "회전교차로에서 직진", the exit only in the text): the
// roundabout's picture with the exit the description names: 직진 (straight on, and no direction), 우회전 right, 좌회전 left, 유턴 the
// U-turn round it, "N시 방향" the clock's direction. The texts in UTF-8 bytes (the source stays ASCII).
const char *findStr(const char *h, const char *n) {
  for (; *h; h++) {
    const char *a = h, *b = n;
    while (*a && *a == *b)
      a++, b++;
    if (!*b)
      return h;
  }
  return 0;
}
void roundaboutFromText(Guide &g, const char *desc) {
  static const char kRound[] = "\xed\x9a\x8c\xec\xa0\x84\xea\xb5\x90\xec\xb0\xa8\xeb\xa1\x9c";  // 회전교차로
  static const char kLeft[] = "\xec\xa2\x8c\xed\x9a\x8c\xec\xa0\x84", kRight[] = "\xec\x9a\xb0\xed\x9a\x8c\xec\xa0\x84";  // 좌회전, 우회전
  static const char kUturn[] = "\xec\x9c\xa0\xed\x84\xb4", kHour[] = "\xec\x8b\x9c";  // 유턴, 시 (+ 방향)
  static const char kDir[] = "\xeb\xb0\xa9\xed\x96\xa5";  // 방향
  if (!(g.type == 0 || g.type == 3 || g.type == 5) || !desc[0])
    return;
  const char *r = findStr(desc, kRound);
  if (!r)
    return;
  const char *t = r + sizeof kRound - 1;  // the words after it
  u32 type = 6;
  int a = 0;
  if (findStr(t, kUturn))
    type = 19;
  else if (findStr(t, kLeft))
    a = -90;
  else if (findStr(t, kRight))
    a = 90;
  else
    for (const char *h = findStr(t, kHour); h; h = findStr(h + 1, kHour)) {
      const char *q = h + sizeof kHour - 1;
      while (*q == ' ')
        q++;
      if (q[0] != kDir[0] || q[1] != kDir[1] || q[2] != kDir[2] || h == t || h[-1] < '0' || h[-1] > '9')
        continue;
      int n = h[-1] - '0';
      if (h - 1 > t && h[-2] >= '0' && h[-2] <= '9')
        n += 10 * (h[-2] - '0');
      if (n >= 1 && n <= 12)
        a = n <= 6 ? n * 30 : (n - 12) * 30;
      break;
    }
  static u32 lastIdx = ~0u;
  if (g.index != lastIdx) {
    lastIdx = g.index;
    logf1("CarPlayMenu: HUD: v1.4: maneuver %u (type %u) is a roundabout by its description: drawn as type %u", g.index, g.type, type);
    logf1("CarPlayMenu: HUD: v1.4: ... its exit at %d degrees", (u32)a);
  }
  g.type = type;
  g.angle = a;
}
// v2.0 Test: sample screens ("demotest", the owner's Tests row 450; the owner, 2026-12-15 12:15): the screens the README shows, on
// the cluster and the HUD at once, parked, for photos in place of the ones taken while driving. About 2 minutes, from the start:
//   0 s no route (the real position screen and compass), 15 s a new song's title, 25 s a route's departure, 37 s far from a turn
//   (lanes), 49 s near (the turn after), 61 s at the turn, 73 s a roundabout's third exit, 85 s the destination ahead, 88 s the
//   route's end (the cluster's flag, the HUD's arrival screen), 120 s over: everything drawn again as it is.
// The route is made up (no real street); readGuide takes it in place of the routeguidance file, the song in place of the iPhone's.
// Refused with a route on; a route started meanwhile waits for the end.
volatile u32 g_demoAt;  // the start (0: off)
u32 utcSec();
int demoScene() {  // -1 off
  u32 a = g_demoAt;
  if (!a)
    return -1;
  static const u32 kEnd[9] = { 15000, 25000, 37000, 49000, 61000, 73000, 85000, 88000, 120000 };
  u32 t = nowMs() - a;
  for (int i = 0; i < 9; i++)
    if (t < kEnd[i])
      return i;
  g_demoAt = 0;
  logT("CarPlayMenu: HUD: v2.0 Test: sample screens: over, everything drawn again as it is");
  redrawSoon();
  return -1;
}
// the made-up routeguidance of the scene, or 0 (no route scenes: the real file)
const char *demoGuide() {
  static char b[1200];
  int sc = demoScene();
  if (sc < 2)
    return 0;
  if (sc == 8)
    return "@routeguidance\nroute_state:n:0\n";
  static const u32 kDist[6] = { 1200, 1100, 400, 80, 250, 40 }, kRem[6] = { 8600, 8400, 7600, 7300, 5100, 40 };
  static const u32 kMins[6] = { 14, 14, 12, 11, 8, 0 }, kMs[6] = { 1, 1, 2, 3, 2, 3 }, kType[6] = { 2, 2, 2, 2, 30, 10 };
  static const char *const kDistS[6] = { "1.2 km", "1.1 km", "400 m", "80 m", "250 m", "40 m" };
  static const char *const kRemS[6] = { "8.6", "8.4", "7.6", "7.3", "5.1", "40" };
  int k = sc - 2;
  u32 utc = utcSec(), load = g_demoAt + 25000;
  char eta[32] = "";
  if (utc)
    snprintf(eta, sizeof eta, "eta:n:%u\n", utc + kMins[k] * 60u);
  // "한빛대로", "한빛 도서관" (made up)
  snprintf(b, sizeof b,
           "@routeguidance\nroute_state:n:1\nroute_load_ms:n:%u\nmaneuver_state:n:%u\ndist_to_maneuver:n:%u\n"
           "dist_to_maneuver_string::%s\ndist_to_maneuver_units:n:%u\ndistance_remaining:n:%u\ndistance_remaining_string::%s\n"
           "distance_remaining_units:n:%u\n%sdestination::\xed\x95\x9c\xeb\xb9\x9b \xeb\x8f\x84\xec\x84\x9c\xea\xb4\x80\n"
           "maneuver_index:n:%u\nmaneuver_type:n:%u\nmaneuver_exit_angle:n:%d\nmaneuver_driving_side:n:0\n"
           "maneuver_road::\xed\x95\x9c\xeb\xb9\x9b\xeb\x8c\x80\xeb\xa1\x9c\nlanes::%s\n%s",
           load ? load : 1, kMs[k], kDist[k], kDistS[k], kDist[k] >= 1000 ? 0u : 2u, kRem[k], kRemS[k], kRem[k] >= 1000 ? 0u : 2u,
           eta, k < 4 ? 3u : k == 4 ? 4u : 5u, kType[k], k == 4 ? 90 : k == 5 ? 0 : 90,
           k < 4 ? "0/1000/-90;1/1000/0;1/1000/0;2/90/0,90" : "",
           k == 2 || k == 3 ? "next_maneuver_index:n:4\nnext_maneuver_type:n:1\nnext_maneuver_exit_angle:n:-90\n"
                              "next_maneuver_driving_side:n:0\nnext_maneuver_step_length:n:300\nnext_maneuver_step_string::300 m\n"
                            : "");
  return b;
}
// v2.5: a "name" that is only a distance ("325m", "1.5 km"): some apps send one in the maneuver's texts when the road has no name. It is
// no street, and the distance shows in its own place.
bool distOnly(const char *s) {
  while (*s == ' ')
    s++;
  if (*s < '0' || *s > '9')
    return false;
  while ((*s >= '0' && *s <= '9') || *s == '.' || *s == ',')
    s++;
  while (*s == ' ')
    s++;
  static const char *const kU[] = { "km", "m", "mi", "ft", "yd", "\xeb\xaf\xb8\xed\x84\xb0" /* 미터 */,
                                    "\xed\x82\xac\xeb\xa1\x9c\xeb\xaf\xb8\xed\x84\xb0" /* 킬로미터 */, "\xe7\xb1\xb3" /* 米 */,
                                    "\xe5\x85\xac\xe9\x87\x8c" /* 公里 */ };
  for (u32 i = 0; i < sizeof kU / sizeof kU[0]; i++) {
    const char *a = s, *b = kU[i];
    while (*b && *a == *b)
      a++, b++;
    if (*b)
      continue;
    while (*a == ' ')
      a++;
    if (!*a)
      return true;
  }
  return false;
}
bool readGuide(Guide &g) {
  memset(&g, 0, sizeof g);
  char b[2048];
  long n;
  if (const char *d = demoGuide()) {  // v2.0 Test: sample screens
    g_noFile = false;
    n = 0;
    while (d[n] && n + 1 < (long)sizeof b) {  // the whole text (copyS stops at a line's end)
      b[n] = d[n];
      n++;
    }
    b[n] = 0;
  } else {
    int fd = open(kPps, 0);
    g_noFile = fd < 0;
    if (fd < 0)
      return false;
    n = read(fd, b, sizeof b - 1);
    close(fd);
    if (n <= 0)
      return false;
    b[n] = 0;
  }
  u32 rs = 0;
  bool man = false;
  char cur[96] = "", desc[96] = "";
  for (char *l = b; *l;) {
    char *e = l;
    while (*e && *e != '\n')
      e++;
    char sv = *e;
    *e = 0;
    const char *v = valOf(l);
    if (keyIs(l, "route_state"))
      rs = num(v);
    else if (keyIs(l, "maneuver_state"))  // v1.9.16
      g.ms = num(v) + 1;
    else if (keyIs(l, "dist_to_maneuver"))
      g.dist = num(v);
    else if (keyIs(l, "distance_remaining"))
      g.rem = num(v);
    else if (keyIs(l, "distance_remaining_string"))  // v1.8.02
      copyS(g.remS, sizeof g.remS, v);
    else if (keyIs(l, "distance_remaining_units"))
      g.remUnits = num(v);
    else if (keyIs(l, "eta"))
      g.eta = num(v);
    else if (keyIs(l, "route_load_ms"))  // v1.8.03
      g.loadMs = num(v);
    else if (keyIs(l, "destination"))
      copyS(g.dest, sizeof g.dest, v);
    else if (keyIs(l, "dist_to_maneuver_string"))
      copyS(g.distS, sizeof g.distS, v);
    else if (keyIs(l, "dist_to_maneuver_units"))
      g.units = num(v);
    else if (keyIs(l, "maneuver_step_length"))
      g.step = num(v);  // rghook.c: the maneuver's step length (0x5202 TLV 5), metres
    else if (keyIs(l, "maneuver_junction_type"))
      g.jtype = num(v);
    else if (keyIs(l, "maneuver_junction_angles")) {  // "-90,0,90"
      g.nang = 0;
      for (const char *q = v; *q && g.nang < 8;) {
        int sg = 1;
        if (*q == '-') {
          sg = -1;
          q++;
        }
        int x = 0;
        bool dig = false;
        while (*q >= '0' && *q <= '9') {
          x = x * 10 + (*q++ - '0');
          dig = true;
        }
        if (dig)
          g.ang[g.nang++] = sg * x;
        while (*q && *q != ',' && *q != '\n')
          q++;
        if (*q == ',')
          q++;
        else
          break;
      }
    } else if (keyIs(l, "lanes")) {  // "status/highlight/angle,angle;..." left to right (rghook.c)
      g.nl = 0;
      for (const char *q = v; *q && *q != '\n' && g.nl < 8;) {
        Lane &L = g.lanes[g.nl++];
        L.status = num(q);
        L.hl = 1000;
        L.na = 0;
        while (*q >= '0' && *q <= '9')
          q++;
        if (*q == '/') {
          q++;
          int ng;
          u32 h = num(q, &ng);
          L.hl = ng ? -(int)h : (int)h;
          if (*q == '-')
            q++;
          while (*q >= '0' && *q <= '9')
            q++;
        }
        if (*q == '/')
          q++;
        while (*q && *q != ';' && *q != '\n') {
          int ng;
          u32 a = num(q, &ng);
          if (*q == '-')
            q++;
          bool dig = *q >= '0' && *q <= '9';
          while (*q >= '0' && *q <= '9')
            q++;
          if (dig && L.na < 4)
            L.ang[L.na++] = ng ? -(int)a : (int)a;
          if (*q == ',')
            q++;
          else
            break;
        }
        while (*q && *q != ';' && *q != '\n')
          q++;
        if (*q == ';')
          q++;
      }
    } else if (keyIs(l, "maneuver_index")) {
      g.index = num(v);
      man = true;
    } else if (keyIs(l, "maneuver_type"))
      g.type = num(v);
    else if (keyIs(l, "maneuver_exit_angle")) {
      int ng;
      u32 a = num(v, &ng);
      g.angle = ng ? -(int)a : (int)a;
    } else if (keyIs(l, "maneuver_driving_side"))
      g.side = num(v);
    else if (keyIs(l, "maneuver_road"))
      copyS(g.road, sizeof g.road, v);
    else if (keyIs(l, "next_maneuver_type")) {  // 1.5.4: the maneuver after this one (rghook.c), for hud_next
      g.nType = num(v);
      g.hasNext = true;
    } else if (keyIs(l, "next_maneuver_exit_angle")) {
      int ng;
      u32 a = num(v, &ng);
      g.nAngle = ng ? -(int)a : (int)a;
    } else if (keyIs(l, "next_maneuver_driving_side"))
      g.nSide = num(v);
    else if (keyIs(l, "next_maneuver_step_length"))
      g.nStep = num(v);
    else if (keyIs(l, "next_maneuver_step_string"))
      copyS(g.nStr, sizeof g.nStr, v);
    else if (keyIs(l, "current_road"))
      copyS(cur, sizeof cur, v);
    else if (keyIs(l, "maneuver_description"))
      copyS(desc, sizeof desc, v);
    *e = sv;
    l = sv ? e + 1 : e;
  }
  roundaboutFromText(g, desc);  // v1.4
  if (distOnly(g.road))  // v2.5
    g.road[0] = 0;
  if (distOnly(cur))
    cur[0] = 0;
  if (distOnly(desc))
    desc[0] = 0;
  g.roadFrom = 0;
  if (!g.road[0]) {
    copyS(g.road, sizeof g.road, cur);
    g.roadFrom = 1;
  }
  if (!g.road[0] && g_streetDesc) {
    copyS(g.road, sizeof g.road, desc);
    g.roadFrom = 2;
  }
  if (!g.road[0])
    g.roadFrom = 3;
  g.rs = rs;                                          // v1.8.03
  g.routeOn = rs == 1 || rs == 5 || rs == 6;          // v1.8.02
  g.active = man && g.routeOn;                         // route active, recalculating, heading to the route
  g.hold = rs == 3 || rs == 4;                        // Loading / Locating (seen in the car between routes): keep the last picture
  g.arrived = rs == 2;
  return true;
}
void splitDistText(const Guide &g, char *num_, char *unit) {  // "450 m" -> "450" + "m"; without the iPhone's text, metres
  num_[0] = unit[0] = 0;
  if (g.distS[0]) {
    u32 i = 0, k = 0;
    while (g.distS[i] == ' ')
      i++;
    while (g.distS[i] && g.distS[i] != ' ' && k < 8)
      num_[k++] = g.distS[i++];
    num_[k] = 0;
    while (g.distS[i] == ' ')
      i++;
    copyS(unit, 8, g.distS + i);
  } else if (g.dist >= 1000) {
    snprintf(num_, 9, "%u.%u", g.dist / 1000, (g.dist % 1000) / 100);
    copyS(unit, 8, "km");
  } else {
    snprintf(num_, 9, "%u", g.dist);
    copyS(unit, 8, "m");
  }
}
// iAP2 distance units (RouteGuidance): 0 km, 1 mi, 2 m, 3 yd, 4 ft (in the car: "4" with 0 for 3961 m, "50" with 2 for 50 m)
void splitDist(const Guide &g, char *num_, char *unit) {
  splitDistText(g, num_, unit);
  if (g.distS[0] && !unit[0]) {
    static const char *const kU[5] = { "km", "mi", "m", "yd", "ft" };
    if (g.units < 5)
      copyS(unit, 8, kU[g.units]);
  }
}

// ---- 1.5.4 (ghackt/Carplay-advanced-installer issue #44: BMW F31, NBT Evo retrofit, 6WA cluster, windscreen HUD, Korea) -----
// The street line as it goes to the cluster (composeStreet, in the worker after readGuide). Switches, read when the HUD starts
// (v1.8.03: hud_next, the next turn in front of the street, taken out):
//   * hud_street_max <n> (6..64): the street fitted to n half-width characters (a Hangul / CJK character, a full-width form or an
//     arrow counts 2): the parts in brackets go first, then the trailing items of an "A/B/C" or "A, B" list, then trailing
//     words, then the end is cut. Without the switch nothing is shortened (the cluster cuts
//     its field).
//   * hud_street_ruler: the street line is "1234567890..." (31 digits): the last digit seen whole is the field's width in digits,
//     for hud_street_max (as kombi_road_ruler for the KOMBI).
// Only the text changes: no picture call, no new import, no division.
bool g_streetRuler;
u32 g_streetMax;
u32 cpWidth(u32 c) {  // half-width characters a code point takes (estimated: the clusters' fonts are not known)
  return (c >= 0x1100 && c <= 0x115F) || (c >= 0x2190 && c <= 0x21FF) || (c >= 0x2E80 && c <= 0xA4CF) ||
                 (c >= 0xAC00 && c <= 0xD7A3) || (c >= 0xF900 && c <= 0xFAFF) || (c >= 0xFF00 && c <= 0xFF60)
             ? 2
             : 1;
}
u32 cpsWidth(const u32 *cp, u32 n) {
  u32 w = 0;
  for (u32 i = 0; i < n; i++)
    w += cpWidth(cp[i]);
  return w;
}
u32 utf8Dec(const char *s, u32 *cp, u32 max) {  // at most max code points; a broken sequence reads as '?'
  u32 k = 0;
  const u8 *q = (const u8 *)s;
  while (*q && k < max) {
    u32 c = *q++, more = 0;
    if (c >= 0xf0) {
      c &= 0x07;
      more = 3;
    } else if (c >= 0xe0) {
      c &= 0x0f;
      more = 2;
    } else if (c >= 0xc0) {
      c &= 0x1f;
      more = 1;
    } else if (c >= 0x80)
      c = '?';
    for (; more && (*q & 0xc0) == 0x80; more--)
      c = c << 6 | (*q++ & 0x3f);
    cp[k++] = more ? '?' : c;
  }
  return k;
}
void utf8Enc(const u32 *cp, u32 n, char *o, u32 cap) {  // whole characters only, NUL-terminated
  u32 k = 0;
  for (u32 i = 0; i < n; i++) {
    u32 c = cp[i], need = c < 0x80 ? 1 : c < 0x800 ? 2 : c < 0x10000 ? 3 : 4;
    if (k + need + 1 > cap)
      break;
    if (need == 1)
      o[k++] = (char)c;
    else if (need == 2) {
      o[k++] = (char)(0xc0 | c >> 6);
      o[k++] = (char)(0x80 | (c & 0x3f));
    } else if (need == 3) {
      o[k++] = (char)(0xe0 | c >> 12);
      o[k++] = (char)(0x80 | (c >> 6 & 0x3f));
      o[k++] = (char)(0x80 | (c & 0x3f));
    } else {
      o[k++] = (char)(0xf0 | c >> 18);
      o[k++] = (char)(0x80 | (c >> 12 & 0x3f));
      o[k++] = (char)(0x80 | (c >> 6 & 0x3f));
      o[k++] = (char)(0x80 | (c & 0x3f));
    }
  }
  o[k] = 0;
}
void tidySpaces(u32 *cp, u32 &n) {  // single spaces, none at either end
  u32 m = 0;
  for (u32 i = 0; i < n; i++)
    if (cp[i] != ' ' || (m && cp[m - 1] != ' '))
      cp[m++] = cp[i];
  while (m && cp[m - 1] == ' ')
    m--;
  n = m;
}
// the street fitted to budget half-width characters, in stages (see above)
void fitStreetCp(u32 *cp, u32 &n, u32 budget) {
  if (cpsWidth(cp, n) <= budget)
    return;
  u32 m = 0;  // 1: what is in brackets
  int depth = 0;
  for (u32 i = 0; i < n; i++) {
    u32 c = cp[i];
    if (c == '(' || c == '[' || c == 0xFF08) {
      depth++;
      continue;
    }
    if ((c == ')' || c == ']' || c == 0xFF09) && depth) {
      depth--;
      continue;
    }
    if (!depth)
      cp[m++] = c;
  }
  if (m)  // a street all in brackets stays as it was
    n = m;
  tidySpaces(cp, n);
  while (cpsWidth(cp, n) > budget) {  // 2: the trailing items of a list
    u32 cut = 0;
    for (u32 i = 1; i < n; i++)
      if (cp[i] == '/' || cp[i] == ',')
        cut = i;
    if (!cut)
      break;
    n = cut;
    tidySpaces(cp, n);
  }
  while (cpsWidth(cp, n) > budget) {  // 3: trailing words
    u32 cut = 0;
    for (u32 i = 1; i < n; i++)
      if (cp[i] == ' ')
        cut = i;
    if (!cut)
      break;
    n = cut;
    tidySpaces(cp, n);
  }
  while (n && cpsWidth(cp, n) > budget)  // 4: the end cut
    n--;
  tidySpaces(cp, n);
}
const char *const kRuler = "1234567890123456789012345678901";
void composeStreet(Guide &g) {
  if (g_streetRuler) {
    copyS(g.road, sizeof g.road, kRuler);
    return;
  }
  if (!g_streetMax)
    return;
  u32 cp[48], n = utf8Dec(g.road, cp, 48);
  fitStreetCp(cp, n, g_streetMax);
  while (n && cp[n - 1] == ' ')
    n--;
  utf8Enc(cp, n, g.road, sizeof g.road);
}
// ---- v1.8.02 (the owner, 2026-12-09): the time left on the street line ----
// The time left = the iPhone's arrival time (eta, UTC) - the head unit's clock (UTC), "h:mm". v1.8.03 (the owner: as Naver Map
// shows it): the minutes rounded down (59 s left: 0:00). While guiding: "0:14 · street" (cut at the cell's end, as any long
// street), with Setup > Time left before street name (hud_time_off: off). Only with the menu's 6WB (addrOn); without an arrival
// time the street line is as before.
// v1.8.03 departure screen (the owner, 2026-12-09), for a route loaded in this session (route state 3 seen by rghook, route_load_ms:
// not for one already running when CarPlay connects again): the street line "0:12 · 3.2km 남음 · destination" for kDepartMs from the
// route's start, whatever the time left switch says; the destination alone while the time left is 0:00 (Naver's first ticks before
// a route is found: the arrival time = now, no remaining distance) or there is no remaining distance. With a turn already there
// (the GPS has a fix) the turn's picture and distance at once, only the street line changes; without one (no GPS yet) the start
// marker's picture (type 11) and the distance and unit cells empty (the remaining distance is in the street line) until the first
// turn comes.
const u32 kDepartMs = 10000;
#ifdef HUD_FAKE_CLOCK
u32 g_fakeUtc;  // tests: the UTC clock, set by hand
u32 utcSec() {
  return g_fakeUtc;
}
#else
u32 utcSec() {  // 0: the head unit's clock not set
  hud_timespec t;
  if (clock_gettime(0 /* CLOCK_REALTIME */, &t) != 0 || t.sec < 1500000000L)
    return 0;
  return (u32)t.sec;
}
#endif
__attribute__((noinline)) u32 div60(u32 v) {
  return v / 60u;
}
u32 minutesLeft(u32 eta) {  // ~0: not known
  u32 now = utcSec();
  if (!eta || !now)
    return ~0u;
  u32 left = eta > now ? eta - now : 0;
  return div60(left);  // v1.8.03: rounded down
}
void hmText(u32 min, char *o, u32 cap) {  // 75 -> "1:15"
  u32 h = div60(min);
  snprintf(o, cap, "%u:%02u", h, min - h * 60);
}
void catS(char *d, u32 cap, const char *a) {
  u32 k = 0;
  while (k < cap && d[k])
    k++;
  for (const char *q = a; *q && k + 1 < cap; q++)
    d[k++] = *q;
  if (k < cap)
    d[k] = 0;
}
bool g_optAddr = true, g_optCompass = true, g_optSong = true;  // v1.8.03: Setup's options (optRead; v1.9.18: the time left out)
bool g_optCmpHdg;     // v2.9: Setup > Compass > The car's heading (hud_compass_heading); without it the arrow points to the north
bool g_optSongTitle;  // v2.9: Setup > Song title > Title only (hud_song_title)
bool g_optEta;  // v1.9.18: Setup > HUD: arrival time instead of time left (hud_eta, present = the arrival time)
bool g_optFast = true;  // v1.9.05: quick redraw on a new turn (v1.9.06: no Setup row, only the switch file hud_fast_off; optRead)
// v1.9.06 (the owner, 2026-12-11; the drive log: "0:00" and "0:01" in turn nine times before the arrival, the iPhone's arrival time
// moving a few seconds either way): the minutes shown go down and stay; one minute more is not shown, only more than one (the route
// changed). Per route (loadMs).
u32 minutesShown(const Guide &g) {
  static u32 last = ~0u, route;
  u32 m = minutesLeft(g.eta);
  if (route != g.loadMs) {
    route = g.loadMs;
    last = ~0u;
  }
  if (m == ~0u)
    return m;
  if (last != ~0u && m > last && m <= last + 1)
    return last;
  last = m;
  return m;
}
// v1.9.18 (the owner, 2026-12-14 22:25): the time left is no longer put before the street name (v1.8.02-v1.9.17: "0:14 · street",
// Setup > Time left before street name) nor in the departure line ("0:12 · 3.2km 남음" and the destination in turn): the HUD's
// bitmap shows the time and distance left (hudbg.h); the street line shows the destination while departing.
// v2.0 (issues #4 and #5, a 6WB in China; the owner, 2026-12-14 18:11): our own words on the cluster and the HUD ("목적지 도착")
// in the language of the iPhone's street names: Hangul -> Korean, Han characters without Hangul -> Chinese, else English. The last
// judgement is kept in hud_lang (the first connection: as the last one, never seen: Korean, as before)
volatile int g_lang = -1;  // -1 not known yet, 0 English, 1 Korean, 2 Chinese
bool g_langRead;
void langRead() {
  if (g_langRead)
    return;
  g_langRead = true;
  int fd = open(HUD_SWITCHES "hud_lang", 0);
  if (fd >= 0) {
    char b[4] = { 0 };
    long n = read(fd, b, 2);
    close(fd);
    if (n == 2)
      g_lang = b[0] == 'k' ? 1 : b[0] == 'z' ? 2 : b[0] == 'e' ? 0 : -1;
  }
}
void langSeen(const char *s) {
  langRead();
  bool hangul = false, han = false, letter = false, kana = false;
  for (const unsigned char *q = (const unsigned char *)s; *q;) {
    u32 c = *q;
    if (c < 0x80) {
      letter = letter || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
      q++;
    } else if ((c & 0xf0) == 0xe0 && q[1] && q[2]) {
      c = (c & 15) << 12 | (u32)(q[1] & 63) << 6 | (u32)(q[2] & 63);
      hangul = hangul || (c >= 0xac00 && c <= 0xd7a3) || (c >= 0x1100 && c <= 0x11ff) || (c >= 0x3130 && c <= 0x318f);
      han = han || (c >= 0x4e00 && c <= 0x9fff) || (c >= 0x3400 && c <= 0x4dbf);
      kana = kana || (c >= 0x3041 && c <= 0x30ff && c != 0x30fb);  // Japanese
      letter = letter || (c >= 0x0800 && c <= 0x1fff);  // Thai, Hindi, Georgian ... (0x1100-0x11ff: hangul, above)
      q += 3;
    } else if ((c & 0xe0) == 0xc0 && q[1]) {  // Latin with accents, Greek, Cyrillic, Hebrew, Arabic
      c = (c & 31) << 6 | (u32)(q[1] & 63);
      letter = letter || (c >= 0xc0 && c != 0xd7 && c != 0xf7);
      q += 2;
    } else
      q++;
  }
  int l = hangul ? 1 : kana ? 0 : han ? 2 : letter ? 0 : -1;
  if (l < 0 || l == g_lang)
    return;
  g_lang = l;
  int fd = open(HUD_SWITCHES "hud_lang", 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
  if (fd >= 0) {
    long w = write(fd, l == 1 ? "ko\n" : l == 2 ? "zh\n" : "en\n", 3);
    (void)w;
    close(fd);
  }
  logf1("CarPlayMenu: HUD: v2.0 our words in language %u (0 English, 1 Korean, 2 Chinese: the iPhone's street names)", (u32)l);
}
// v3.0: miles for our own distances (the drive's and the trip's, hudbg.h bgKm) where the iPhone writes its in miles, yards or feet; the
// last seen kept in hud_miles for the screen without a route ("1" / "0"; never seen: km)
volatile int g_miles = -1;
bool milesOn() {
  if (g_miles < 0) {
    int fd = open(HUD_SWITCHES "hud_miles", 0);
    char b[2] = { 0 };
    if (fd >= 0) {
      long n = read(fd, b, 1);
      (void)n;
      close(fd);
    }
    g_miles = b[0] == '1';
  }
  return g_miles == 1;
}
void unitsSeen(const Guide &g) {
  u32 u = g.remUnits <= 4 && g.rem ? g.remUnits : g.units;
  if (u > 4 || !(g.rem || g.dist))
    return;
  int mi = u == 1 || u >= 3;
  if (mi == (milesOn() ? 1 : 0))
    return;
  g_miles = mi;
  int fd = open(HUD_SWITCHES "hud_miles", 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
  if (fd >= 0) {
    long w = write(fd, mi ? "1" : "0", 1);
    (void)w;
    close(fd);
  }
  logT(mi ? "CarPlayMenu: HUD: v3.0 the iPhone writes miles: our own distances too" : "CarPlayMenu: HUD: v3.0 the iPhone writes km: our own distances too");
}
const char *langArrived() {  // the destination flag's street line
  langRead();
  return g_lang == 0 ? "Arrived"
         : g_lang == 2 ? "\xe5\x88\xb0\xe8\xbe\xbe\xe7\x9b\xae\xe7\x9a\x84\xe5\x9c\xb0"  // 到达目的地 (issue #5's own words)
                       : "\xeb\xaa\xa9\xec\xa0\x81\xec\xa7\x80 \xeb\x8f\x84\xec\xb0\xa9";  // 목적지 도착 (v1.7.11, the owner)
}
extern u32 g_departAt;  // routeScreen: the departure's start (0: none)
void routeFirst(Guide &g) {  // before the first turn: the start marker, the destination, the distance and unit cells empty
  copyS(g.road, sizeof g.road, g.dest);
  g.roadFrom = 0;
  g.active = true;
  g.type = 11;
  g.index = 0xfffdu;
  g.angle = 0;
  g.nl = g.nang = g.jtype = 0;
  g.dist = g.step = 0;
  g.hasNext = false;
  copyS(g.distS, sizeof g.distS, " ");
  g.units = 5;
}

// ---- drawing ------------------------------------------------------------------------------------------------------------------------
volatile int g_enabled;
bool g_shown, g_fresh = true;
// v1.7.10: a picture of ours is on the terminals (drawManeuver to drawClear). g_shown says the same but redrawSoon clears it to have
// the next step draw everything again, so a route that ended while a redraw was pending (a camera warning's end) left the last
// picture standing (2026-12-07 evening): the route's end goes by this one
bool g_onScreen;
u16 g_visible = 6;  // hBufB (a constant: no static initialiser in the plugin)
u32 g_lastType = ~0u, g_lastIndex = ~0u;
// the junction's and the lanes' sum (v1.9.05: out of the worker, for the quick look below too): a change redraws the picture
int guideJ(const Guide &g) {
  int jsum = (int)g.jtype * 7919 + (int)g.nang;
  for (u32 i = 0; i < g.nang; i++)
    jsum = jsum * 31 + g.ang[i];
  jsum = jsum * 131 + (int)g.nl;  // the lanes: a change redraws the picture
  for (u32 i = 0; i < g.nl; i++) {
    jsum = jsum * 31 + (int)g.lanes[i].status * 7 + g.lanes[i].hl;
    for (u32 j = 0; j < g.lanes[i].na; j++)
      jsum = jsum * 31 + g.lanes[i].ang[j];
  }
  return jsum;
}
int g_lastAngle, g_lastJ;
char g_lastRoad[96], g_lastNum[9], g_lastUnit[8];

u16 otherBuf(u16 b) {
  return b == hBufA ? hBufB : hBufA;
}
// the effect colour: hud_colour_day's while the HMI says day, else the effect colour
u8 fxColour() {
  return g_night == 0 && g_fxDay >= 0 ? (u8)g_fxDay : g_fxColour;
}
u8 toneColour(u32 t) {
  return t == 2 ? fxColour() : t == 1 ? g_fillDim : (u8)kFill;
}
Shape g_shape;
Polys g_polys;  // large: not on the worker thread's stack
bool g_blinking;
u32 g_level = ~0u, g_blinkTick;  // hud_fill / hud_blink state: the level drawn, both buffers hold a phase
// one picture into buffer buf (emptied first). level: the progress fill 0..8 (hud_fill); high: the blink's bright phase, the whole
// maneuver in the effect colour. The lanes are added after the effect, so they never fill or blink.
// v1.1: the new pictures (hudart.h), where they apply: a 6WB with its cluster box (hud_box_1), right-hand traffic, no effects, whole
// polygons, the copies mapped into a box. Else the drawings as before. v1.2: whatever hud_lane_row says (it only moves the lanes).
// v1.3: the new pictures on every 6WB by default; why not, else 0. Left-hand traffic, hud_box_2 "full", no hud_box_1 and the
// removed switches (hud_fill, hud_blink, hud_convex) no longer keep them off.
const char *artWhy(const Guide &g) {
  if (!g_6wb)
    return "not the 6WB layout: the 6WA, MINI and 6WB clusters drawing in the 6WA way keep the old pictures";
  if (!g_artSwitch)
    return "switch hud_art 0";
  if (g_artOff)
    return "the cluster or the HUD refused the new pictures";
  if (g.type >= 54)
    return "a maneuver type with no new picture";
  box1Ready();
  return 0;
}
bool artOn(const Guide &g) {
  const char *w = artWhy(g);
  static const char *last = "-";
  if (w != last) {
    last = w;
    char m[220];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.3: %s%s", w ? "old pictures: " : "new pictures", w ? w : "");
    if (g_log)
      logT(m);
  }
  return !w;
}
// v1.3: an answer to one of our AddPolygon calls (the cluster's or the HUD's), within 3 s of a new picture's call: 3 refusals and
// more refused than taken, and the new pictures are given up for this session (this cluster takes no concave polygons or so many
// points): the old ones are drawn at once, rather than nothing
void artAnswer(bool ok) {
  u32 t = nowMs();
  if (!g_artSentMs || g_artOff || t - g_artSentMs > 3000)
    return;
  if (ok) {
    g_artTaken++;
    return;
  }
  if (++g_artRefused >= 3 && g_artRefused > g_artTaken) {
    g_artOff = 1;
    logf1("CarPlayMenu: HUD: v1.3: %u new picture calls refused, %u taken: the old pictures from now on (this session)", g_artRefused,
          g_artTaken);
    redrawSoon();
  }
}
int laneCellOf(const Lane &L, bool lht = false);
// v1.3: left-hand traffic: the U-turns turn right, the on-ramp joins from the other side, roundabouts go clockwise; an off-ramp
// leaves on the side of its angle (else the driving side's), as in hudshapes.h. The new pictures are mirrored for these.
bool g_artMx;  // artSend: mirror this polygon's points (a turn picture about the box's centre, a lane about its cell's)
bool artMirror(const Guide &g) {
  bool lht = g.side == 1;
  u32 t = g.type;
  if (t == 8)
    return g.angle ? g.angle < 0 : lht;
  if (t == 4 || t == 18 || t == 26 || t == 9 || t == 6 || t == 7 || t == 19 || (t >= 28 && t <= 46))
    return lht;
  return false;
}
bool artPic(const Guide &g, art::Pic &p, art::Pic &num, int &cx, int &cy, int &rb) {
  u32 t = g.type;
  num.n = 0;
  rb = -1;
  if (t == 6 || t == 7 || t == 19 || (t >= 28 && t <= 46)) {
    int ga = g.side == 1 ? -g.angle : g.angle;  // v1.3: left-hand traffic: the right-hand ring's exit, mirrored (drawArt)
    int a = t == 19 ? -140 : ga < -150 ? -150 : ga > 150 ? 150 : ga;
    int best = -1, bd = 1000;
    for (int i = 0; i < art::kRbN; i++) {
      if (art::kRbAngle[i] == -140 && t != 19)
        continue;
      int dd = art::kRbAngle[i] - a;
      dd = dd < 0 ? -dd : dd;
      if (dd < bd) {
        bd = dd;
        best = i;
      }
    }
    if (best < 0)
      return false;
    p = art::kRb[best];
    rb = best;
    cx = art::kRbCentre[best][0];
    cy = art::kRbCentre[best][1];
    if (t >= 28)
      num = art::kNumber[t - 27];
    return true;
  }
  p = art::kTurn[t];
  return p.n > 0;
}
// sc: v1.4, a lane cell scaled to sc pixels high (its 38), else as drawn. A mirrored polygon is mirrored in its own frame first.
void artSend(u16 buf, u16 idx, const art::Poly &q, int dx, int dy, u16 flags = 0, int sc = 0, int slot = -1) {
  static u8 d[kPolyMsg];
  u32 k = q.n;
  if (k < 3 || k > kPolyPts)
    return;
  be16(d, buf);
  be16(d + 2, (u16)(idx | kArtFine | flags));
  d[4] = 3;
  d[5] = (u8)k;
  const short *pt = art::kPts + 2 * q.at;
  int mx = !g_artMx ? 0 : flags & kArtLane || sc ? art::kLaneW * art::kF : (70 + 170) * art::kF;  // v1.3: x -> mx - x
  u32 t = nowMs();
  g_artSentMs = t ? t : 1;
  for (u32 i = 0; i < k; i++) {
    int x = mx ? mx - pt[2 * i] : pt[2 * i], y = pt[2 * i + 1];
    if (sc) {
      x = (int)(((u32)(x < 0 ? 0 : x) * (u32)sc + 19) / 38u);
      y = (int)(((u32)(y < 0 ? 0 : y) * (u32)sc + 19) / 38u);
    }
    be16(d + 6 + 4 * i, (u16)(x + dx));
    be16(d + 8 + 4 * i, (u16)(y + dy));
  }
  g_pxSlot = slot;  // v1.6: mapFine may send this terminal's pixel polygon instead
  call(kAddPolygon, d, 6 + 4 * k);
  g_pxSlot = -1;
}
// v1.4: the lanes as boxes: at most max; with more the inside of the longest run of like lanes (the same drawing and state) is one
// box of dots ("..."), else (no run long enough) the lanes 3 to n-3. A lane's colour by its state: 5 the iPhone's recommended (2),
// 4 a lane that goes (1), 3 one that does not (0); a lane's way not taken (the grey of a lane with two ways) 3.
// v1.5.02: the picture draws every lane, up to 8 (max 8: never the dots; the lane row with 6 and the dots is gone, v1.5).
const int kMaxBoxes = 8;
struct LaneBox {
  int cell;    // hudart.h kLaneCell, -1: the dots
  u32 st;      // the lane's state (the dots: the highest of those left out)
};
u32 laneBoxes(const Guide &g, const int *cells, u32 nl, LaneBox *bx, u32 max) {
  u32 nb = 0;
  if (max > (u32)kMaxBoxes)
    max = kMaxBoxes;
  if (nl > 8)
    nl = 8;
  if (nl <= max) {
    for (u32 i = 0; i < nl; i++)
      bx[nb++] = {cells[i], g.lanes[i].status};
    return nb;
  }
  u32 bs = 0, bl = 1;
  for (u32 i = 0; i < nl;) {
    u32 j = i + 1;
    while (j < nl && cells[j] == cells[i] && g.lanes[j].status == g.lanes[i].status)
      j++;
    if (j - i > bl) {
      bs = i;
      bl = j - i;
    }
    i = j;
  }
  u32 cut0, cut1;  // the lanes cut0..cut1-1 become the dots
  if (bl >= 3 && nl - bl + 3 <= max) {
    cut0 = bs + 1;
    cut1 = bs + bl - 1;
  } else {
    cut0 = 2;
    cut1 = nl - 3;
  }
  u32 st = 0;
  for (u32 i = cut0; i < cut1; i++)
    if (g.lanes[i].status > st)
      st = g.lanes[i].status;
  for (u32 i = 0; i < nl; i++)
    if (i < cut0 || i >= cut1)
      bx[nb++] = {cells[i], g.lanes[i].status};
    else if (i == cut0)
      bx[nb++] = {-1, st};
  return nb;
}
// v1.6: a terminal here has a size the pixel pictures are drawn for: the pictures go slot by slot (hudartpx.h), else as before
bool pxFits() {
  if (!g_pxOn)
    return false;
  box2Ready();
  int s1 = arrowSide(g_box1.x1 - g_box1.x0, g_box1.y1 - g_box1.y0), s2 = arrowSide(g_box2.x1 - g_box2.x0, g_box2.y1 - g_box2.y0);
  for (int j = 0; j < 2; j++)
    if (s1 == art::px::kSide[j] || s2 == art::px::kSide[j])
      return true;
  return false;
}
// a lane's item flags for mapFine: lane i of nb in its fields (i < nb); a box's separator or dots with the fields swapped (nb, i: the
// first larger), so the item number keeps its 7 bits. 8 lanes fit (i 0..7, nb - 1 0..7); a box's own form needs nb <= 7, and the
// picture (up to 8 lanes) sends no box of its own (no separators, no dots), only the lane row (6) does
u16 laneItem(u32 i, u32 nb, bool box, u16 extra) {
  return (u16)(kArtLane | (box ? nb << 10 | i << 7 : i << 10 | (nb - 1) << 7) | extra);
}
u8 laneColour(u32 st) {
  return st >= 2 ? 5 : st == 1 ? 4 : 3;
}
// a lane cell's polygon's colour: its way to take in the lane's colour, the rest 3; a lane that goes, drawn without its way, whole
u8 laneColourOf(const LaneBox &b, const art::Poly &q) {
  if (!b.st)
    return 3;
  if (!art::kLaneCell[b.cell].go[0] || q.tone != 1)
    return laneColour(b.st);
  return 3;
}
// v1.4: the picture's lane boxes into a buffer, colour by colour (3, 4, then 5), through mapFine. v1.5: no separators (they were
// the cluster's lane row's only, taken out) and no dots (up to 8 lanes, all drawn).
void drawBoxes(u16 buf, u16 &idx, const LaneBox *bx, u32 nb, bool lht) {
  const u8 order[3] = {3, 4, 5};
  bool px = pxFits();
  u8 cur = 0;
  for (int oc = 0; oc < 3; oc++) {
    u8 col = order[oc];
    for (u32 i = 0; i < nb && idx < 128; i++) {
      const LaneBox &b = bx[i];
      if (b.cell < 0)
        continue;
      u16 fl = laneItem(i, nb, false, 0);
      const art::Pic &pc = px ? art::px::kLane[b.cell] : art::kLaneCell[b.cell].pic;  // v1.6: slots, else polygons
      for (u32 j = 0; j < pc.n && idx < 128; j++) {
        const art::Poly &q = art::kPolys[px ? art::px::kSlot[pc.at + j].base : pc.at + j];
        if (laneColourOf(b, q) != col)
          continue;
        if (cur != col)
          callHB(kSetFillColor, buf, cur = col);
        g_artMx = g_pxMx = lht;  // v1.3: left-hand traffic: each lane is the right-hand lane of the mirrored angles, mirrored back (laneCellOf)
        artSend(buf, idx++, q, 0, 0, fl, 0, px ? (int)(pc.at + j) : -1);
        g_artMx = g_pxMx = false;
      }
    }
  }
}
void hideMarker() {  // v1.0: the navigation's position marker, at most every 5 s
  static u32 hm;
  u32 hn = nowMs();
  if (!hm || hn - hm > 5000) {
    hm = hn ? hn : 1;
    callHB(kSetVisibility, 0x25, 0);
  }
}
// v1.2: the arrow at the top of the picture and the iPhone's lanes under it, in the same buffer (mapFine places both per terminal).
bool drawArt(u16 buf, const Guide &g) {
  art::Pic p, num;
  int cx = 0, cy = 0, rb = -1;
  if (!artPic(g, p, num, cx, cy, rb))
    return false;
  bool px = pxFits();  // v1.6: slot by slot
  art::Pic pp = rb >= 0 ? art::px::kRb[rb] : art::px::kTurn[g.type < 54 ? g.type : 0];
  art::Pic pnum = {0, 0};
  if (num.n && g.type >= 28 && g.type <= 46)
    pnum = art::px::kNumber[g.type - 27];
  u32 nl = g.nl > 8 ? 8 : g.nl;
  bool lht = g.side == 1;
  int cells[8];
  for (u32 i = 0; i < nl; i++)
    cells[i] = laneCellOf(g.lanes[i], lht);  // v1.3: an unknown lane is a plain one, the others stay
  callH(kRemoveAll, buf);
  callHB(kSetLineWidth, buf, (u8)g_lw);
  hideMarker();
  u32 tone = 99;
  u16 idx = 0;
  u16 big = g_artBig && !g.nl && !laneCellMode() ? kArtBig : 0;  // v1.7.06: the arrow has the whole box anyway
  bool mir = artMirror(g);
  for (u32 pass = 0; pass < 2; pass++) {
    const art::Pic &pc = px ? (pass ? pnum : pp) : (pass ? num : p);
    g_artMx = mir && !pass;  // v1.3: the exit number is never mirrored, only put at the mirrored ring's centre
    g_pxMx = mir;
    g_pxRb = pass ? rb : -1;
    int ncx = mir ? (70 + 170) * art::kF - cx : cx;
    for (u32 i = 0; i < pc.n && idx < 128; i++) {
      const art::Poly &q = art::kPolys[px ? art::px::kSlot[pc.at + i].base : pc.at + i];
      if (q.tone != tone) {
        tone = q.tone;
        callHB(kSetFillColor, buf, toneColour(tone));
      }
      artSend(buf, idx++, q, pass ? ncx : 0, pass ? cy : 0, big, 0, px ? (int)(pc.at + i) : -1);
    }
  }
  g_pxMx = false;
  g_pxRb = -1;
  if (!laneCellMode()) {  // v1.7.06: else in the lane cells (laneCellDraw)
    LaneBox bx[kMaxBoxes];
    u32 nb = laneBoxes(g, cells, nl, bx, kMaxBoxes);  // v1.5.02: every lane, up to 8
    drawBoxes(buf, idx, bx, nb, lht);  // v1.4
  }
  g_artMx = false;
  g_picPolys += idx;  // v1.6: the picture line
  return true;
}
bool miniPicture(u16 buf, const Guide &g);  // v1.9.10 (below)
void drawPicture(u16 buf, const Guide &g, u32 level, bool high) {
  if (miniPicture(buf, g))  // v1.9.10: a MINI's HUD (v2.7: and a 6WA's), this build's pictures at its own pixels
    return;
  if (artOn(g) && drawArt(buf, g))  // v1.1
    return;
  Shape &s = g_shape;
  s = shapeOf(g.type, g.angle, g.side, g.jtype, g.ang, g.nang);
  if (high)
    allTone(s, 0, 2);
  else
    applyFill(s, level);
  if (!smallHud())  // v1.9.10: a MINI's HUD has its lanes in the lane cells (miniLaneDraw); v2.7: a 6WA's too
    addLanes(s, g.lanes, g.nl, g.side == 1);  // the iPhone's lanes under the arrow, while it shows them
  g_extraItem = kExtraItem0;  // v1.6 (bugfinderx 1.6.2): the split parts' items (sendSplit)
  callH(kRemoveAll, buf);
  callHB(kSetLineWidth, buf, g_6wb ? (u8)g_lw : 0);  // 6WB: the outlines (polygon); JayJay: 6 looks right, 0x16 far too thick
  callHB(kSetFillColor, buf, kFill);          // as the BMW navigation does
  if (g_6wb)
    hideMarker();
  u32 tone = 0;
  if (g_concave) {  // whole polygons (always, unless the test switch hud_convex)
    mergePieces(s, g_polys);
    for (u32 i = 0; i < g_polys.n; i++) {
      const Poly &q = g_polys.q[i];
      if (q.t != tone) {
        tone = q.t;
        callHB(kSetFillColor, buf, toneColour(tone));
      }
      polygon(buf, (u16)i, q.p, q.n, true);
    }
  } else {
    for (u32 i = 0; i < s.n; i++) {
      if (s.t[i] != tone) {
        tone = s.t[i];
        callHB(kSetFillColor, buf, toneColour(tone));
      }
      polygon(buf, (u16)i, s.p[i], s.k[i]);
    }
  }
  g_picPolys += g_concave ? g_polys.n : s.n;  // v1.6: the picture line
}
// v1.1: a lane's cell (hudart.h kLaneCell): its ways (u U-turn, l left, x slight left, s straight, r right, y slight right; the
// thresholds of laneKind) to one of the drawn kinds, the way to take ("go") from the highlight, else its only way, none if not good
char laneWay(int a) {
  a = normLane(a);
  int m = a < 0 ? -a : a;
  return m <= 20 ? 's' : m < 60 ? (a < 0 ? 'x' : 'y') : m < 160 ? (a < 0 ? 'l' : 'r') : 'u';
}
bool strEq(const char *a, const char *b) {
  while (*a && *a == *b)
    a++, b++;
  return *a == *b;
}
int laneCellOf(const Lane &L0, bool lht) {
  Lane L = L0;
  if (lht) {  // v1.3: the mirror image of a right-hand lane: the angles mirrored here, the drawing mirrored back by artSend
    for (u32 j = 0; j < L.na && j < 4; j++)
      L.ang[j] = -L.ang[j];
    if (L.hl != 1000)
      L.hl = -L.hl;
  }
  bool has[128] = {false};
  u32 nw = 0;
  for (u32 j = 0; j < L.na; j++) {
    char w = laneWay(L.ang[j]);
    if (!has[(int)w])
      nw++;
    has[(int)w] = true;
  }
  if (L.hl != 1000 && !has[(int)laneWay(L.hl)]) {
    has[(int)laneWay(L.hl)] = true;
    nw++;
  }
  if (!nw) {
    has['s'] = true;
    nw = 1;
  }
  const char *kind;
  if (nw == 1)
    kind = has['u'] ? "u" : has['l'] ? "l" : has['r'] ? "l~" : has['x'] ? "x" : has['y'] ? "x~" : "s";
  else {
    bool u = has['u'], l = has['l'] || has['x'], s = has['s'], r = has['r'] || has['y'];
    if (r && u)  // no U-turn with a right way among the drawings: the U-turn left out
      u = false;
    kind = u && l && s ? "uls" : u && l ? "ul" : u && s ? "us" : l && s && r ? "lsr" : l && s ? "ls" : s && r ? "ls~" : l && r ? "lr"
         : u ? "u" : l ? "l" : r ? "l~" : "s";
  }
  const char *go = "";
  if (L.status) {
    char w = L.hl != 1000 ? laneWay(L.hl) : nw == 1 ? laneWay(L.na ? L.ang[0] : 0) : 0;
    if (w == 'x' || w == 'y')
      w = strEq(kind, "x") || strEq(kind, "x~") ? 'x' : w == 'x' ? 'l' : 'r';
    static char g1[2];
    g1[0] = w;
    g1[1] = 0;
    go = w ? g1 : "";
  }
  for (int i = 0; i < art::kLaneCellN; i++)
    if (strEq(art::kLaneCell[i].kind, kind) && strEq(art::kLaneCell[i].go, go))
      return i;
  for (int i = 0; i < art::kLaneCellN; i++)  // that way not drawn in this kind: without the highlight
    if (strEq(art::kLaneCell[i].kind, kind) && !art::kLaneCell[i].go[0])
      return i;
  for (int i = 0; i < art::kLaneCellN; i++)  // v1.3: a kind not drawn: a plain straight lane, grey (the other lanes still shown)
    if (strEq(art::kLaneCell[i].kind, "s") && !art::kLaneCell[i].go[0]) {
      logf1("CarPlayMenu: HUD: v1.3: a lane with no drawing of its own (%u ways): drawn as a plain one", nw);
      return i;
    }
  return -1;
}
// v1.7.06 (CPA_own): the lanes in each terminal's lane cell (laneCellMode), drawn into the cell not shown (0x23 / 0x24) and then
// swapped in (SwitchVisibility, and SetVisibility of both, as showBuf), so a new set of lanes never shows half drawn. Sent to each
// terminal itself (tSend), whatever the camera warning (the owner, 2026-12-06: the HUD's lane cell and the warning get on).
//   cluster (82/00), the lane row 283 x 40: the lane pictures as in the picture before (hudartpx.h kLane, 40 rows: the long stems
//     3 px shorter), every way; the way to take bright (4), the rest dark (3); with a recommended lane its way alone bright, every
//     other lane's dark (v1.7.07, the owner's rule of 2026-12-06; v1.7.06: colour 5 for the recommended lane); a lane's centre
//     every 40 px (8 lanes: 35), the row centred on the picture's centre (the box's: 116 for 37..195), kept inside the row; the two
//     cells are taken to share x 0 (the owner's Test: lane cell will tell).
//   HUD (82/02), the lane cell 184 x 17 at y 73..89 (v1.7.02: rows 73..89 seen, the cell's own y 0..16 never): one way a lane
//     (kSimple: straight, left, right, U-turn; slight turns as turns), a lane's centre every 22 px, centred on the box's (60: 24..96).
//     The way: a lane that goes, the way the iPhone highlights (none: its only way, else the maneuver's, else straight, a turn, the
//     U-turn); a lane that does not, what tells it apart: the U-turn, else a turn (both: the side of the row it is on), else
//     straight. Bright (4) with a recommended lane: that lane alone; without one: a lane that goes and has that way alone (a lane
//     with more ways that goes: its way, dark); none bright so: every lane that goes. The rest dark (3).
// Both cells cleared and hidden when the lanes go (no lanes, the route's end).
void tSend(u8 inst, u16 fkt, const u8 *d, u32 k);
void tHB(u8 inst, u16 fkt, u16 h, u8 b);
const u16 kLaneA = 0x23, kLaneB = 0x24;
const int kLcW[2] = {283, 184}, kLcY0[2] = {0, 73}, kLcPitchH = 22;
u16 g_laneShown[2];  // per terminal slot (0 the cluster): the lane cell shown, 0 none
u32 g_laneLogs;
// v1.9.10 (MINI): the 17-row lane drawings put into rows 1..16 of the cell (shinjy0720's MINI, car 2026-12-10: all 17 rows filled
// showed the arrows' tips faint), y -> 1 + (y * 16 + 8) / 17 by table (no division)
bool g_lcSq;
const unsigned char kLcSq[18] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 10, 11, 12, 13, 14, 15, 16, 17};
void lcPoly(u8 inst, u16 h, u16 idx, const short *pp, u32 k, int ox, int oy, bool mx, int wd) {
  static u8 d[kPolyMsg];
  if (k < 3 || k > kPolyPts)
    return;
  be16(d, h);
  be16(d + 2, idx);
  d[4] = 3;
  d[5] = (u8)k;
  for (u32 i = 0; i < k; i++) {
    int yy = pp[2 * i + 1];
    if (g_lcSq && yy >= 0 && yy <= 17)
      yy = kLcSq[yy];
    int x = pp[2 * i], y = yy + oy;
    x = (mx ? wd - 1 - x : x) + ox;
    x = x < 0 ? 0 : x > 1023 ? 1023 : x;
    y = y < 0 ? 0 : y > 1023 ? 1023 : y;
    be16(d + 6 + 4 * i, (u16)x);
    be16(d + 8 + 4 * i, (u16)y);
  }
  tSend(inst, kAddPolygon, d, 6 + 4 * k);
}
void lcFill(u8 inst, u16 h, u8 col) {
  u8 c[3] = {(u8)(h >> 8), (u8)h, col};
  tSend(inst, kSetFillColor, c, 3);
}
// the row's first lane: the row centred in its lane cell (v1.7.08). The lane cell sits centred under the picture cell (2026-12-07
// rulers: lane x = picture x + 31 on the cluster, + 32 on the HUD) and the arrow is centred in the picture cell, so the lanes stand
// under the arrow. (v1.7.06 / 07 took the arrow's centre in the picture's x for the lane cell's: 31 / 32 px left of the arrow.)
int lcLeft(int sl, u32 n, int pitch) {
  int span = pitch * (int)n, left = (kLcW[sl] - span) >> 1;
  return left < 0 ? 0 : left;
}
void lcCluster(u8 inst, u16 h, const LaneBox *bx, u32 nb, bool lht) {
  int pitch = nb <= 7 ? 40 : 35, left = lcLeft(0, nb, pitch);
  // v1.9.16 (the owner, 2026-12-14 17:08): a lane that can be taken bright as a recommended one, their ways to take; everything else
  // dark (v1.7.07: with a recommended lane only its way bright; no colour 5)
  static const u8 order[2] = {3, 4};
  u16 idx = 1;
  u8 cur = 0;
  for (int oc = 0; oc < 2; oc++) {
    u8 col = order[oc];
    for (u32 i = 0; i < nb && idx < 128; i++) {
      const LaneBox &b = bx[i];
      if (b.cell < 0)
        continue;
      const art::Pic &pc = art::px::kLane[b.cell];
      int ox = left + (int)i * pitch + ((pitch - art::px::kLaneW[0]) >> 1);
      for (u32 j = 0; j < pc.n && idx < 128; j++) {
        const art::px::Slot &sl = art::px::kSlot[pc.at + j];
        if (j && art::px::kSlot[pc.at + j - 1].at[0] == sl.at[0] && art::px::kSlot[pc.at + j - 1].n[0] == sl.n[0])
          continue;  // a repeat (the other terminal's set had more polygons)
        u8 c = laneColourOf(b, art::kPolys[sl.base]);
        c = c == 3 ? 3 : 4;
        if (c != col)
          continue;
        if (cur != col)
          lcFill(inst, h, cur = col);
        lcPoly(inst, h, idx++, art::px::kPts0 + 2 * sl.at[0], sl.n[0], ox, kLcY0[0], lht, art::px::kLaneW[0]);
      }
    }
  }
}
char lcMerge(char w) {  // slight turns as turns
  return w == 'x' ? 'l' : w == 'y' ? 'r' : w;
}
void lcHud(u8 inst, u16 h, const Guide &g, u32 nl, bool lht) {
  int glyph[8];
  bool bright[8], rec = false, any = false;
  for (u32 i = 0; i < nl; i++)
    rec = rec || g.lanes[i].status >= 2;
  char mw = lcMerge(laneWay(g.angle));
  for (u32 i = 0; i < nl; i++) {
    const Lane &L = g.lanes[i];
    bool has[128] = {false};
    u32 nw = 0;
    char only = 's';
    for (u32 j = 0; j < L.na && j < 4; j++) {
      char w = lcMerge(laneWay(L.ang[j]));
      if (!has[(int)w])
        nw++, only = w;
      has[(int)w] = true;
    }
    if (L.hl != 1000 && !has[(int)lcMerge(laneWay(L.hl))]) {
      char w = lcMerge(laneWay(L.hl));
      has[(int)w] = true;
      nw++, only = w;
    }
    if (!nw) {
      has['s'] = true;
      nw = 1;
    }
    char side = 2 * i + 1 < nl ? 'l' : 'r';  // the lane's side of the row (the middle one: right)
    char w;
    if (L.status) {
      if (L.hl != 1000)
        w = lcMerge(laneWay(L.hl));
      else if (nw == 1)
        w = only;
      else if (has[(int)mw])
        w = mw;
      else
        w = has['s'] ? 's' : has['l'] && has['r'] ? side : has['l'] ? 'l' : has['r'] ? 'r' : 'u';
      bright[i] = rec ? L.status >= 1 : nw == 1;  // v1.9.16: with a recommended lane, the lanes that can be taken too
    } else {
      w = has['u'] ? 'u' : has['l'] && has['r'] ? side : has['l'] ? 'l' : has['r'] ? 'r' : 's';
      bright[i] = false;
    }
    glyph[i] = w == 'l' ? 1 : w == 'r' ? 2 : w == 'u' ? 3 : 0;
    any = any || bright[i];
  }
  if (!any)  // a lane that goes shown bright whatever its other ways, so the row says where to go
    for (u32 i = 0; i < nl; i++)
      bright[i] = g.lanes[i].status != 0;
  int left = lcLeft(1, nl, kLcPitchH);
  u16 idx = 1;
  for (int pass = 0; pass < 2; pass++) {  // dark, then bright
    bool first = true;
    for (u32 i = 0; i < nl; i++) {
      if (bright[i] != (pass == 1))
        continue;
      if (first)
        lcFill(inst, h, pass ? 4 : 3);
      first = false;
      int k = glyph[i], wd = art::px::kSimpleW[k];
      const art::Pic &pc = art::px::kSimple[k];
      bool mx = lht && k == 3;  // left-hand traffic: the U-turn to the right
      for (u32 j = 0; j < pc.n; j++) {
        const art::Pic &q = art::px::kSimplePoly[pc.at + j];
        lcPoly(inst, h, idx++, art::px::kPtsS + 2 * q.at, q.n, left + (int)i * kLcPitchH + ((kLcPitchH - wd) >> 1), kLcY0[1], mx, wd);
      }
    }
  }
}
// v1.7.14: while the HUD yields to a speed camera warning (held), its lane cells get no visibility call and no 20e: lanes are
// emptied and drawn again in the cell shown (in place), none appear until the warning is over (its end draws everything again),
// and lanes going are emptied only. Car 2026-12-07 19:59 and 2026-12-08 09:25: the warning's camera picture went (our arrow back)
// right after our 204s on the HUD's lane cells during it; the warnings with none stayed. Car 2026-12-08 (Test: camera warning):
// in place shows the cell empty about 0.07 s and the arrows in about 0.3 s (8 lanes); drawing over without emptying overlays.
bool hudLaneHeld(int sl) {
  return sl == 1 && held();
}
void miniLaneHide();  // v1.9.10 (below)
void laneCellHide() {
  miniLaneHide();
  for (int sl = 0; sl < 2; sl++) {
    if (!g_laneShown[sl] || !g_hostOf[sl] || (sl && g_bgOn))  // v1.9.16: the HUD's are the bitmap's
      continue;
    u8 inst = instOf(sl);
    if (hudLaneHeld(sl)) {  // v1.7.14: emptied, kept shown
      tHB(inst, kRemoveAll, g_laneShown[sl], 0);
      continue;
    }
    tHB(inst, kRemoveAll, kLaneA, 0);
    tHB(inst, kRemoveAll, kLaneB, 0);
    tHB(inst, kSetVisibility, kLaneA, 0);
    tHB(inst, kSetVisibility, kLaneB, 0);
    g_laneShown[sl] = 0;
  }
}
void laneCellDraw(const Guide &g) {
  if (!laneCellMode())
    return;
  u32 nl = g.nl > 8 ? 8 : g.nl;
  if (!nl) {
    laneCellHide();
    return;
  }
  bool lht = g.side == 1;
  int cells[8];
  for (u32 i = 0; i < nl; i++)
    cells[i] = laneCellOf(g.lanes[i], lht);
  LaneBox bx[kMaxBoxes];
  u32 nb = laneBoxes(g, cells, nl, bx, kMaxBoxes);
  for (int sl = 0; sl < 2; sl++) {
    if (!g_hostOf[sl] || (sl && (!g_mirror || g_bgOn)))  // v1.9.16: the HUD's lanes are in the bitmap
      continue;
    u8 inst = instOf(sl);
    u16 shown = g_laneShown[sl], next = shown == kLaneA ? kLaneB : kLaneA;
    if (hudLaneHeld(sl)) {  // v1.7.14: in place in the cell shown; none shown: after the warning
      if (shown) {
        tHB(inst, kRemoveAll, shown, 0);
        lcHud(inst, shown, g, nl, lht);
      }
      static u32 said;
      if (said < 20 && g_log) {
        said++;
        logT(shown ? "CarPlayMenu: HUD: v1.7.14 lanes during a speed camera warning: drawn in place in the HUD's lane cell shown"
                   : "CarPlayMenu: HUD: v1.7.14 lanes during a speed camera warning: none shown on the HUD, drawn after it");
      }
      continue;
    }
    tHB(inst, kRemoveAll, next, 0);
    if (sl)
      lcHud(inst, next, g, nl, lht);
    else
      lcCluster(inst, next, bx, nb, lht);
    if (shown) {
      u8 d[4] = {(u8)(shown >> 8), (u8)shown, (u8)(next >> 8), (u8)next};
      tSend(inst, kSwitchVisibility, d, 4);
    }
    tHB(inst, kSetVisibility, next, 1);
    // v1.7.09: the other cell hidden every time, the first drawing too (shown 0). 2026-12-07 video (Test: lane row): while 36 is
    // shown the lane row 35 under it is dimmed (36's own drawing is not), and drawing 35 again showed 36 again; v1.7.06-08 left 36
    // as it was on the first drawing after the lanes were hidden, so those lanes stayed dim until the next update
    tHB(inst, kSetVisibility, next == kLaneA ? kLaneB : kLaneA, 0);
    if (shown)
      tHB(inst, kRemoveAll, shown, 0);
    g_laneShown[sl] = next;
  }
  if (g_laneLogs < 20 && g_log) {
    g_laneLogs++;
    logf1("CarPlayMenu: HUD: v1.7.06 lanes in the lane cells: %u lanes", nl);
  }
}
// ===== v1.9.10 MINI port (see miniHud) =====
// the MINI HUD's lane cells (shinjy0720's build: the F54's set-up, frame item pictures 9 / 10, 184 x 17); hud_mini_lanes "<A> <B>"
// other handles
u16 g_mlA = 9, g_mlB = 10, g_mlShown;
bool g_mlRead;
void miniCells() {
  if (g_mlRead)
    return;
  g_mlRead = true;
  u32 v[2];
  if (readNums("hud_mini_lanes", v, 2) == 2 && v[0] && v[1] && v[0] < 0x100 && v[1] < 0x100 && v[0] != v[1]) {
    g_mlA = (u16)v[0];
    g_mlB = (u16)v[1];
  }
  logf1("CarPlayMenu: HUD: v1.9.10 MINI or 6WA HUD: lane cells %u / %u", g_mlA, g_mlB);
}
void miniLaneHide() {
  if (!g_mlShown)
    return;
  callH(kRemoveAll, g_mlA);
  callH(kRemoveAll, g_mlB);
  callHB(kSetVisibility, g_mlA, waCar());  // v2.7: a 6WA's stay as a pair in use, one shown (empty) and one hidden: the BMW
  callHB(kSetVisibility, g_mlB, 0);        // navigation may only swap them
  g_mlShown = 0;
}
// the other lane cell drawn and shown, then the one shown before hidden and emptied (as laneCellDraw); while a speed camera warning
// holds the HUD, nothing (the warning's end draws everything again)
u16 miniCellNext() {
  miniCells();
  return g_mlShown == g_mlA ? g_mlB : g_mlA;
}
void miniCellShow(u16 next) {
  if (g_mlShown) {
    u8 d[4] = {(u8)(g_mlShown >> 8), (u8)g_mlShown, (u8)(next >> 8), (u8)next};
    call(kSwitchVisibility, d, 4);
  }
  callHB(kSetVisibility, next, 1);
  callHB(kSetVisibility, next == g_mlA ? g_mlB : g_mlA, 0);
  if (g_mlShown)
    callH(kRemoveAll, g_mlShown);
  g_mlShown = next;
}
u32 g_mlKey;  // v2.7: what the lane cell shows
u32 miniLaneKey(const Guide &g, u32 nl) {
  u32 h = 5381 + nl;
  for (u32 i = 0; i < nl; i++) {
    const Lane &L = g.lanes[i];
    h = h * 33 + L.status;
    h = h * 33 + (u32)(L.hl + 2000);
    for (u32 j = 0; j < L.na && j < 4; j++)
      h = h * 33 + (u32)(L.ang[j] + 2000);
  }
  return h * 33 + (u32)(g.angle + 2000) + g.side;
}
// v2.7: a 6WA's HUD while a speed camera warning holds the drawing (worker): the arrow and the texts wait, the lanes change in the
// cell shown (as the 6WB HUD's since v1.7.14: no visibility call, no swap); with none shown they wait too
void waLanesHeld(const Guide &g) {
  u32 nl = g.nl > 8 ? 8 : g.nl, key = miniLaneKey(g, nl);
  if (!g_mlShown || key == g_mlKey)
    return;
  g_mlKey = key;
  callH(kRemoveAll, g_mlShown);
  if (nl) {
    g_lcSq = true;
    lcHud(g_inst, g_mlShown, g, nl, g.side == 1);
    g_lcSq = false;
  }
  static u32 said;
  if (said < 20 && g_log) {
    said++;
    logf1("CarPlayMenu: HUD: v2.7 6WA HUD: %u lanes during a speed camera warning, in the lane cell shown", nl);
  }
}
void miniLaneDraw(const Guide &g) {
  if (!smallHud() || held())
    return;
  u32 nl = g.nl > 8 ? 8 : g.nl;
  g_mlKey = miniLaneKey(g, nl);
  if (!nl) {
    miniLaneHide();
    return;
  }
  u16 next = miniCellNext();
  callH(kRemoveAll, next);
  callHB(kSetLineWidth, next, 0);
  g_lcSq = true;
  lcHud(g_inst, next, g, nl, g.side == 1);  // the 6WB HUD's lane drawings: 22 px a lane, centred, bright 4 / dark 3
  g_lcSq = false;
  miniCellShow(next);
  static u32 said;
  if (said < 20 && g_log) {
    said++;
    logf1(miniHud() ? "CarPlayMenu: HUD: v1.9.10 MINI HUD: %u lanes in the lane cell" : "CarPlayMenu: HUD: v2.7 6WA HUD: %u lanes in the lane cell", nl);
  }
}
// the turn picture at the HUD's own pixels (hudartpx.h, the 72 px set) in the middle of the 120 x 72 buffer (v2.7: a 6WA's 126 x 77); a roundabout's exit
// number at its ring's centre. 3 refused pictures (artAnswer) and the old drawing comes back for the session.
void miniSlot(u16 buf, u16 idx, const short *pp, u32 k, int ox, int oy, bool mx, int ax, int ay) {
  static u8 d[kPolyMsg];
  if (k < 3 || k > kPolyPts)
    return;
  be16(d, buf);
  be16(d + 2, idx);
  d[4] = 3;
  d[5] = (u8)k;
  for (u32 i = 0; i < k; i++) {
    int x = pp[2 * i] + ax, y = pp[2 * i + 1] + ay + oy;
    x = (mx ? art::px::kSide[1] - 1 - x : x) + ox;
    be16(d + 6 + 4 * i, (u16)(x < 0 ? 0 : x));
    be16(d + 8 + 4 * i, (u16)(y < 0 ? 0 : y));
  }
  call(kAddPolygon, d, 6 + 4 * k);
}
bool miniPicture(u16 buf, const Guide &g) {
  if (!smallHud() || !g_artSwitch || g_artOff || g.type >= 54)
    return false;
  art::Pic p, num;
  int cx = 0, cy = 0, rb = -1;
  if (!artPic(g, p, num, cx, cy, rb))
    return false;
  const art::Pic pp = rb >= 0 ? art::px::kRb[rb] : art::px::kTurn[g.type];
  art::Pic pn = {0, 0};
  if (rb >= 0 && g.type >= 28 && g.type <= 46)
    pn = art::px::kNumber[g.type - 27];
  bool mir = artMirror(g);
  const int ox = ((miniHud() ? 120 : (int)g_fitW) - art::px::kSide[1]) >> 1;  // 24; a 6WA: 27
  callH(kRemoveAll, buf);
  callHB(kSetLineWidth, buf, 0);
  u32 t = nowMs();
  g_artSentMs = t ? t : 1;  // artAnswer counts the refusals
  u16 idx = 0;
  int tone = -1;
  for (int pass = 0; pass < 2; pass++) {
    const art::Pic &pc = pass ? pn : pp;
    int ax = 0, ay = 0;
    if (pass && pc.n) {  // the number: never mirrored, at the (mirrored) ring's centre
      const unsigned char *c = art::px::kRbCentre[rb] + 3;
      ax = mir ? c[2] : c[0];
      ay = c[1];
    }
    for (u32 i = 0; i < pc.n && idx < 128; i++) {
      const art::px::Slot &sl = art::px::kSlot[pc.at + i];
      if (i && art::px::kSlot[pc.at + i - 1].at[1] == sl.at[1] && art::px::kSlot[pc.at + i - 1].n[1] == sl.n[1])
        continue;  // a repeat (the cluster's set had more polygons)
      int tn = art::kPolys[sl.base].tone;
      if (tn != tone)
        callHB(kSetFillColor, buf, toneColour((u32)(tone = tn)));
      miniSlot(buf, idx++, art::px::kPts1 + 2 * sl.at[1], sl.n[1], ox, 0, mir && !pass, ax, ay);
    }
  }
  g_picPolys += idx;
  static u32 said;
  if (said < 10 && g_log) {
    said++;
    logf1(miniHud() ? "CarPlayMenu: HUD: v1.9.10 MINI HUD: turn %u drawn at the HUD's own pixels"
                    : "CarPlayMenu: HUD: v2.7 6WA HUD: turn %u drawn at the HUD's own pixels", g.type);
  }
  return true;
}
// the distance bar (shinjy0720's, MINI car log 2026-12-09: the BMW navigation sends 227 [00 16][metres u32, 500 at most][00], from
// 500 m down to 0): the set-up's bar, else 0x16; shown within 500 m with its range 0..500 set once (229, the first form), the
// metres when they moved 5 m, ending byte 02 (ours). Hidden beyond 500 m, at the route's end, and while a warning holds the HUD.
u16 miniBarH() {
  return hBar ? hBar : 0x16;
}
void miniBarHide() {
  if (!g_mbShown)
    return;
  callHB(kSetVisibility, miniBarH(), 0);
  g_mbShown = g_mbRange = false;
}
void miniBar(const Guide &g) {
  if (!miniHud())
    return;
  if (held())
    return;
  u16 h = miniBarH();
  if (!g.active || g.arrived || !g.dist || g.dist > 500) {
    miniBarHide();
    return;
  }
  int val = (int)g.dist;
  if (!g_mbShown || !g_mbRange) {
    callHB(kSetVisibility, h, 1);
    u8 r[18];
    memset(r, 0, 18);
    be16(r, h);
    r[10] = (u8)(500 >> 8);
    r[11] = (u8)500;
    r[16] = 1;
    call(0x229, r, 18);
    g_mbShown = g_mbRange = true;
    g_mbVal = -100;
  }
  int dv = val - g_mbVal;
  if (dv >= 5 || dv <= -5) {
    u8 d[7] = {(u8)(h >> 8), (u8)h, 0, 0, (u8)(val >> 8), (u8)val, 0x02};
    call(0x227, d, 7);
    g_mbVal = val;
  }
}
// the compass without a route: the HUD's card (compass cell 2, as the 6WB HUD's) in the picture buffer, its tape (cell 3) in the
// lane cells
void showBuf(u16 old, u16 now);
u32 cmpCell(u8 inst, u16 h, int cell, int dir, bool lost, bool night6, int ox, int oy, bool merge);
int cmpArrow(int dir);
u32 miniCompass(int dir, bool lost, bool merge) {
  bool night6 = g_night == 1;
  u16 hidden = otherBuf(g_visible);
  callH(kRemoveAll, hidden);
  callHB(kSetLineWidth, hidden, 0);
  u32 sent = cmpCell(g_inst, hidden, 2, cmpArrow(dir), lost, night6, 24, 0, merge);
  showBuf(g_visible, hidden);
  callH(kRemoveAll, g_visible);
  g_visible = hidden;
  if (held())
    return sent;
  u16 next = miniCellNext();
  callH(kRemoveAll, next);
  callHB(kSetLineWidth, next, 0);
  sent += cmpCell(g_inst, next, 3, dir, lost, night6, 0, kLcY0[1], merge);
  miniCellShow(next);
  return sent;
}
// The buffer now shown: SwitchVisibility, as the navigation does; on a 6WB also SetVisibility of both planes (1.3.2), as
// nbt-android-auto's car-verified 6WB sender does (it shows 0x1F with 204 and hides 0x20 itself, and never relies on the swap).
void showBuf(u16 old, u16 now) {
  switchVis(old, now);
  if (g_6wb) {
    callHB(kSetVisibility, now, 1);
    callHB(kSetVisibility, old, 0);
  }
}
u32 g_firstMs;  // the session's first picture, for one summary line 3 s later (worker)
// v1.6.05 (CPA_own): CarPlay's distance to the next maneuver on the distance bar (cell 0x35, the one the BMW navigation counts a
// speed camera down on), from 500 m: 500 m = full, sent again whenever it moved 5 m or more, hidden at 0 m, beyond 500 m, at the
// route's end. Ending byte 02 (shown in the car 2026-12-04, as 00 was) marks ours (onData).
// Through call(): while the HUD yields to a warning (held) only the cluster gets it, and after the warning both get it again. Only
// with the menu's car type 6WB (fixedHandles: the cell measured in this car).
// v1.6.07: the bar's scale. Car 2026-12-04 (Test: bar scale): with nothing set, values 0..255 (255 and more full), the ending byte
// changes nothing, the cluster and the HUD apart; but after a camera warning the HUD's bar was full at 500 or 200 (the warning's
// start), and that stayed for ours. The terminal has PotentiometerSetRange (fkt 229, in the cluster's function list 229-22A; the
// name and the form u16,u8,i32,i8,i32,i8,i32,i8 read from the navigation by nbt-android-auto, never sent by anyone, never seen in our
// logs). Car 2026-12-04 (Test: bar range, HUD): 229 sets the range, and it stays until set again (a value alone keeps it). So
// v1.6.08: 229 with the range 0..500 (form rgVar) once when the bar is shown, which is also after every speed camera warning (its
// end redraws everything: redrawSoon, g_rbShown false; the navigation sets its own range for its warning), then the metres only.
// Until a 229 is answered (op d), the value goes scaled to 0..255 (500 m = 255); a 229 refused sends the next form with the next
// value; after three refused forms 229 is no longer sent (scaled values only). (v1.6.07: 229 before every value.)
const u32 kRouteBarMax = 500, kRouteBarStep = 5;
bool g_rbShown;
u32 g_rbLast;
volatile u32 g_rgVar;    // the 229 form tried (0..2; 3: all refused)
volatile u32 g_rgOk;     // a 229 of ours answered (op d) with the form g_rgVar
volatile u32 g_rgSaid;   // log lines about 229 answers
volatile u32 g_rgSent = ~0u;  // the form of the last 229 sent
volatile u32 g_rgRetry;       // a form refused: the next form with the next value (v1.6.08)
const u32 kRgForms = 3;
// PotentiometerSetRange [cell u16][a u8][min i32][i8][max i32][i8][x i32][i8]; the forms: a 0 and x 1 (a step?), a 1 and x 1, a 0
// and x 0. All i8 bytes 0 (227's own ending byte changed nothing).
u32 rangeMsg(u8 *d, u32 form, u32 max) {
  memset(d, 0, 18);
  d[0] = 0x00;
  d[1] = 0x35;
  d[2] = form == 1 ? 1 : 0;
  // min 0 at d[3..6], its byte d[7]
  d[8] = (u8)(max >> 24);
  d[9] = (u8)(max >> 16);
  d[10] = (u8)(max >> 8);
  d[11] = (u8)max;
  // d[12]: max's byte
  d[16] = form == 2 ? 0 : 1;  // x (i32 d[13..16])
  return 18;
}
// onData: an answer to a 229 of ours (either terminal)
void rangeAnswer(u8 inst, u8 op, const u8 *d, u32 n) {
  u32 var = g_rgVar;
  if (var >= kRgForms || var != g_rgSent)  // both terminals answer one 229: a form counts once
    return;
  if (op == kOpResultAck) {
    if (!g_rgOk && g_rgSaid < 20 && g_log) {
      g_rgSaid++;
      char m[160];
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.6.07 bar range (229) form %u answered by 82/%02x: the bar now gets metres (0..500)", var, inst);
      logT(m);
    }
    g_rgOk = 1;
  } else if (op == 9 || op == 0xF) {
    if (g_rgSaid < 20 && g_log) {
      g_rgSaid++;
      char m[200];
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.6.07 bar range (229) form %u refused by 82/%02x: code %02x, info %02x%s", var, inst,
               errCode(op, d, n), op == 9 && n >= 4 ? d[3] : n >= 2 ? d[1] : 0,
               var + 1 < kRgForms ? " (the next form at the next value)" : " (no more forms: scaled values 0..255 only)");
      logT(m);
    }
    g_rgOk = 0;
    g_rgVar = var + 1;
    g_rgRetry = 1;
  }
}
// v2.5: a speed camera warning counts down on the HUD's distance bar, but the BMW navigation sends only the bar's values, never its
// visibility: hidden by us before (the turn further than 500 m, or the extended bitmap, which has a bar of its own) it stayed away for
// the whole warning. So it is shown when the warning's first value comes and hidden again after it; the next distance (routeBar) shows
// ours if it is time for it. Worker, every tick.
void hudBarStep() {
  if (!g_6wb || !g_mirror || !g_hostOf[1] || !fixedHandles() || miniHud()) {
    g_hudBarLent = false;
    return;
  }
  if (barHold() && g_hudBarOff) {
    tHB(2, kSetVisibility, 0x35, 1);
    g_hudBarOff = false;
    g_hudBarLent = true;
    if (g_log)
      logT("CarPlayMenu: HUD: v2.5 the HUD's distance bar shown for the camera warning");
  } else if (g_hudBarLent && !held()) {
    tHB(2, kSetVisibility, 0x35, 0);
    g_hudBarOff = true;
    g_hudBarLent = false;
    g_rbShown = false;
  }
}
void routeBarHide() {
  if (!g_rbShown)
    return;
  callHB(kSetVisibility, 0x35, 0);
  g_rbShown = false;
}
void routeBar(const Guide &g) {
  if (!fixedHandles() || !g_6wb)
    return;
  u32 d = g.dist;
  if (!g.active || g.arrived || !d || d > kRouteBarMax) {
    if (g_rbShown && g_log)
      logf1("CarPlayMenu: HUD: v1.6.05 distance bar hidden at %u m", d);
    routeBarHide();
    return;
  }
  if (g_rbShown && (d > g_rbLast ? d - g_rbLast : g_rbLast - d) < kRouteBarStep)
    return;
  if (!g_rbShown) {
    callHB(kSetVisibility, 0x35, 1);
    if (g_log)
      logf1("CarPlayMenu: HUD: v1.6.07 distance bar shown at %u m", d);
  }
  u32 var = g_rgVar;
  if (var < kRgForms && (!g_rbShown || g_rgRetry)) {  // v1.6.08: the range once on showing (and after a refused form)
    u8 r[18];
    g_rgRetry = 0;
    g_rgSent = var;
    call(0x229, r, rangeMsg(r, var, kRouteBarMax));
  }
  u32 val = var < kRgForms && g_rgOk ? d : (d * 255 + kRouteBarMax / 2) / kRouteBarMax;
  u8 v[7] = {0x00, 0x35, 0, 0, (u8)(val >> 8), (u8)val, 0x02};
  call(0x227, v, 7);
  g_rbShown = true;
  g_rbLast = d;
}
bool g_firstDone;
void drawManeuver(const Guide &g, const char *dn, const char *du, u32 level = 0) {
  bool start = !g_onScreen;  // v1.7.14: a route's first picture (nothing of ours on screen)
  g_addrShown = false;  // v1.8.01: the route's guidance in place of the position
  g_cmpDir = -1;        // v1.8.02: and of the compass
  u16 hidden = otherBuf(g_visible);
  drawPicture(hidden, g, level, false);
  showBuf(g_visible, hidden);
  callH(kRemoveAll, g_visible);
  g_visible = hidden;
  if (!g_firstDone && !g_firstMs) {
    u32 t = nowMs();
    g_firstMs = t ? t : 1;
  }
  if (g_fresh) {
    callHB(kSetVisibility, hStreet, 1);
    callHB(kSetVisibility, hDist, 1);
    callHB(kSetVisibility, hUnit, 1);
    g_fresh = false;
  }
  setText(hStreet, g.road);
  setText(hDist, dn);
  setText(hUnit, du);
  callHB(kSetVisibility, hFrame, 1);
  laneCellDraw(g);  // v1.7.06
  miniLaneDraw(g);  // v1.9.10
  // The frame's distance bar (its handle known from the set-up): we never set its value, so it would show whatever the cluster has
  // (an F30 6WB showed a bar over the speed, PR #13): hidden, on both terminals.
  if (hBar && !fixedHandles() && !miniHud())  // v1.6.05: with the fixed 6WB handles the bar is CarPlay's distance (routeBar); v1.9.10: a MINI's HUD, miniBar
    callHB(kSetVisibility, hBar, 0);
  for (u32 i = 0; i < g_nHide; i++)  // hud_hide: surfaces the cluster shows itself over other content (this terminal only)
    callHB(kSetVisibility, g_hide[i], 0, true);
  // v1.7.14: the HUD's distance and unit too far right from the ignition (2026-12-07/08, every drive) until the BMW navigation's
  // speed camera sequence; car 2026-12-08 (Test: HUD text shift, Test: camera warning): c07 00 26 00 17 02 to the HUD took the
  // shifted distance and unit away and the texts written again (as always, ISO) came in their place; once right, they stayed (our
  // redraws, clears, route starts, c07 again). So at every route's first picture: c07 to the HUD, then the three texts again (the
  // BMW navigation's order). With the menu's 6WB (fixedHandles) and copies on the HUD only, not while it yields to a warning.
  if (start && fixedHandles() && g_mirror && g_hostOf[1] && !held()) {
    u8 d[5] = {0x00, 0x26, 0x00, 0x17, 0x02};
    tSend(2, 0xC07, d, 5);
    setText(hStreet, g.road);
    setText(hUnit, du);
    setText(hDist, dn);
    static u32 said;
    if (said < 20 && g_log) {
      said++;
      logT("CarPlayMenu: HUD: v1.7.14 a route's first picture: c07 to the HUD and the texts again (the HUD's text shift)");
    }
  }
  g_shown = true;
  g_onScreen = true;
}
void drawClear() {  // the state the BMW navigation leaves the terminal in at the end of a route
  if (g_bgOn && !bgArriving())
    bgHide(false);  // v1.9.16; v1.9.18: the HUD's arrival screen stays its 30 s
  callHB(kSetVisibility, hFrame, 0);
  callH(kRemoveAll, hBufA);
  callH(kRemoveAll, hBufB);
  if (g_visible != hBufB) {
    switchVis(hBufA, hBufB);
    g_visible = hBufB;
  }
  setText(hStreet, "");
  setText(hDist, "");
  setText(hUnit, "");
  callHB(kSetVisibility, hStreet, 0);
  routeBarHide();  // v1.6.05
  miniBarHide();   // v1.9.10
  laneCellHide();  // v1.7.06 (v1.9.10: and a MINI's lane cells)
  g_shown = false;
  g_onScreen = false;
  g_fresh = true;
  g_lastType = g_lastIndex = ~0u;
  g_blinking = false;
  g_level = ~0u;
  g_addrShown = false;  // v1.8.01
  g_cmpDir = -1;        // v1.8.02
}
// ---- v1.8.01: the position without a route (the owner, 2026-12-09) ----
// No CarPlay route and nothing of ours on show: the panel (23) with the BMW navigation's position (posSeen) in the street line,
// "dong · road", the dong alone when the 27b has no road (the last road is not kept), nothing when it is empty (02 00): the panel
// hidden. The pictures, lanes and the bar stay empty. The first showing does what a route's first picture does against the HUD's
// text shift (c07, then the texts again; v1.7.14). A CarPlay route takes over (drawManeuver), its end comes back here (drawClear).
// During a speed camera warning the texts go to the cluster only (setText, mirrorHost), and when it is over all is written again
// (redrawSoon / g_barWas). Only with the menu's 6WB types (fixedHandles: the cells measured in this car).
// v1.9.04 (the owner, 2026-12-11, v2.0's other cars, for the cafe's 6WA owners to try): with the menu's "BMW 6WA" (not Automatic,
// so no other 6WA changes) the same in the 6WA layout: its panel 1, street 2, distance 3, unit 4, the compass in its picture box
// (compass cell 4, cmp6wa). Untried on a 6WA: whether its cluster shows our panel without the BMW navigation's guidance, takes ":"
// in the distance cell, and gets the BMW navigation's position (27b) and GPS (c17) as the 6WB car does.
bool miniHud();
bool addrOn() {  // v1.9.10: and a MINI's HUD (miniHud): the position screen only, not the route's texts (routeTextOn)
  return (fixedHandles() && g_6wb) || (g_car == kCar6wa && !g_6wb) || miniHud();
}
// v1.9.04: the route's texts (the time left, the departure line and its start marker) where the position screen is (both 6WB and the
// menu's 6WA)
bool routeTextOn() {
  return (fixedHandles() && g_6wb) || (g_car == kCar6wa && !g_6wb);
}
void addrText(const PosTexts &t, char *o, u32 cap) {  // field 2 the dong, field 3 the road
  u32 k = 0;
  const char *dong = t.n >= 3 ? t.f[2] : "", *road = t.n >= 4 ? t.f[3] : "";
  for (const char *q = dong; *q && k + 1 < cap; q++)
    o[k++] = *q;
  if (*road && k) {
    const char *sep = " \xc2\xb7 ";  // " · "
    for (const char *q = sep; *q && k + 1 < cap; q++)
      o[k++] = *q;
  }
  for (const char *q = road; *q && k + 1 < cap; q++)
    o[k++] = *q;
  o[k] = 0;
}
// ---- v1.8.02 (the owner, 2026-12-09): the compass without a route ----
// The picture cell: a card that turns under a fixed pointer; the lane cells: a tape (the cluster's with a pointer and NE etc., the
// HUD's with N E S W only). 16 headings (22.5 degrees), drawn from src/hudcompass.h (at each terminal's pixels, made by
// tools/art/compass_px.py). The heading is the BMW navigation's (c17): a new direction only at 5 km/h or more and 3 degrees past the
// sector's edge; with the GPS lost (byte 8 not 04, or no c17 for 3 s) it stays where it was, all in colour 3 and without the
// pointer. The HUD at night: the N in colour 6 (8 is orange like 4 there), so a day / night change draws it again. Each piece goes
// as a polygon of its own (cmpCell; the car-verified way, about 80 calls a change); Test: v1.8.02 joins a colour's pieces with
// zero-width bridges instead (merge) to see whether the car leaves the bridges out. Into the picture buffer not shown and the lane
// cell not shown, then swapped in, as a maneuver's picture and lanes are. During a speed camera warning only the cluster's
// card; v1.9.02 (the owner, 2026-12-10): the HUD's tape too, in place in its lane cell shown, as the route's lanes (hudLaneHeld).
bool g_cmpLost, g_cmpNight;
u32 g_cmpLogs;
__attribute__((noinline)) u32 div225(u32 v) {
  return v / 225u;
}
// one cell's pieces for a heading into handle h; returns the polygons sent
u32 cmpCell(u8 inst, u16 h, int cell, int dir, bool lost, bool night6, int ox, int oy, bool merge) {
  const compass::Dir &D = compass::kDir[cell][dir & 15];
  static short buf[2 * kPolyPts];
  short ent[2 * 64];
  u32 bn = 0, cnt = 0, sum = 0, sent = 0;
  int cur = -1;
  u16 idx = 1;
  auto flush = [&]() {
    if (!cnt)
      return;
    for (int i = (int)cnt - 2; i >= 1; i--) {  // back along the bridges to the first piece (the ring closes to it)
      buf[2 * bn] = ent[2 * i];
      buf[2 * bn + 1] = ent[2 * i + 1];
      bn++;
    }
    if (cnt == 1)
      bn--;  // a piece alone: without its first corner again
    lcPoly(inst, h, idx++, buf, bn, ox, oy, false, 0);
    sent++;
    bn = cnt = sum = 0;
  };
  for (u32 i = 0; i < D.n; i++) {
    const compass::Piece &P = compass::kPiece[D.at + i];
    if (lost && P.flag == 1)
      continue;
    int col = lost ? 3 : P.flag == 2 && night6 ? 6 : P.col;
    const short *pp = compass::kPts + 2 * P.at;
    if (col != cur) {
      if (merge)
        flush();
      lcFill(inst, h, (u8)col);
      cur = col;
    }
    if (!merge) {
      lcPoly(inst, h, idx++, pp, P.n, ox, oy, false, 0);
      sent++;
      continue;
    }
    if (cnt && (sum + P.n + 1 + cnt - 1 > kPolyPts || cnt >= 64))  // the joined polygon would pass 96 corners
      flush();
    for (u32 k = 0; k < P.n; k++) {
      buf[2 * bn] = pp[2 * k];
      buf[2 * bn + 1] = pp[2 * k + 1];
      bn++;
    }
    buf[2 * bn] = pp[0];
    buf[2 * bn + 1] = pp[1];
    bn++;
    ent[2 * cnt] = pp[0];
    ent[2 * cnt + 1] = pp[1];
    cnt++;
    sum += P.n + 1;
  }
  if (merge)
    flush();
  return sent;
}
// v1.9.04: the 6WA layout's compass: cell 4 (100 x 100 px) into the 6WA box (70,20)-(170,120) through polygon(), which fits it to
// a MINI's or a fitted box as it does the old arrows; no tape (no lane cell). In the hidden buffer, then shown (as drawManeuver).
// The copies (a HUD) get it as the old pictures. A speed camera warning holds the whole drawing there (waitAll), so none meanwhile.
u32 cmp6wa(int dir, bool lost) {
  const compass::Dir &D = compass::kDir[4][dir & 15];
  u16 hidden = otherBuf(g_visible);
  callH(kRemoveAll, hidden);
  callHB(kSetLineWidth, hidden, 0);
  g_extraItem = kExtraItem0;  // sendSplit's parts (a fitted box)
  int cur = -1;
  u32 sent = 0;
  static Pt q[kPolyPts];
  for (u32 i = 0; i < D.n; i++) {
    const compass::Piece &P = compass::kPiece[D.at + i];
    if (lost && P.flag == 1)
      continue;
    int col = lost ? 3 : P.col;
    if (col != cur)
      callHB(kSetFillColor, hidden, (u8)(cur = col));
    const short *pp = compass::kPts + 2 * P.at;
    u32 k = P.n > kPolyPts ? kPolyPts : P.n;
    for (u32 j = 0; j < k; j++) {
      q[j].x = 70 + pp[2 * j];
      q[j].y = 20 + pp[2 * j + 1];
    }
    polygon(hidden, (u16)(i & 0xff), q, k, true);
    sent++;
  }
  showBuf(g_visible, hidden);
  callH(kRemoveAll, g_visible);
  g_visible = hidden;
  return sent;
}
// v2.9: the picture for a heading: cells 0 and 2 hold an arrow to where the car goes with north up; the arrow to the north, seen from the car,
// is the one of the opposite turn. (Cell 4, a 6WA's card, turns with its N anyway.)
int cmpArrow(int dir) {
  return g_optCmpHdg ? dir : (16 - dir) & 15;
}
// the whole compass for a heading: the picture (card) and the lane cells (tape); returns the polygons sent
u32 miniCompass(int dir, bool lost, bool merge);
u32 cmpDraw(int dir, bool lost, bool merge) {
  if (!g_6wb && miniHud())
    return miniCompass(dir, lost, merge);  // v1.9.10
  if (!g_6wb)
    return cmp6wa(dir, lost);  // v1.9.04
  u32 sent = 0;
  bool night6 = g_night == 1;
  u16 hidden = otherBuf(g_visible);
  for (int sl = 0; sl < 2; sl++) {
    if (!g_hostOf[sl] || (sl != slotOf(g_inst) && (!g_mirror || held() || g_bgOn)))  // v1.9.16: the HUD's compass is the bitmap's
      continue;
    u8 inst = instOf(sl);
    u16 hh = sl == slotOf(g_inst) ? hidden : mirrorHandle(hidden);
    tHB(inst, kRemoveAll, hh, 0);
    sent += cmpCell(inst, hh, sl ? 2 : 0, cmpArrow(dir), lost, night6, sl ? 24 : 31, 0, merge);  // v1.8.04: N white at night on both
  }
  showBuf(g_visible, hidden);
  callH(kRemoveAll, g_visible);
  g_visible = hidden;
  if (!laneCellMode())
    return sent;
  for (int sl = 0; sl < 2; sl++) {
    if (!g_hostOf[sl] || (sl && (!g_mirror || g_bgOn)))
      continue;
    u8 inst = instOf(sl);
    u16 shown = g_laneShown[sl], next = shown == kLaneA ? kLaneB : kLaneA;
    if (hudLaneHeld(sl)) {  // v1.9.02: the HUD's tape during a warning as the route's lanes (v1.7.14): in place, none shown: after it
      if (shown) {
        tHB(inst, kRemoveAll, shown, 0);
        sent += cmpCell(inst, shown, 3, dir, lost, night6, 0, kLcY0[sl], merge);
      }
      static u32 said;
      if (said < 20 && g_log) {
        said++;
        logT(shown ? "CarPlayMenu: HUD: v1.9.02 compass tape during a speed camera warning: drawn in place in the HUD's lane cell shown"
                   : "CarPlayMenu: HUD: v1.9.02 compass tape during a speed camera warning: none shown on the HUD, drawn after it");
      }
      continue;
    }
    tHB(inst, kRemoveAll, next, 0);
    sent += cmpCell(inst, next, sl ? 3 : 1, dir, lost, night6, 0, kLcY0[sl], merge);
    if (shown) {
      u8 d[4] = {(u8)(shown >> 8), (u8)shown, (u8)(next >> 8), (u8)next};
      tSend(inst, kSwitchVisibility, d, 4);
    }
    tHB(inst, kSetVisibility, next, 1);
    tHB(inst, kSetVisibility, next == kLaneA ? kLaneB : kLaneA, 0);  // v1.7.09's rule: the other cell hidden every time
    if (shown)
      tHB(inst, kRemoveAll, shown, 0);
    g_laneShown[sl] = next;
  }
  return sent;
}
// the direction to show (with the hysteresis) and whether the GPS is lost
void cmpPick(bool &lost) {
  lost = !gpsLive() || g_gpsFix != 4;
  if (!gpsLive()) {
    if (g_cmpWant < 0)
      g_cmpWant = 0;  // no c17 yet: north, grey
    return;
  }
  u32 h = g_gpsHdg;
  int near = (int)(div225(h + 112) & 15);
  if (g_cmpWant < 0)
    g_cmpWant = near;
  else if (!lost && g_gpsSpd >= 139 && angDiff10(h, (u32)g_cmpWant * 225) > 112 + 30)  // 5 km/h; 3 degrees past the edge
    g_cmpWant = near;
}
void compassStep(bool force) {
  bool lost;
  cmpPick(lost);
  bool night = g_night == 1;  // v1.8.04: the cluster's N too (night: its 8 red beside 4 and 2 orange)
  if (!force && g_cmpDir == g_cmpWant && lost == g_cmpLost && (lost || night == g_cmpNight))
    return;
  u32 t0 = nowMs();
  u32 n = cmpDraw(g_cmpWant, lost, false);
  if (held())
    g_addrRedo = true;  // drawn on the cluster only: all again on both when the warning is over
  g_cmpDir = g_cmpWant;
  g_cmpLost = lost;
  g_cmpNight = night;
  if (g_cmpLogs < 400 && g_log) {
    g_cmpLogs++;
    char m[200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.02 compass: heading %u.%u, %u cm/s, fix %02x: direction %d%s%s%s, %u polygons, %u ms",
             g_gpsHdg / 10, g_gpsHdg % 10, g_gpsSpd, g_gpsFix, g_cmpDir, lost ? ", GPS lost (grey, no pointer)" : "",
             night && !lost ? ", N white (night)" : "", held() ? ", camera warning: the HUD's card after it, its tape in place" : "", n, nowMs() - t0);
    logT(m);
  }
}
// the driving time since the head unit started (its monotonic clock), "h:mm", in the distance cell
__attribute__((noinline)) u32 div60000(u32 v) {
  return v / 60000u;
}
void driveText(char *o, u32 cap) {
  hmText(div60000(nowMs() - g_driveBase), o, cap);  // v2.2: from the head unit's start (the ignition's idle stops do not reset it)
}
// v2.1: the day screen without the bitmap (6WB): the day's picture in place of the arrow without a route, in the arrow's cells
// (cluster 158 px at x 31, HUD 72 px at x 24), for calOn()'s time; the street line has calText() meanwhile (addrStep's song)
bool g_dayShown;
u32 dayCell(u8 inst, u16 h, int cell, int day, int ox) {
  const daypic::Day &D = daypic::kDay[cell][day];
  int cur = -1;
  u32 sent = 0;
  for (u32 i = 0; i < D.n; i++) {
    const daypic::Piece &P = daypic::kPiece[D.at + i];
    if (P.col != cur)
      lcFill(inst, h, (u8)(cur = P.col));
    lcPoly(inst, h, (u16)(i + 1), daypic::kPts + 2 * P.at, P.n, ox, 0, false, 0);
    sent++;
  }
  return sent;
}
// true while the day's picture is up (the compass waits)
bool dayStep() {
  if (g_bgOn || !g_6wb || miniHud())
    return false;
  if (g_calDay == -1)
    calLook();
  int day = g_calDay;
  if (!calOn() || day < 0 || day >= daypic::kDays) {
    if (g_dayShown) {
      g_dayShown = false;
      g_cmpDir = g_optCompass ? -1 : 0;  // the arrow again, or the picture taken away (cmpStepOpt)
      logT("CarPlayMenu: HUD: v2.1 day screen over");
    }
    return false;
  }
  if (g_dayShown || held())
    return true;
  u32 sent = 0;
  u16 hidden = otherBuf(g_visible);
  for (int sl = 0; sl < 2; sl++) {
    if (!g_hostOf[sl] || (sl != slotOf(g_inst) && !g_mirror))
      continue;
    u8 inst = instOf(sl);
    u16 hh = sl == slotOf(g_inst) ? hidden : mirrorHandle(hidden);
    tHB(inst, kRemoveAll, hh, 0);
    sent += dayCell(inst, hh, sl ? 1 : 0, day, sl ? 24 : 31);
  }
  showBuf(g_visible, hidden);
  callH(kRemoveAll, g_visible);
  g_visible = hidden;
  g_dayShown = true;
  logf1("CarPlayMenu: HUD: v2.1 day screen: %u polygons", sent);
  return true;
}
// v1.8.03: the compass only with Setup > Compass (off navi) (hud_compass_off: off); switched off, it is taken away at once
void cmpStepOpt(bool force) {
  if (dayStep())  // v2.1
    return;
  if (g_optCompass) {
    compassStep(force);
    return;
  }
  if (g_cmpDir >= 0) {
    callH(kRemoveAll, hBufA);
    callH(kRemoveAll, hBufB);
    laneCellHide();
    g_cmpDir = -1;
  }
}
bool g_addrTexts;  // v1.8.03: the texts once more (not the pictures) after a speed camera warning (the worker)
void addrHide() {
  callHB(kSetVisibility, hFrame, 0);
  setText(hStreet, "");
  setText(hDist, "");
  callHB(kSetVisibility, hStreet, 0);
  if (g_cmpDir >= 0) {  // v1.8.02: the compass taken away
    callH(kRemoveAll, hBufA);
    callH(kRemoveAll, hBufB);
    laneCellHide();
    g_cmpDir = -1;
  }
  g_addrShown = false;
  g_fresh = true;
  logT("CarPlayMenu: HUD: v1.8.01 position hidden");
}
void addrStep(const char *song = 0) {  // v1.8.03: song: the song's line in place of the position's (songStep), 0 = none
  static u32 fileTick;
  if (!g_posOwn && ++fileTick % 2 == 1) {  // before a 27b of its own: the other process's (kPosFile), every 2 ticks
    PosTexts ft;
    if (posReadFile(ft))
      posSet(ft);
  }
  PosTexts t;
  u32 seq = 0;
  static u32 shownSeq;
  static char shown[kPosL * 2 + 8], shownTime[16];
  // v1.8.02: shown without a position too (the street line empty): the driving time and the compass
  if (!posSnap(t, seq))
    memset(&t, 0, sizeof t);
  char txt[kPosL * 2 + 8], drv[16];
  addrText(t, txt, sizeof txt);
  driveText(drv, sizeof drv);
  if (!g_optAddr)  // v1.8.04: the compass alone (Street name and drive time off, Compass on): the texts empty
    txt[0] = drv[0] = 0;
  if (song)
    copyS(txt, sizeof txt, song);
  if (g_barWas && !held()) {  // texts written to the cluster only during a warning: all again
    g_barWas = false;
    g_addrRedo = true;
  }
  bool same = true;
  for (u32 i = 0; i < sizeof txt; i++) {
    if (txt[i] != shown[i]) {
      same = false;
      break;
    }
    if (!txt[i])
      break;
  }
  if (g_addrShown && (!g_addrRedo || held())) {  // v1.8.02: during a warning the cluster's part only, all again after it
    if (!same) {
      setText(hStreet, txt);
      memcpy(shown, txt, sizeof shown);
    }
    if (!sameS(drv, shownTime)) {
      setText(hDist, drv);
      copyS(shownTime, sizeof shownTime, drv);
    }
    if (g_addrTexts && !held()) {  // v1.8.03: after a warning the texts once more, the pictures left as they are (no flicker)
      g_addrTexts = false;
      setText(hStreet, txt);
      setText(hDist, drv);
      setText(hUnit, "");
      memcpy(shown, txt, sizeof shown);
      logT("CarPlayMenu: HUD: v1.8.03 position: the texts written again (the pictures stay)");
    }
    cmpStepOpt(false);
    shownSeq = seq;
    return;
  }
  callH(kRemoveAll, hBufA);  // nothing of a route left in the pictures, lanes or the bar
  callH(kRemoveAll, hBufB);
  laneCellHide();
  routeBarHide();
  callHB(kSetVisibility, hStreet, 1);
  callHB(kSetVisibility, hDist, 1);
  callHB(kSetVisibility, hUnit, 1);
  setText(hStreet, txt);
  setText(hDist, drv);
  setText(hUnit, "");
  callHB(kSetVisibility, hFrame, 1);
  bool fix = fixedHandles() && g_mirror && g_hostOf[1] && !held();
  if (fix) {  // v1.7.14's text shift fix, as at a route's first picture
    u8 d[5] = {0x00, 0x26, 0x00, 0x17, 0x02};
    tSend(2, 0xC07, d, 5);
    setText(hStreet, txt);
    setText(hUnit, "");
    setText(hDist, drv);
  }
  copyS(shownTime, sizeof shownTime, drv);
  g_cmpDir = -1;  // v1.8.02: the pictures and lane cells were emptied above
  g_addrTexts = false;
  cmpStepOpt(true);
  if (g_log) {
    static u32 said;
    if (said < 60) {
      said++;
      char m[kPosL * 2 + 120];
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.01 position shown without a route%s%s: %s",
               g_addrShown ? " (again)" : "", fix ? ", c07 and the texts again" : held() ? " (camera warning: the cluster only)" : "", txt);
      logT(m);
    }
  }
  memcpy(shown, txt, sizeof shown);
  shownSeq = seq;
  g_addrShown = true;
  g_addrRedo = held();  // during a warning: all once more when it is over
  g_fresh = true;
}
// ---- v1.8.03 (the owner, 2026-12-09): Setup's four options and the song's title ----
// Switch files in the menu's folder, present = off (all on by default, so a car updated shows them at once), read when the worker
// starts and every 5 s with hud_debug (a menu change shows within 5 s):
//   (hud_time_off    Time left before street name: v1.8.03-v1.9.17; v1.9.18: the time left is in the HUD's bitmap, hud_eta)
//   hud_offnavi_off  Street name and drive time (off navi): the position screen without a route (off: nothing, as up to v1.8)
//   hud_compass_off  Compass (off navi) > Off; without it the arrow and the tape without a route (v1.8.04: also with hud_offnavi_off, the
//                    texts empty); v2.9: the arrow points to the north, with
//   hud_compass_heading  Compass (off navi) > The car's heading: to where the car goes, north up
//   hud_song_off     Song title > Off; without it "♬ title - artist" for kSongMs in the street line when the song changes, with
//   hud_song_title   Song title > Title only (v2.9) the title alone
const char *const kOptDir = HUD_SWITCHES;
bool optOff(const char *name) {
  char p[96];
  copyS(p, sizeof p, kOptDir);
  catS(p, sizeof p, name);
  int f = open(p, 0);
  if (f < 0)
    return false;
  close(f);
  return true;
}
bool g_optExt;     // v2.4: Setup > 6WB cluster + HUD (HUD guidance picture until v2.5): the extended bitmap (neither hud_bitmap_basic nor hud_polygon there)
bool g_optBitmap;  // v1.9.16: Setup > HUD bitmap guidance (v2.3: on unless hud_polygon; v2.1-v2.2: "(beta)", hud_bitmap_beta, off by default; v1.9.18-v2.0: on unless hud_bitmap_off)
int optNum(const char *name, int def) {
  char p[96];
  copyS(p, sizeof p, kOptDir);
  catS(p, sizeof p, name);
  int f = open(p, 0);
  if (f < 0)
    return def;
  char b[8];
  long n = read(f, b, sizeof b - 1);
  close(f);
  return n > 0 && b[0] >= '0' && b[0] <= '9' ? b[0] - '0' : def;
}
void optRead() {
  static bool said;
  bool bmp = !optOff("hud_polygon"), eta = optOff("hud_eta");  // v2.3: the bitmap unless the file (optOff: it is there); the arrival time instead
  bool ext = bmp && !optOff("hud_bitmap_basic");  // v2.4
  bool wa = !optOff("hud_6wa_arrows");  // v2.6
  bool orange = optOff("hud_night_orange");  // v3.0
  if (orange != g_optNightOrange) {
    g_optNightOrange = orange;
    g_bgDirty = true;
  }
  if (wa != g_optWa && g_log)
    logT(wa ? "CarPlayMenu: HUD: v2.6 option: a 6WA's HUD: the colour bitmap" : "CarPlayMenu: HUD: v2.6 option: a 6WA's HUD: the original arrows");
  g_optWa = wa;
  int gear = optOff("hud_gear_sm") ? 2 : optOff("hud_gear") ? 1 : 0;  // v3.0 (optOff: the file is there)
  if (gear != g_optGear) {
    if (g_log)
      logT(gear == 2 ? "CarPlayMenu: HUD: v3.0 option: gear, S/M and driving mode on the HUD"
           : gear    ? "CarPlayMenu: HUD: v3.0 option: gear and driving mode on the HUD"
                     : "CarPlayMenu: HUD: v3.0 option: no gear on the HUD");
    g_optGear = gear;
    g_bgDirty = true;
    g_gearRedo = true;
  }
  if (bmp != g_optBitmap || ext != g_optExt || eta != g_optEta || !said) {
    char m[160];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.4 options: the HUD's picture %s, the HUD shows the %s",
             ext ? "extended bitmap" : bmp ? "standard bitmap" : "polygons",
             eta ? "arrival time (hud_eta)" : "time left");
    logT(m);
    if (eta != g_optEta)
      g_bgDirty = true;
    g_optBitmap = bmp;
    g_optExt = ext;
    g_optEta = eta;
  }
  bool a = !optOff("hud_offnavi_off"), c = !optOff("hud_compass_off"), so = !optOff("hud_song_off");
  bool st = optOff("hud_song_title");  // v2.9
  bool ch = optOff("hud_compass_heading");  // v2.9
  if (ch != g_optCmpHdg) {
    g_optCmpHdg = ch;
    g_cmpDir = g_cmpDir >= 0 ? 16 : g_cmpDir;  // drawn once more (compassStep: no direction is 16)
    g_bgDirty = true;
    logT(ch ? "CarPlayMenu: HUD: v2.9 options: the compass's arrow: the car's heading" : "CarPlayMenu: HUD: v2.9 options: the compass's arrow: north");
  }
  bool fa = !optOff("hud_fast_off");  // v1.9.05; v1.9.06: the switch file only (no Setup row)
  if (said && a == g_optAddr && c == g_optCompass && so == g_optSong && st == g_optSongTitle && fa == g_optFast)
    return;
  said = true;
  g_optAddr = a;
  g_optCompass = c;
  g_optSong = so;
  g_optSongTitle = st;
  g_optFast = fa;
  char m[260];
  snprintf(m, sizeof m,
           "CarPlayMenu: HUD: v1.8.03 options: position off navi %s, compass %s, song title %s; v1.9.05: quick redraw on a new turn "
           "%s%s",
           a ? "on" : "off", c ? "on" : "off", !so ? "off" : st ? "on (title only)" : "on", fa ? "on" : "off", fa ? "" : " (hud_fast_off)");
  logT(m);
}
// v1.9.05 let a street line wider than the 6WB cluster's street cell scroll; v1.9.06 takes it out again (the owner, 2026-12-11, after
// a drive: lines that would have fitted scrolled, as the width can only be guessed, and the HUD, which copies the cluster's text, got
// only the cluster's part of a line its wider cell would have shown whole). The cells cut a long line, as up to v1.9.04.
// The song: when rghook counts a new one (rg_song: not the session's first song, not the same song again), its line goes in place
// of the street line for kSongMs, whatever is on show (the route's, the departure's, the position's; the pictures, lanes and compass
// stay); during the departure screen's kDepartMs it waits for its end. During a speed camera warning it goes to the cluster only (as
// any text then) and is dropped when the warning ends (never late on the HUD; the warning's redraw has the street line). Without the
// position screen (hud_offnavi_off) the panel shows with the song's line alone for kSongMs. In the HMI there is no song (g_song 0).
extern u32 g_departAt;  // routeScreen
const u32 kSongMs = 5000, kSongWaitMs = 15000;
u32 g_songUntil;
bool g_songPanel;
void songTidy(const char *in, char *o, u32 cap) {  // the parts in round brackets out, spaces tidied; all out: as it was
  u32 k = 0;
  int depth = 0;
  bool sp = true;
  for (const char *q = in; *q && k + 1 < cap; q++) {
    if (*q == '(') {
      depth++;
      continue;
    }
    if (*q == ')' && depth) {
      depth--;
      continue;
    }
    if (depth)
      continue;
    if (*q == ' ') {
      if (!sp)
        o[k++] = ' ';
      sp = true;
      continue;
    }
    o[k++] = *q;
    sp = false;
  }
  while (k && o[k - 1] == ' ')
    k--;
  o[k] = 0;
  if (!k)
    copyS(o, cap, in);
}
const char *songStep() {
  static u32 seqSeen, pendAt;
  static bool init, heldSeen;
  static char line[96];
  if (demoScene() == 1)  // v2.0 Test: sample screens: a made-up song
    return "\xe2\x99\xac Highway Drive - CPA Band";
  if (!g_song)
    return 0;
  char t[128], a[128];
  unsigned seq = 0;
  int known = g_song(t, a, sizeof t, &seq);
  u32 now = nowMs() ? nowMs() : 1;
  if (!init || !g_optSong) {  // nothing older than this shows when it is switched on
    init = true;
    seqSeen = seq;
    pendAt = 0;
    g_songUntil = 0;
    return 0;
  }
  if (known && seq != seqSeen) {
    seqSeen = seq;
    char tt[96], aa[96];
    songTidy(t, tt, sizeof tt);
    songTidy(a, aa, sizeof aa);
    copyS(line, sizeof line, hangulCar() ? "\xe2\x99\xac " : "\xc2\xbb ");  // "♬ "; v2.4: "» " where the font has no notes
    catS(line, sizeof line, tt);
    if (aa[0] && !g_optSongTitle) {  // v2.9: Title only
      catS(line, sizeof line, " - ");
      catS(line, sizeof line, aa);
    }
    pendAt = now;
    g_songUntil = 0;
  }
  if (pendAt) {
    bool departing = g_departAt && now - g_departAt < kDepartMs;
    if (now - pendAt > kSongWaitMs)
      pendAt = 0;  // waited too long (the BMW navigation or a test had the terminal): dropped
    else if (!departing) {
      pendAt = 0;
      g_songUntil = now + kSongMs;
      if (!g_songUntil)
        g_songUntil = 1;
      heldSeen = held();
      char m[160];
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.03 song title for %u s%s: %s", kSongMs / 1000,
               heldSeen ? " (camera warning: the cluster only)" : "", line);
      logT(m);
    }
  }
  if (!g_songUntil)
    return 0;
  if (held())
    heldSeen = true;
  if ((int)(now - g_songUntil) >= 0 || (heldSeen && !held())) {
    g_songUntil = 0;
    return 0;
  }
  return line;
}
// the song's line alone, without the position screen (hud_offnavi_off) and without a route
void songPanelStep(const char *song) {
  static char was[96];
  if (song) {
    if (!g_songPanel) {
      callHB(kSetVisibility, hStreet, 1);
      setText(hStreet, song);
      setText(hDist, "");
      setText(hUnit, "");
      callHB(kSetVisibility, hFrame, 1);
      g_songPanel = true;
      copyS(was, sizeof was, song);
    } else if (!sameS(song, was)) {
      setText(hStreet, song);
      copyS(was, sizeof was, song);
    }
  } else if (g_songPanel) {
    callHB(kSetVisibility, hFrame, 0);
    setText(hStreet, "");
    callHB(kSetVisibility, hStreet, 0);
    g_songPanel = false;
  }
}
// v1.9.15: 82/00 C01's first byte, bit 0x40 = the HUD shown (see g_hudBackAt)
void hudShownSeen(u8 b) {
  static int last = -1;
  static u32 logs;
  int on = (b & 0x40) != 0;
  if (on == last)
    return;
  u32 t = nowMs();
  if (logs < 40) {
    logs++;
    char m[120];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.9.15 the HUD %s (82/00 C01 %02x)", on ? "shown" : "hidden by its button", b);
    logT(m);
  }
  if (on)
    g_hudOnMs = t ? t : 1;
  else
    g_hudOffMs = t ? t : 1;
  if (on && last == 0) {
    u32 at = t + kHudBackWaitMs;
    g_hudBackAt = at ? at : 1;
  }
  last = on;
}
// v1.9.15: the HUD came back (hudShownSeen): everything of ours drawn again. Not while a test of the Tests folder runs (the worker
// does not get here then) nor during a warning (the cover draws it again after).
void hudBackStep() {
  u32 at = g_hudBackAt;
  if (!at || (int)(nowMs() - at) < 0)
    return;
  g_hudBackAt = 0;
  g_bgFrameOk = false;  // v1.9.16: frame 38 comes back hidden (guess): shown again with the next picture
  g_signsOff = false;   // v2.4
  if (held())
    return;
  redrawSoon();
  memset(g_lastRoad, 0xff, sizeof g_lastRoad);
  memset(g_lastNum, 0xff, sizeof g_lastNum);
  memset(g_lastUnit, 0xff, sizeof g_lastUnit);
  logT("CarPlayMenu: HUD: v1.9.15 the HUD came back: everything of ours drawn again");
}
// v1.8.04: the BMW navigation's start-up wrote over ours (onData): everything of ours once more, kBootFixWaitMs after its last call
void bootFixStep() {
  static u32 fixes;
  u32 at = g_bootFixAt;
  if (!at || (int)(nowMs() - at) < 0)
    return;
  g_bootFixAt = 0;
  if (held() || fixes >= 5)
    return;
  fixes++;
  redrawSoon();
  memset(g_lastRoad, 0xff, sizeof g_lastRoad);
  memset(g_lastNum, 0xff, sizeof g_lastNum);
  memset(g_lastUnit, 0xff, sizeof g_lastUnit);
  logf1("CarPlayMenu: HUD: v1.8.04 the BMW navigation's start-up wrote on the terminals: everything of ours drawn again (%u)", fixes);
}
// v1.8.02 (the owner, 2026-12-09): no position yet (no 27b seen, none in the menu's file): the BMW navigation is asked (Get 52/00
// 27b; car 2026-12-09: answered at once, before a GPS fix too) 3 s after the worker starts, then every 30 s while none has come
// (at most 40 times a connection). Not by the listening menu (it draws nothing).
void posAskStep() {
  static u32 startAt, askAt, asks;
  if (g_listenOnly || !addrOn() || !g_navDev || !g_registered || asks >= 40)
    return;
  PosTexts t;
  u32 sq;
  if (posSnap(t, sq))
    return;
  u32 now = nowMs() ? nowMs() : 1;
  if (!startAt)
    startAt = now;
  if (askAt ? now - askAt < 30000 : now - startAt < 3000)
    return;
  askAt = now;
  asks++;
  posAsk();
}

// v1.1 test commands (test channel, one word on a line; "@2" before them: on 82/02, else 82/00):
//   map1     the size question (C04) for every cell 0x01..0x3f: the answers go to the log ("cell 0x.. on 82/.. is W x H")
//   map2     every cell that answered a size: emptied, a frame 2 px wide along its edges and a 6 x 6 square whose place tells the cell
//            (column = cell % 6, row = cell / 6 % 5, the log says where), then shown; run map1 first (a few seconds before)
//   colors   the fill colours 0..31 as 8 x 4 squares in both picture buffers (row by row from the top left), the frame shown
// Best with CarPlay connected and no route (guidance draws over them); a new route or CarPlay connection draws ours again.
bool lineIs(const char *l, const char *w) {  // the word, then only blanks
  while (*w && *l == *w)
    l++, w++;
  if (*w)
    return false;
  while (*l == ' ' || *l == '\r' || *l == '\t')
    l++;
  return !*l;
}
void tSend(u8 inst, u16 fkt, const u8 *d, u32 k) {
  u16 host = g_hostOf[inst ? 1 : 0];
  if (!host)
    return;
  if (inst && fkt == 0xC07)
    g_bgFrameOk = false;  // v1.9.16: a c07 to the HUD may hide frame 38 (guess): shown again with the bitmap's next picture
  noteSent(fkt, d, k);
  dbgLine(inst ? "out 82/02" : "out ", fkt, kOpStartResultAck, d, k);
  send(host, kFBlock, inst, fkt, kOpStartResultAck, d, k);
  usleep(20000);
}
void tHB(u8 inst, u16 fkt, u16 h, u8 b) {
  u8 d[3] = {(u8)(h >> 8), (u8)h, b};
  tSend(inst, fkt, d, 3);
}
void tRect(u8 inst, u16 h, u16 idx, int x0, int y0, int x1, int y1) {  // a filled rectangle, the cell's own coordinates
  u8 d[22];
  be16(d, h);
  be16(d + 2, idx);
  d[4] = 3;
  d[5] = 4;
  int xs[4] = {x0, x1, x1, x0}, ys[4] = {y0, y0, y1, y1};
  for (int i = 0; i < 4; i++) {
    be16(d + 6 + 4 * i, (u16)(xs[i] < 0 ? 0 : xs[i]));
    be16(d + 8 + 4 * i, (u16)(ys[i] < 0 ? 0 : ys[i]));
  }
  tSend(inst, kAddPolygon, d, 22);
}
u16 tFrame(u8 inst) {  // the frame of that terminal: ours on the terminal drawn on, the copies' on the other
  return slotOf(inst) == slotOf(g_inst) ? hFrame : mirrorHandle(hFrame);
}
void testMap1(u8 inst) {
  for (u16 h = 1; h < 64; h++) {
    u8 q[3] = {(u8)(h >> 8), (u8)h, 1};
    tSend(inst, 0xC04, q, 3);
  }
  logf1("CarPlayMenu: HUD: v1.1 map1: size asked for cells 0x01..0x3f on 82/%02x", inst);
}
void testMap2(u8 inst) {
  int sl = inst ? 1 : 0;
  u32 n = 0;
  tHB(inst, kSetVisibility, tFrame(inst), 1);
  for (u16 h = 1; h < 64; h++) {
    int w = g_cellW[sl][h], ht = g_cellH[sl][h];
    if (!w || !ht)
      continue;
    tHB(inst, kRemoveAll, h, 0);
    u8 c[3] = {(u8)(h >> 8), (u8)h, kFill};
    tSend(inst, kSetFillColor, c, 3);
    tRect(inst, h, 1, 0, 0, w, 2);
    tRect(inst, h, 2, 0, ht - 2, w, ht);
    tRect(inst, h, 3, 0, 0, 2, ht);
    tRect(inst, h, 4, w - 2, 0, w, ht);
    int col = h % 6, row = h / 6 % 5;
    int mx = 3 + col * (w - 12) / 5, my = 3 + row * (ht - 12) / 4;
    tRect(inst, h, 5, mx, my, mx + 6, my + 6);
    tHB(inst, kSetVisibility, h, 1);
    char m[160];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.1 map2: cell 0x%02x on 82/%02x (%d x %d): frame, square at (%d,%d) column %d row %d", h, inst, w, ht, mx, my,
             col, row);
    logT(m);
    n++;
  }
  logf1("CarPlayMenu: HUD: v1.1 map2: %u cells drawn on 82/%02x (none: run map1 first)", n, inst);
}
void testColors(u8 inst) {
  int sl = inst ? 1 : 0;
  u16 a = slotOf(inst) == slotOf(g_inst) ? hBufA : mirrorHandle(hBufA), b = slotOf(inst) == slotOf(g_inst) ? hBufB : mirrorHandle(hBufB);
  tHB(inst, kSetVisibility, tFrame(inst), 1);
  u16 bufs[2] = {a, b};
  for (int k = 0; k < 2; k++) {
    u16 h = bufs[k];
    int w = h < 64 && g_cellW[sl][h] ? g_cellW[sl][h] : (inst ? 120 : 221), ht = h < 64 && g_cellH[sl][h] ? g_cellH[sl][h] : (inst ? 72 : 158);
    tHB(inst, kRemoveAll, h, 0);
    int cw = w / 8, ch = ht / 4;
    for (int i = 0; i < 32; i++) {
      u8 c[3] = {(u8)(h >> 8), (u8)h, (u8)i};
      tSend(inst, kSetFillColor, c, 3);
      int x = (i % 8) * cw, y = (i / 8) * ch;
      tRect(inst, h, (u16)(1 + i), x + 1, y + 1, x + cw - 1, y + ch - 1);
    }
  }
  logf1("CarPlayMenu: HUD: v1.1 colors: fill colours 0..31 drawn in cells 0x%02x and 0x%02x on 82/%02x (8 a row, from the top left)", a, b, inst);
}
// v1.6 "pxtest" (the owner's Tests folder, or the test channel): how this terminal fills a polygon's edge pixels, to be read off a
// photo, and two of the pixel pictures as hudartpx.h holds them. In both picture buffers, the terminal's own coordinates, white:
//   comb     lines of no width (x0 = x1), 4 px apart: seen as thin lines if the edge pixels are filled, not at all if not
//   blocks   two rectangles, one ending a pixel before the next begins: one solid block if edges are filled, a dark line between if not
//   ladder   rectangles whose corners are 0, 1, 2, 3, 4 (and 6) px apart: which is the first seen, and how they grow
//   the straight arrow and two lane cells (left + straight + right; straight to take) of this terminal's size
// Shown for 30 s (pxTestStep), then cleared as "clear" does and the CarPlay picture drawn again.
volatile u32 g_pxTestAt;
void tPts(u8 inst, u16 h, u16 idx, const short *pp, u32 k, int ox, int oy) {
  static u8 d[kPolyMsg];
  if (k < 3 || k > kPolyPts)
    return;
  be16(d, h);
  be16(d + 2, idx);
  d[4] = 3;
  d[5] = (u8)k;
  for (u32 i = 0; i < k; i++) {
    be16(d + 6 + 4 * i, (u16)(pp[2 * i] + ox));
    be16(d + 8 + 4 * i, (u16)(pp[2 * i + 1] + oy));
  }
  tSend(inst, kAddPolygon, d, 6 + 4 * k);
}
void tFill(u8 inst, u16 h, u8 col) {
  u8 c[3] = {(u8)(h >> 8), (u8)h, col};
  tSend(inst, kSetFillColor, c, 3);
}
void tPic(u8 inst, u16 h, u16 &idx, const art::Pic &pc, int z, int ox, int oy) {  // a pixel picture's slots: grey, then white
  for (u32 i = 0; i < pc.n; i++) {
    const art::px::Slot &sl = art::px::kSlot[pc.at + i];
    bool grey = art::kPolys[sl.base].tone == 1;
    if (!i || grey != (art::kPolys[art::px::kSlot[pc.at + i - 1].base].tone == 1))
      tFill(inst, h, grey ? g_fillDim : (u8)kFill);
    tPts(inst, h, idx++, (z ? art::px::kPts1 : art::px::kPts0) + 2 * sl.at[z], sl.n[z], ox, oy);
  }
}
int laneCellNamed(const char *kind, const char *go) {
  for (int i = 0; i < art::kLaneCellN; i++)
    if (strEq(art::kLaneCell[i].kind, kind) && strEq(art::kLaneCell[i].go, go))
      return i;
  return 0;
}
// v1.6.02 (car, 2026-12-04: v1.6's pixel pictures answered but never shown): the test in scenes, 5 s each, one after another, so
// one polygon the terminal cannot draw does not hide the rest. Top left, as many small squares as the scene's number.
//   1 edges: lines of no width, two abutting blocks, a width ladder (4-corner polygons only)
//   2..6 one circle of 20 / 30 / 40 / 60 / 80 corners (same size and place)
//   7 a 20-corner and an 80-corner circle in one picture   8 a polygon of no area (3 equal corners) and a 20-corner circle
//   9 v1.6's pixel straight arrow and two lane cells (hudartpx.h)
const int kPxScenes = 11;  // v1.6.04: 10 and 11, circles of 120 and 240 corners (is the 96-corner limit needed?)
volatile u32 g_pxScene;
const short kSin240[240] = {0, 27, 54, 80, 107, 134, 160, 187, 213, 239, 265, 291, 316, 342, 367, 392, 416, 441, 465, 489, 512, 535, 558, 580, 602, 623, 644, 665, 685, 705, 724, 743, 761, 779, 796, 812, 828, 844, 859, 873, 887, 900, 912, 924, 935, 946, 956, 965, 974, 982, 989, 996, 1002, 1007, 1011, 1015, 1018, 1021, 1023, 1024, 1024, 1024, 1023, 1021, 1018, 1015, 1011, 1007, 1002, 996, 989, 982, 974, 965, 956, 946, 935, 924, 912, 900, 887, 873, 859, 844, 828, 812, 796, 779, 761, 743, 724, 705, 685, 665, 644, 623, 602, 580, 558, 535, 512, 489, 465, 441, 416, 392, 367, 342, 316, 291, 265, 239, 213, 187, 160, 134, 107, 80, 54, 27, 0, -27, -54, -80, -107, -134, -160, -187, -213, -239, -265, -291, -316, -342, -367, -392, -416, -441, -465, -489, -512, -535, -558, -580, -602, -623, -644, -665, -685, -705, -724, -743, -761, -779, -796, -812, -828, -844, -859, -873, -887, -900, -912, -924, -935, -946, -956, -965, -974, -982, -989, -996, -1002, -1007, -1011, -1015, -1018, -1021, -1023, -1024, -1024, -1024, -1023, -1021, -1018, -1015, -1011, -1007, -1002, -996, -989, -982, -974, -965, -956, -946, -935, -924, -912, -900, -887, -873, -859, -844, -828, -812, -796, -779, -761, -743, -724, -705, -685, -665, -644, -623, -602, -580, -558, -535, -512, -489, -465, -441, -416, -392, -367, -342, -316, -291, -265, -239, -213, -187, -160, -134, -107, -80, -54, -27};  // 1024 sin, a 240th of a turn a step (no floating point: the car's libc lacks the helpers)
void tCircle(u8 inst, u16 h, u16 idx, int cx, int cy, int r, int n) {  // a circle of n corners (n divides 240)
  static u8 d[6 + 4 * 240];  // v1.6.04: up to 240 corners (the drawing's own limit is kPolyPts)
  if (n > 240)
    n = 240;
  be16(d, h);
  be16(d + 2, idx);
  d[4] = 3;
  d[5] = (u8)n;
  int step = n == 20 ? 12 : n == 30 ? 8 : n == 40 ? 6 : n == 60 ? 4 : n == 80 ? 3 : n == 120 ? 2 : 1;  // no division (no __aeabi helpers)
  for (int i = 0; i < n; i++) {
    int a = i * step;
    int sx = r * kSin240[(a + 60) % 240], sy = r * kSin240[a];
    int x = cx + (sx >= 0 ? (sx + 512) >> 10 : -((-sx + 512) >> 10));
    int y = cy + (sy >= 0 ? (sy + 512) >> 10 : -((-sy + 512) >> 10));
    be16(d + 6 + 4 * i, (u16)x);
    be16(d + 8 + 4 * i, (u16)y);
  }
  tSend(inst, kAddPolygon, d, 6 + 4 * n);
}
void testPx(u8 inst, int scene) {
  bool own = slotOf(inst) == slotOf(g_inst);
  int z = own ? 0 : 1;  // the cluster's sizes on the terminal drawn on, the HUD's on the copies'
  u16 bufs[2] = {own ? hBufA : mirrorHandle(hBufA), own ? hBufB : mirrorHandle(hBufB)};
  static const int kCorners[5] = {20, 30, 40, 60, 80};
  int cx = z ? 60 : 116, cy = z ? 40 : 90, r = z ? 18 : 40;
  tHB(inst, kSetVisibility, tFrame(inst), 1);
  for (int k = 0; k < 2; k++) {
    u16 h = bufs[k], idx = 1;
    tHB(inst, kRemoveAll, h, 0);
    tFill(inst, h, kFill);
    for (int i = 0; i < scene; i++)  // the scene's number
      tRect(inst, h, idx++, 2 + (z ? 4 : 6) * i, 1, 2 + (z ? 4 : 6) * i + (z ? 2 : 3), z ? 3 : 4);
    int y0 = z ? 8 : 12, y1 = z ? 26 : 44;
    if (scene == 1) {
      for (int i = 0; i < (z ? 6 : 10); i++)  // comb
        tRect(inst, h, idx++, (z ? 3 : 8) + 4 * i, y0, (z ? 3 : 8) + 4 * i, y1);
      int bx = z ? 30 : 60, bw = z ? 10 : 20;  // blocks
      tRect(inst, h, idx++, bx, y0, bx + bw - 1, y1);
      tRect(inst, h, idx++, bx + bw, y0, bx + 2 * bw - 1, y1);
      static const int wd[6] = {0, 1, 2, 3, 4, 6};  // ladder
      for (int j = 0; j < (z ? 5 : 6); j++) {
        int x = (z ? 58 : 112) + (z ? 12 : 16) * j;
        tRect(inst, h, idx++, x, y0, x + wd[j], y1);
      }
    } else if (scene >= 2 && scene <= 6) {
      tCircle(inst, h, idx++, cx, cy, r, kCorners[scene - 2]);
    } else if (scene == 7) {
      tCircle(inst, h, idx++, cx - r - (z ? 4 : 8), cy, r, 20);
      tCircle(inst, h, idx++, cx + r + (z ? 4 : 8), cy, r, 80);
    } else if (scene == 8) {
      static const short kZero[6] = {10, 10, 10, 10, 10, 10};
      tPts(inst, h, idx++, kZero, 3, cx - r - (z ? 4 : 8), cy);
      tCircle(inst, h, idx++, cx + r + (z ? 4 : 8), cy, r, 20);
    } else if (scene == 10 || scene == 11) {  // v1.6.04: 120 and 240 corners (486 and 966 bytes)
      tCircle(inst, h, idx++, cx, cy, r, scene == 10 ? 120 : 240);
    } else {
      tPic(inst, h, idx, art::px::kTurn[3], z, z ? 2 : 4, z ? 8 : 12);
      int ly = z ? 30 : 60;
      tPic(inst, h, idx, art::px::kLane[laneCellNamed("lsr", "")], z, z ? 60 : 120, ly);
      tPic(inst, h, idx, art::px::kLane[laneCellNamed("s", "s")], z, z ? 90 : 170, ly);
    }
  }
  logf1(z ? "CarPlayMenu: HUD: v1.6.02 pxtest: scene %u drawn on the copies (the HUD's sizes)"
          : "CarPlayMenu: HUD: v1.6.02 pxtest: scene %u drawn on the cluster (its sizes)", (u32)scene);
}

// v1.2: "clear": every cell that answered a size on this terminal emptied (RemoveAll), as map2 / colors drew them; none known (no
// map1 in this session) = cells 1..63. "clear 35 36 ...": those cells only (decimal). The CarPlay picture is drawn again at the next
// step. Returns the number of cells.
// v1.5 (car, 2026-11-30: after "colors", "clear" left the colours up): each cell is also made invisible (SetVisibility 0) after its
// RemoveAll, in case the terminal shows an emptied cell only at its next visibility change; without a list, the two picture buffers
// (what "colors" drew in, with the copies' handles on the other terminal) and the cells map2 drew, never the frame (no more 1..63:
// a RemoveAll on a frame of the navigation's set-up would empty it). The CarPlay picture shows its buffer again when drawn.
bool cmdIs(const char *l, const char *w) {  // the word, then a blank or the end
  while (*w && *l == *w)
    l++, w++;
  return !*w && (!*l || *l == ' ' || *l == '\t' || *l == '\r');
}
void redrawSoon();
void tGone(u8 inst, u16 h) {  // v1.5: a cell emptied and hidden
  tHB(inst, kRemoveAll, h, 0);
  tHB(inst, kSetVisibility, h, 0);
}
u32 testClear(u8 inst, const char *args) {
  int sl = inst ? 1 : 0;
  u32 n = 0;
  bool listed = false;
  for (const char *q = args; *q;) {
    while (*q == ' ' || *q == '\t' || *q == ',')
      q++;
    u32 h = 0;
    bool dig = false;
    while (*q >= '0' && *q <= '9') {
      h = h * 10 + (u32)(*q - '0');
      q++;
      dig = true;
    }
    if (!dig) {
      if (*q)
        q++;
      continue;
    }
    listed = true;
    if (h >= 1 && h < 1024) {
      tGone(inst, (u16)h);
      n++;
    }
  }
  if (!listed) {
    bool own = slotOf(inst) == slotOf(g_inst);
    u16 a = own ? hBufA : mirrorHandle(hBufA), b = own ? hBufB : mirrorHandle(hBufB), fr = tFrame(inst);
    tGone(inst, a);
    tGone(inst, b);
    n = 2;
    for (u16 h = 1; h < 64; h++)
      if (g_cellW[sl][h] && g_cellH[sl][h] && h != a && h != b && h != fr) {
        tGone(inst, h);
        n++;
      }
  }
  logf1("CarPlayMenu: HUD: v1.5 clear: %u cells emptied and hidden on 82/%02x (the answers follow in the log)", n, inst);
  redrawSoon();
  return n;
}
// Test channel: /dev/shmem/carplaymenu-hudcmd, one HUDTerminal call per line, "fkt hexbytes" (e.g. "21d 0005000003040070007800800078"),
// a line "@2" sends the following calls to HUDTerminal 82/02 ("@0" back to 82/00; no copies to the other terminal here),
// run once and the file deleted; to try a cluster's layout without rebuilding the plugin. Lines starting with # are skipped. Each
// batch restarts the 600-line HUD debug log, so its calls and the cluster's answers land in the log (tools/hud_probe.sh).
#ifndef HUD_CMD
#define HUD_CMD "/dev/shmem/carplaymenu-hudcmd"
#endif
const char *const kCmd = HUD_CMD;  // the tests: -DHUD_CMD
void pxTestStep() {  // v1.6.02: the pixel test's scenes, 5 s each, then cleared and the CarPlay picture drawn again
  if (!g_pxTestAt)
    return;
  if (g_pxScene && nowMs() - g_pxTestAt < 5000)
    return;
  u32 sc = g_pxScene + 1;
  if (sc > (u32)kPxScenes) {
    g_pxTestAt = 0;
    g_pxScene = 0;
    for (int sl = 0; sl < 2; sl++)
      if (g_hostOf[sl])
        testClear(instOf(sl), "");
    logf1("CarPlayMenu: HUD: v1.6.02 pxtest: over, cleared (%u scenes)", (u32)kPxScenes);
    return;
  }
  g_dbg = 0;  // its calls and the answers in the HUD debug log
  for (int sl = 0; sl < 2; sl++)
    if (g_hostOf[sl])
      testPx(instOf(sl), (int)sc);
  g_pxScene = sc;
  u32 t = nowMs();
  g_pxTestAt = t ? t : 1;
}
// v1.6.03 "bartest" (the owner's Tests folder, or the test channel): can CarPlay's distance use the distance bar the BMW navigation
// shows during a speed camera warning? The navigation sends PotentiometerSetValue (fkt 227) to the HUD (82/02) on cell 0x35, the
// metres to go (500 down in 50 m steps; its answers "00 35 00 00 01 e3 00"). Here, on both terminals: cell 0x35 shown (204), then
// 500 -> 0 m in 50 m steps, one a second, ending in 00 (as the answers do); then the same ending in 02 (nbt-android-auto's form);
// then hidden again. Sent with the transmission type in use; the calls and the answers go to the HUD debug log. Without a route
// (a route's picture hides the bar). 24 s.
volatile u32 g_barTestAt, g_barTestStep;
const u16 kBarCell = 0x35;
void barSet(u8 inst, u32 metres, u8 last) {
  u8 d[7] = {(u8)(kBarCell >> 8), (u8)kBarCell, 0, 0, (u8)(metres >> 8), (u8)metres, last};
  tSend(inst, 0x227, d, 7);
}
void barTestStep() {
  if (!g_barTestAt)
    return;
  if (g_barTestStep && nowMs() - g_barTestAt < 1000)
    return;
  u32 st = g_barTestStep;  // 0: shown and 500; 1..10: 450..0 ending 00; 11..21: 500..0 ending 02; 22: hidden
  g_dbg = 0;
  for (int sl = 0; sl < 2; sl++) {
    if (!g_hostOf[sl])
      continue;
    u8 inst = instOf(sl);
    if (st == 0)
      tHB(inst, kSetVisibility, kBarCell, 1);
    if (st <= 21) {
      u32 k = st <= 10 ? st : st - 11;
      barSet(inst, 500 - 50 * k, st <= 10 ? 0 : 2);
    } else
      tHB(inst, kSetVisibility, kBarCell, 0);
  }
  if (st <= 21)
    logf1("CarPlayMenu: HUD: v1.6.03 bartest: cell 0x35 %u m (ending %02x), both terminals", 500 - 50 * (st <= 10 ? st : st - 11),
          st <= 10 ? 0 : 2);
  else
    logf1("CarPlayMenu: HUD: v1.6.03 bartest: over, cell 0x35 hidden again (%u steps)", st);
  if (st >= 22) {
    g_barTestAt = 0;
    g_barTestStep = 0;
    return;
  }
  g_barTestStep = st + 1;
  u32 t = nowMs();
  g_barTestAt = t ? t : 1;
}
// v1.6.07 "barrange" (the owner's Tests folder): does PotentiometerSetRange (229) set the distance bar's scale? One step every 4 s on
// both terminals, the guidance panel (0x17) shown first (car 2026-12-04: without it, before the route's GPS start, the bar cell was
// answered but not seen), each step logged with what it asks; the owner films the bar. The answers (taken or refused, with the
// parameter) go to the log (g_dbg). Values end in 02, as ours.
volatile u32 g_rtAt, g_rtStep;
bool g_rtPanel;  // the panel was shown by the test (hidden again at the end if nothing of ours is shown)
void rtVal(u8 inst, u32 m) {
  u8 d[7] = {(u8)(kBarCell >> 8), (u8)kBarCell, 0, 0, (u8)(m >> 8), (u8)m, 0x02};
  tSend(inst, 0x227, d, 7);
}
void rtRange(u8 inst, u32 form, u32 max) {
  u8 r[18];
  tSend(inst, 0x229, r, rangeMsg(r, form, max));
}
void barRangeStep() {
  if (!g_rtAt)
    return;
  if (g_rtStep && nowMs() - g_rtAt < 4000)
    return;
  static const char *const kWhat[7] = {
      "panel and bar shown, 255: full (the scale with nothing set)",
      "229 form 0, range 0..500, then 250: half if form 0 works",
      "229 form 1, range 0..200, then 100: half if form 1 works",
      "229 form 2, range 0..400, then 100: a quarter if form 2 works",
      "no 229, 100 again: the same as before if the range stays",
      "229 form 0, range 0..255, then 255: full (back to the start)",
      "bar hidden, over"};
  u32 st = g_rtStep;
  g_dbg = 0;
  g_probeMs = nowMs();  // the answers to the log
  for (int sl = 0; sl < 2; sl++) {
    if (!g_hostOf[sl])
      continue;
    u8 inst = instOf(sl);
    switch (st) {
    case 0: tHB(inst, kSetVisibility, 0x17, 1); tHB(inst, kSetVisibility, kBarCell, 1); rtVal(inst, 255); break;
    case 1: rtRange(inst, 0, 500); rtVal(inst, 250); break;
    case 2: rtRange(inst, 1, 200); rtVal(inst, 100); break;
    case 3: rtRange(inst, 2, 400); rtVal(inst, 100); break;
    case 4: rtVal(inst, 100); break;
    case 5: rtRange(inst, 0, 255); rtVal(inst, 255); break;
    default:
      tHB(inst, kSetVisibility, kBarCell, 0);
      if (!g_shown)
        tHB(inst, kSetVisibility, 0x17, 0);
      break;
    }
  }
  if (g_log) {
    char m[200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.6.07 barrange step %u of 6: %s", st, kWhat[st < 7 ? st : 6]);
    logT(m);
  }
  if (st >= 6) {
    g_rtAt = 0;
    g_rtStep = 0;
    g_rbShown = false;  // the drive's bar is set again (shown, its range, its value) at the next distance
    return;
  }
  g_rtStep = st + 1;
  u32 t = nowMs();
  g_rtAt = t ? t : 1;
}
// v1.7.04 "aligntest" (the owner's Tests folder: Test: lane cell (1 min), v1.7.04: Test: lane alignment (30 s); it replaces v1.7.01's Test: HUD lane cell, whose
// answers are in docs/hud-lane-band.md): what lanes drawn in the lane cell (35) need, on both terminals at once, parked, without a
// route; the owner films or photographs each scene on each terminal:
//   0 (15 s) rulers. In 31 along its bottom row a white bar 3 px high, red (5) ticks 3 px wide at x 0 50 100 150 200 going up from
//     it, each taller than the one before (to tell them apart), a taller white tick at the picture's centre (the cluster 116, the
//     HUD 60). In 35 along its top row the same bar and red ticks going down, white ticks at both ends (the cluster x 0 / 280, the
//     HUD 0 / 181).
//   1 (15 s) the straight arrow in 31 centred on that centre; five lanes in 35 (not / can / recommended / can / not: 3 4 5 4 3)
//     centred on the same x (the two cells taken to share x 0). The HUD also: two stairs right of the lanes, columns 4 px apart,
//     one from rows 70..77 down to 82, one from row 80 down to 85..92, to count its first and last row seen.
//   2 (15 s, v1.7.05) thickness, the same pattern in 31 and in 35, 16 rows high, x 0..118 (alThick): lines of no width packed row
//     by row (drawn: a full block; not: nothing, whatever the camera), a real block, the same packed column by column, widths 0 1 2
//     3 standing, heights 0 1 2 3 lying, two blocks 1 px apart across and two 1 px apart down.
//   3..10 (2 s each, v1.7.05) the drive's updating: the arrow (straight / right) and the lanes (five / three) drawn into the hidden
//     buffers (32 / 36, then 31 / 35), then both swapped (SwitchVisibility), eight times (a step's calls take about 1 s on both terminals): a flicker or one cell's swap moving the
//     other shows on the video.
// Then 31, 32, 35, 36 emptied and hidden on both, the frame 23 hidden if nothing of ours is shown. The HUD's lane cell draws at
// y 74..89 (v1.7.02: below the picture's 72 rows, rows 73..89 seen), the cluster's at its own y 0..39 (white 6, red 5:
// findings/colours-6wb.png).
volatile u32 g_alAt, g_alStep;
const u16 kLtA = 0x23, kLtB = 0x24, kAlPic = 0x1f, kAlPicB = 0x20;
const int kAlSwaps = 6, kAlScenes = 3 + kAlSwaps;  // v1.7.08: 6 swaps (8 before)
u32 alDur(u32 st) {
  return st < 3 ? 5000 : 1500;  // v1.7.08: 5 s / 1.5 s (15 s / 2 s before): read off the video
}
void ltBlock(u8 inst, u16 h, u16 &idx, int x0, int y0, int x1, int y1) {
  tRect(inst, h, idx++, x0, y0, x1, y1);
}
struct AlGeo {  // the picture's size and centre, the lane cell's width and rows, a lane's pitch, scene 2's top row in 31
  int w, h, cx, lw, ly0, ly1, pitch, py0;
};
const AlGeo kAl[2] = {{221, 158, 110, 283, 0, 39, 40, 40}, {120, 72, 60, 184, 74, 89, 20, 20}};  // v1.7.08: the cluster's centre 110 (116 before)
int alSc(int z, int v) {  // a lane picture's point scaled: the cluster's 43 rows to 36, the HUD's 21 to 15, rounded; no division
  if (v < 0)               // (the car's libc lacks __aeabi_idiv): multiply and shift, exact for v 0..82 (a lane cell is 38 x 43)
    v = 0;
  return z ? (int)((u32)(v * 15 + 10) * 3121u >> 16) : (int)((u32)(v * 36 + 21) * 1525u >> 16);
}
void alLane(u8 inst, u16 h, u16 &idx, int z, int cell, u8 col, int ox, int oy) {
  const art::Pic &pc = art::px::kLane[cell];
  static u8 d[kPolyMsg];
  u8 last = 255;
  for (u32 i = 0; i < pc.n; i++) {
    const art::px::Slot &sl = art::px::kSlot[pc.at + i];
    u8 c = art::kPolys[sl.base].tone == 1 ? 3 : col;
    if (c != last)
      tFill(inst, h, c);
    last = c;
    u32 k = sl.n[z];
    if (k < 3 || k > kPolyPts)
      continue;
    const short *pp = (z ? art::px::kPts1 : art::px::kPts0) + 2 * sl.at[z];
    be16(d, h);
    be16(d + 2, idx++);
    d[4] = 3;
    d[5] = (u8)k;
    for (u32 j = 0; j < k; j++) {
      be16(d + 6 + 4 * j, (u16)(ox + alSc(z, pp[2 * j])));
      be16(d + 8 + 4 * j, (u16)(oy + alSc(z, pp[2 * j + 1])));
    }
    tSend(inst, kAddPolygon, d, 6 + 4 * k);
  }
}
void alLanes(u8 inst, u16 h, u16 &idx, int z, int n, const u8 *col) {  // n straight lanes centred in the lane cell (under the picture's centre)
  const AlGeo &g = kAl[z];
  int lw = alSc(z, art::px::kLaneW[z]);
  for (int k = 0; k < n; k++)
    alLane(inst, h, idx, z, laneCellNamed("s", col[k] == 3 ? "" : "s"), col[k],
           ((g.lw - n * g.pitch) >> 1) + g.pitch * k + ((g.pitch - lw) >> 1), z ? g.ly0 : 2);  // v1.7.08: centred in the lane cell
}
void alThick(u8 inst, u16 h, u16 &idx, int y0) {  // scene 2's pattern, 16 rows from y0 (white)
  tFill(inst, h, 6);
  for (int r = 0; r < 16; r++)  // no width, packed row by row
    ltBlock(inst, h, idx, 0, y0 + r, 15, y0 + r);
  ltBlock(inst, h, idx, 18, y0, 33, y0 + 15);  // a real block
  for (int c = 36; c < 52; c++)  // no width, packed column by column
    ltBlock(inst, h, idx, c, y0, c, y0 + 15);
  for (int t = 0; t < 4; t++)  // standing: x .. x + t
    ltBlock(inst, h, idx, 56 + 6 * t, y0, 56 + 6 * t + t, y0 + 15);
  for (int t = 0; t < 4; t++)  // lying: y .. y + t
    ltBlock(inst, h, idx, 82, y0 + 4 * t, 100, y0 + 4 * t + t);
  ltBlock(inst, h, idx, 104, y0, 110, y0 + 6);  // 1 px apart across (x 111 empty)
  ltBlock(inst, h, idx, 112, y0, 118, y0 + 6);
  ltBlock(inst, h, idx, 104, y0 + 9, 118, y0 + 11);  // 1 px apart down (y0 + 12 empty)
  ltBlock(inst, h, idx, 104, y0 + 13, 118, y0 + 15);
}
void alSwitch(u8 inst, u16 hide, u16 show) {
  u8 d[4] = {(u8)(hide >> 8), (u8)hide, (u8)(show >> 8), (u8)show};
  tSend(inst, kSwitchVisibility, d, 4);
}
void alScene(u8 inst, int z, u32 sc) {
  const AlGeo &g = kAl[z];
  if (sc >= 3 && sc < (u32)kAlScenes) {  // the drive's updating: into the hidden pair, then both swapped
    bool toB = !((sc - 3) & 1);
    u16 p = toB ? kAlPicB : kAlPic, l = toB ? kLtB : kLtA, ip = 1, il = 1;
    tHB(inst, kRemoveAll, p, 0);
    tHB(inst, kRemoveAll, l, 0);
    int side = art::px::kSide[z];
    tPic(inst, p, ip, art::px::kTurn[toB ? 3 : 2], z, g.cx - (side >> 1), (g.h - side) >> 1);
    static const u8 kFive[5] = {3, 4, 5, 4, 3}, kThree[3] = {5, 4, 3};
    alLanes(inst, l, il, z, toB ? 5 : 3, toB ? kFive : kThree);
    alSwitch(inst, toB ? kAlPic : kAlPicB, p);
    alSwitch(inst, toB ? kLtA : kLtB, l);
    return;
  }
  tHB(inst, kRemoveAll, kAlPic, 0);
  tHB(inst, kRemoveAll, kLtA, 0);
  if (sc >= (u32)kAlScenes) {  // over
    tHB(inst, kRemoveAll, kAlPicB, 0);
    tHB(inst, kRemoveAll, kLtB, 0);
    tHB(inst, kSetVisibility, kAlPic, 0);
    tHB(inst, kSetVisibility, kAlPicB, 0);
    tHB(inst, kSetVisibility, kLtA, 0);
    tHB(inst, kSetVisibility, kLtB, 0);
    if (!g_shown)
      tHB(inst, kSetVisibility, 0x17, 0);
    return;
  }
  u16 ip = 1, il = 1;
  if (sc == 0) {
    tFill(inst, kAlPic, 6);
    ltBlock(inst, kAlPic, ip, 0, g.h - 3, g.w - 1, g.h - 1);
    ltBlock(inst, kAlPic, ip, g.cx - 1, g.h - 4 - (z ? 20 : 60), g.cx + 1, g.h - 4);
    tFill(inst, kAlPic, 5);
    for (int n = 0; n < 5; n++)
      ltBlock(inst, kAlPic, ip, 50 * n, g.h - 4 - (z ? 4 + 3 * n : 10 + 8 * n), 50 * n + 2, g.h - 4);
    tFill(inst, kLtA, 6);
    ltBlock(inst, kLtA, il, 0, g.ly0, g.lw - 1, g.ly0 + 2);
    ltBlock(inst, kLtA, il, 0, g.ly0, 2, g.ly1);
    ltBlock(inst, kLtA, il, g.lw - 3, g.ly0, g.lw - 1, g.ly1);
    tFill(inst, kLtA, 5);
    for (int n = 0; n < 5; n++)
      ltBlock(inst, kLtA, il, 50 * n, g.ly0 + 3, 50 * n + 2, g.ly0 + 3 + (z ? 3 + 2 * n : 6 + 6 * n));
  } else if (sc == 1) {
    int side = art::px::kSide[z];
    tPic(inst, kAlPic, ip, art::px::kTurn[3], z, g.cx - (side >> 1), (g.h - side) >> 1);
    static const u8 kCol[5] = {3, 4, 5, 4, 3};
    alLanes(inst, kLtA, il, z, 5, kCol);
    if (z) {  // the HUD's stairs
      tFill(inst, kLtA, 6);
      for (int k = 0; k < 8; k++)  // v1.7.08: at the cell's ends (the lanes now centred: x 42..141)
        ltBlock(inst, kLtA, il, 4 + 4 * k, 70 + k, 6 + 4 * k, 82);
      for (int k = 0; k < 8; k++)
        ltBlock(inst, kLtA, il, 150 + 4 * k, 80, 152 + 4 * k, 85 + k);
    }
  } else {
    alThick(inst, kAlPic, ip, g.py0);
    alThick(inst, kLtA, il, g.ly0);
  }
  tHB(inst, kSetVisibility, 0x17, 1);
  if (sc == 0) {
    tHB(inst, kRemoveAll, kAlPicB, 0);
    tHB(inst, kRemoveAll, kLtB, 0);
    tHB(inst, kSetVisibility, kAlPicB, 0);
    tHB(inst, kSetVisibility, kLtB, 0);
  }
  tHB(inst, kSetVisibility, kAlPic, 1);
  tHB(inst, kSetVisibility, kLtA, 1);
}
void alignTestStep() {
  if (!g_alAt)
    return;
  if (g_alStep && nowMs() - g_alAt < alDur(g_alStep - 1))
    return;
  static const char *const kWhat[4] = {
      "rulers: 31 bottom bar, red ticks x 0 50 100 150 200, white centre tick; 35 top bar, the same ticks, white ends",
      "the straight arrow in 31 centred, five lanes in 35 centred on the same x (the HUD: the stairs too)",
      "thickness in 31 and 35: no-width lines packed by rows, a block, packed by columns, widths 0-3 standing / lying, 1 px gaps",
      "over: emptied, hidden"};
  u32 st = g_alStep;
  g_dbg = 0;
  g_probeMs = nowMs();  // the answers to the log
  for (int z = 0; z < 2; z++) {
    char m[240];
    if (!g_hostOf[z]) {
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.05 aligntest: no HUDTerminal 82/%02x in the registry, nothing drawn there",
               z ? 2 : 0);
      logT(m);
      continue;
    }
    alScene(instOf(z), z, st);
    if (st >= 3 && st < (u32)kAlScenes)
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.05 aligntest scene %u of %u on 82/%02x: swap %u of %u: %s", st,
               (u32)kAlScenes - 1, z ? 2 : 0, st - 2, (u32)kAlSwaps,
               ((st - 3) & 1) ? "the right turn and three lanes into 31 / 35, then shown" : "straight and five lanes into 32 / 36, then shown");
    else
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.05 aligntest scene %u of %u on 82/%02x: %s", st, (u32)kAlScenes - 1, z ? 2 : 0,
               kWhat[st < 3 ? st : 3]);
    logT(m);
  }
  if (st >= (u32)kAlScenes) {
    g_alAt = 0;
    g_alStep = 0;
    redrawSoon();
    return;
  }
  g_alStep = st + 1;
  u32 t = nowMs();
  g_alAt = t ? t : 1;
}
// v1.7.03 "clustertest" (the owner's Tests folder, its own row: Test: cluster layers): what dims the top of the cluster's lane row
// (v0.9-v1.4's lanes there faded towards the top, 2026-12 photos) and sometimes blackens the picture's sides (v1.1 colour tests)?
// v1.7.02 found a white block over the whole lane row (82/00 cell 35, 283 x 40) unfaded, without a route and through a camera
// warning, the picture cells hidden. The owner's guess: a layer over our drawing, shown with some other cell. So the lane row keeps
// colour blocks (3 4 5 6, y 0..28) all the time, a small square under them (y 32..39) moving 6 px a step to tell the steps apart
// on the video, and on the cluster (82/00) only:
//   part 1, 8 s a step: the picture cells 31 / 32 hidden; 31 alone shown empty; 32 alone shown empty; 31 filled white and shown;
//     32 filled white and shown; 31 with a right turn (hudartpx.h) shown
//   part 2, 3 s a step: one cell at a time shown (then hidden again), with its frame shown: frame 23's cells; frame 38 alone, then
//     its cells; frame 47 alone, then its cells; the cells of no known frame with all three frames shown (docs/hud-lane-band.md)
// Then everything shown here hidden, the lane row emptied, the panel 23 hidden if nothing of ours is shown; logged step by step.
// v1.7.03 "masktest" (Test: picture mask, g_ctMode 1): the same for the black that sometimes covers the picture's sides (v1.1 colour
// tests, without a route): part 1 (8 s a step) 32 filled white alone, 31 filled white alone, both; part 2 as above with 31 filled
// white and shown throughout (the lane row's blocks and square as above).
volatile u32 g_ctAt, g_ctStep, g_ctMode;
struct CtStep {
  u8 cell, frames;  // frames: 1 = 23, 2 = 38, 4 = 47 shown with it; cell 0: part 1 (its own scene)
};
const CtStep kCt[] = {
    {0, 1}, {0, 1}, {0, 1}, {0, 1}, {0, 1}, {0, 1},  // part 1
    {24, 1}, {25, 1}, {26, 1}, {27, 1}, {28, 1}, {29, 1}, {30, 1}, {31, 1}, {32, 1}, {33, 1}, {34, 1}, {36, 1}, {37, 1}, {53, 1},
    {38, 3}, {39, 3}, {40, 3}, {41, 3}, {42, 3}, {43, 3}, {44, 3}, {45, 3}, {46, 3}, {54, 3},
    {47, 5}, {48, 5}, {49, 5}, {50, 5}, {51, 5}, {52, 5}, {55, 5},
    {56, 7}, {57, 7}, {58, 7}, {59, 7}, {60, 7}};
const u32 kCtN = sizeof kCt / sizeof kCt[0], kCtPart1 = 6, kMtPart1 = 3;
u32 ctPart1() {
  return g_ctMode ? kMtPart1 : kCtPart1;
}
u32 ctSteps() {  // the steps of this mode: part 1, then kCt's part 2
  return ctPart1() + kCtN - kCtPart1;
}
u32 ctDur(u32 st) {
  return st < ctPart1() ? 3000 : 1500;  // v1.7.08: 3 s / 1.5 s (8 s / 3 s before)
}
void ctLaneRow(u8 inst, u32 st) {
  u16 i = 1;
  tHB(inst, kRemoveAll, kLtA, 0);
  static const u8 kCol[4] = {3, 4, 5, 6};
  for (int c = 0; c < 4; c++) {
    tFill(inst, kLtA, kCol[c]);
    ltBlock(inst, kLtA, i, 10 + 45 * c, 0, 50 + 45 * c, 28);
  }
  tFill(inst, kLtA, 4);
  ltBlock(inst, kLtA, i, 6 * (int)st, 32, 6 * (int)st + 4, 39);
  tHB(inst, kSetVisibility, kLtA, 1);
}
void ctFrames(u8 inst, u8 want, u8 &shown) {  // frames 38 / 47 shown or hidden as the step wants (23 always shown)
  static const u16 kF[2] = {38, 47};
  for (int k = 0; k < 2; k++) {
    u8 bit = (u8)(2 << k);
    if ((want & bit) != (shown & bit))
      tHB(inst, kSetVisibility, kF[k], (want & bit) ? 1 : 0);
  }
  shown = want;
}
void clusterTestStep() {
  static u8 s_frames;  // frames 38 / 47 as shown by the step before
  static u8 s_cell;    // the cell the step before showed
  if (!g_ctAt)
    return;
  if (g_ctStep && nowMs() - g_ctAt < ctDur(g_ctStep - 1))
    return;
  u32 st = g_ctStep;
  g_dbg = 0;
  g_probeMs = nowMs();  // the answers to the log
  char m[200];
  const char *name = g_ctMode ? "masktest" : "clustertest";
  if (!g_hostOf[0]) {
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.03 %s: no HUDTerminal 82/00 in the registry, nothing drawn", name);
    logT(m);
    g_ctAt = 0;
    g_ctStep = 0;
    return;
  }
  u8 inst = instOf(0);
  if (st == 0) {
    s_frames = 1;
    s_cell = 0;
  }
  if (s_cell) {
    tHB(inst, kSetVisibility, s_cell, 0);
    s_cell = 0;
  }
  if (st >= ctSteps()) {  // over
    ctFrames(inst, 1, s_frames);
    tHB(inst, kRemoveAll, kLtA, 0);
    tHB(inst, kSetVisibility, kLtA, 0);
    tHB(inst, kRemoveAll, 31, 0);
    tHB(inst, kRemoveAll, 32, 0);
    tHB(inst, kSetVisibility, 31, 0);
    tHB(inst, kSetVisibility, 32, 0);
    if (!g_shown)
      tHB(inst, kSetVisibility, 0x17, 0);
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.03 %s on 82/00: over, all hidden, the lane row emptied", name);
    logT(m);
    g_ctAt = 0;
    g_ctStep = 0;
    redrawSoon();
    return;
  }
  tHB(inst, kSetVisibility, 0x17, 1);
  ctLaneRow(inst, st);
  u32 p1 = ctPart1(), n = ctSteps();
  const CtStep &c = kCt[st < p1 ? 0 : st - p1 + kCtPart1];
  u16 i = 1;
  if (st < p1 && !g_ctMode) {
    static const char *const kWhat[6] = {"31 and 32 hidden", "31 alone shown, empty", "32 alone shown, empty", "31 filled white, shown",
                                         "32 filled white, shown", "31 with a right turn, shown"};
    tHB(inst, kRemoveAll, 31, 0);
    tHB(inst, kRemoveAll, 32, 0);
    if (st == 3 || st == 4) {
      u16 h = st == 3 ? 31 : 32;
      tFill(inst, h, 4);
      ltBlock(inst, h, i, 0, 0, 220, 157);
    } else if (st == 5)
      tPic(inst, 31, i, art::px::kTurn[2], 0, 63, 4);
    bool on31 = st == 1 || st == 3 || st == 5, on32 = st == 2 || st == 4;
    tHB(inst, kSetVisibility, 31, on31 ? 1 : 0);
    tHB(inst, kSetVisibility, 32, on32 ? 1 : 0);
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.03 %s step %u of %u on 82/00 (3 s): %s; the lane row's blocks shown", name, st,
             n - 1, kWhat[st]);
  } else if (st < p1) {  // masktest part 1
    static const char *const kWhat[3] = {"32 filled white alone", "31 filled white alone", "31 and 32 filled white, both shown"};
    if (st == 0) {
      tHB(inst, kRemoveAll, 31, 0);
      tHB(inst, kRemoveAll, 32, 0);
      tFill(inst, 31, 4);
      ltBlock(inst, 31, i, 0, 0, 220, 157);
      i = 1;
      tFill(inst, 32, 4);
      ltBlock(inst, 32, i, 0, 0, 220, 157);
    }
    tHB(inst, kSetVisibility, 31, st >= 1 ? 1 : 0);
    tHB(inst, kSetVisibility, 32, st != 1 ? 1 : 0);
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.03 %s step %u of %u on 82/00 (3 s): %s", name, st, n - 1, kWhat[st]);
  } else {
    if (st == p1) {  // part 2: clustertest: the picture cells empty and hidden; masktest: 31 filled white and shown, 32 hidden
      tHB(inst, kRemoveAll, 31, 0);
      tHB(inst, kRemoveAll, 32, 0);
      if (g_ctMode) {
        tFill(inst, 31, 4);
        ltBlock(inst, 31, i, 0, 0, 220, 157);
      }
      tHB(inst, kSetVisibility, 31, g_ctMode ? 1 : 0);
      tHB(inst, kSetVisibility, 32, 0);
    }
    ctFrames(inst, c.frames, s_frames);
    bool keep = c.cell == 38 || c.cell == 47 || (g_ctMode && c.cell == 31);
    if (c.cell != 38 && c.cell != 47)
      tHB(inst, kSetVisibility, c.cell, 1);
    s_cell = keep ? 0 : c.cell;
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.03 %s step %u of %u on 82/00 (1.5 s): cell %u shown, frames%s%s%s shown%s", name, st,
             n - 1, c.cell, (c.frames & 1) ? " 23" : "", (c.frames & 2) ? " 38" : "", (c.frames & 4) ? " 47" : "",
             g_ctMode ? ", 31 white" : "");
  }
  logT(m);
  g_ctStep = st + 1;
  u32 t = nowMs();
  g_ctAt = t ? t : 1;
}
// v1.7.08 "lanerowtest" (the owner's Tests folder, in place of Test: cluster layers: Test: lane row). 2026-12-07 videos: the dim
// layer over the cluster's lane row went for a moment each time cell 36 was hidden (IMG_5468, IMG_5469), v1.7.02's test (36
// emptied and hidden) had none, nor has the drive since v1.7.06 (36 emptied and drawn with our lanes). The guess: the cluster keeps
// a picture of its own in 36 over 35, shown again after we hide it. Part A, the cluster (82/00) only, 35 with colour blocks
// (3 4 5 6, the whole 40 rows), 31 the step's number in small squares (step + 1), 2 s a step:
//   0 frame 23 shown, 35 drawn and shown, 36 not touched   1 36 hidden   2 frame 23 shown again (does 36 come back with it?)
//   3 36 hidden again   4 35 drawn again only   5 36 emptied only   6 36 shown, empty   7 frame 23 shown and 35 drawn again (as
//   the drive does)   8 nothing for 10 s (does the cluster fill 36 again?)   9 a white block of ours in 36 (x 200..280): over 35?
// Part B, the cluster and the HUD (3 s a scene): 10 edges: in 31 and 35, bars starting 0..5 rows from each edge (top, bottom; 31
// also left, right) and a centre tick (the cells' centres, which the arrow and the lanes now take); 11 fill rule: in 31 a solid
// block, the same block of 2-px-wide columns 2 px apart, and of 2-px rows (one block if the terminal fills the polygon's edge
// pixels, stripes if not); 12..14 the drive's drawing: the arrow centred in 31, lanes through laneCellDraw (3 lanes, 5 with a
// recommended one, 8). Then everything emptied and hidden, frame 23 hidden if nothing of ours is shown; logged step by step.
volatile u32 g_lrAt, g_lrStep;
const u32 kLrCover = 10, kLrSteps = kLrCover + 5;
u32 lrDur(u32 st) {
  return st == 8 ? 10000 : st < kLrCover ? 2000 : 3000;
}
void lrCounter(u8 inst, u32 st) {  // 31: st + 1 small squares, top left
  u16 i = 1;
  tHB(inst, kRemoveAll, kAlPic, 0);
  tFill(inst, kAlPic, 4);
  for (u32 k = 0; k <= st && k < 16; k++)
    ltBlock(inst, kAlPic, i, 4 + 6 * (int)k, 4, 8 + 6 * (int)k, 8);
  tHB(inst, kSetVisibility, kAlPic, 1);
}
void lrBlocks(u8 inst) {  // 35: colour blocks over the whole 40 rows, shown
  u16 i = 1;
  tHB(inst, kRemoveAll, kLtA, 0);
  static const u8 kCol[4] = {3, 4, 5, 6};
  for (int c = 0; c < 4; c++) {
    tFill(inst, kLtA, kCol[c]);
    ltBlock(inst, kLtA, i, 10 + 45 * c, 0, 50 + 45 * c, 39);
  }
  tHB(inst, kSetVisibility, kLtA, 1);
}
void lrCover(u8 inst, u32 st) {
  switch (st) {
    case 0:
      tHB(inst, kSetVisibility, 0x17, 1);
      tHB(inst, kRemoveAll, kAlPicB, 0);
      tHB(inst, kSetVisibility, kAlPicB, 0);
      lrBlocks(inst);
      break;
    case 1:
    case 3:
      tHB(inst, kSetVisibility, kLtB, 0);
      break;
    case 2:
      tHB(inst, kSetVisibility, 0x17, 1);
      break;
    case 4:
      lrBlocks(inst);
      break;
    case 5:
      tHB(inst, kRemoveAll, kLtB, 0);
      break;
    case 6:
      tHB(inst, kSetVisibility, kLtB, 1);
      break;
    case 7:
      tHB(inst, kSetVisibility, 0x17, 1);
      lrBlocks(inst);
      break;
    case 9: {
      u16 i = 1;
      tFill(inst, kLtB, 6);
      ltBlock(inst, kLtB, i, 200, 2, 280, 37);
      tHB(inst, kSetVisibility, kLtB, 1);
      break;
    }
    default:
      break;
  }
}
// edges of a cell W wide, rows y0..y1: bar k starts k rows below the top / ends k rows above the bottom; with sides, bar k starts k
// columns in from the left / ends k in from the right; a centre tick over the cell's middle (221 / 283: x 109..112, 140..143;
// 120 / 184: 58..62, 90..94)
void lrEdges(u8 inst, u16 h, int W, int y0, int y1, bool sides) {
  u16 i = 1;
  int len = y1 - y0 < 30 ? 6 : 12, c0 = W & 1 ? ((W - 1) >> 1) - 1 : (W >> 1) - 2, c1 = W & 1 ? c0 + 3 : c0 + 4;
  tHB(inst, kRemoveAll, h, 0);
  tFill(inst, h, 6);
  for (int k = 0; k < 6; k++) {
    int x = 20 + 5 * k;
    ltBlock(inst, h, i, x, y0 + k, x + 3, y0 + k + len);
    ltBlock(inst, h, i, W - x - 3, y1 + 1 - k - len, W - x, y1 + 1 - k);
  }
  if (sides) {
    int ym = (y0 + y1) >> 1;
    for (int k = 0; k < 6; k++) {
      int y = ym - 18 + 6 * k;
      ltBlock(inst, h, i, k, y, k + 12, y + 3);
      ltBlock(inst, h, i, W - k - 12, y, W - k, y + 3);
    }
    ltBlock(inst, h, i, c0, ym - (len << 1), c1, ym + (len << 1));
  } else
    ltBlock(inst, h, i, c0, y0, c1, y1 + 1);
  tHB(inst, kSetVisibility, h, 1);
}
void lrFill(u8 inst, int z) {  // 31: a solid block, the same of 2-px columns, of 2-px rows
  u16 i = 1;
  int S = z ? 10 : 20, y = z ? 20 : 40, x = z ? 20 : 40, g = z ? 6 : 10;
  tHB(inst, kRemoveAll, kAlPic, 0);
  tFill(inst, kAlPic, 4);
  ltBlock(inst, kAlPic, i, x, y, x + S, y + S);
  for (int k = 0; k < (S >> 1); k++)
    ltBlock(inst, kAlPic, i, x + S + g + 2 * k, y, x + S + g + 2 * k + 1, y + S);
  for (int k = 0; k < (S >> 1); k++)
    ltBlock(inst, kAlPic, i, x + 2 * (S + g), y + 2 * k, x + 2 * (S + g) + S, y + 2 * k + 1);
  tHB(inst, kSetVisibility, kAlPic, 1);
}
void lrLaneSet(Guide &g, u32 sc) {  // scenes 12..14: 3 lanes, 5 with a recommended one, 8
  static const int kN[3] = {3, 5, 8};
  // per lane: status, hl, first and second angle (1000 = none)
  static const short kL[3][8][4] = {
      {{0, 1000, -90, 1000}, {1, 0, 0, 1000}, {1, 0, 0, 90}},
      {{0, 1000, -180, -90}, {1, 1000, 0, 1000}, {2, 0, 0, 1000}, {1, 0, 0, 90}, {0, 1000, 90, 1000}},
      {{0, 1000, -90, 1000}, {0, 1000, -90, 1000}, {1, 1000, 0, 1000}, {2, 0, 0, 1000}, {1, 1000, 0, 1000}, {1, 1000, 0, 1000},
       {1, 0, 0, 90}, {0, 1000, 90, 1000}}};
  memset(&g, 0, sizeof g);
  u32 k = sc - (kLrCover + 2);
  g.nl = (u32)kN[k];
  for (u32 n = 0; n < g.nl; n++) {
    Lane &L = g.lanes[n];
    L.status = (u32)kL[k][n][0];
    L.hl = kL[k][n][1];
    L.na = 0;
    for (int a = 2; a < 4; a++)
      if (kL[k][n][a] != 1000)
        L.ang[L.na++] = kL[k][n][a];
  }
}
void lrPartB(u32 st) {
  Guide g;
  bool lanes = st >= kLrCover + 2;
  if (lanes)
    lrLaneSet(g, st);
  for (int z = 0; z < 2; z++) {
    if (!g_hostOf[z] || (z && !g_mirror))
      continue;
    u8 inst = instOf(z);
    const AlGeo &a = kAl[z];
    tHB(inst, kSetVisibility, 0x17, 1);
    if (st == kLrCover) {  // from part A (or the HUD untouched): the lane cells emptied and hidden, laneCellDraw starts afresh
      tHB(inst, kRemoveAll, kLtB, 0);
      tHB(inst, kSetVisibility, kLtB, 0);
      tHB(inst, kRemoveAll, kAlPicB, 0);
      tHB(inst, kSetVisibility, kAlPicB, 0);
      g_laneShown[z] = 0;
      lrEdges(inst, kAlPic, a.w, 0, a.h - 1, true);
      lrEdges(inst, kLtA, kLcW[z], kLcY0[z], kLcY0[z] + (z ? 16 : 39), false);
    } else if (st == kLrCover + 1) {
      lrFill(inst, z);
    } else {
      u16 i = 1;
      int side = art::px::kSide[z];
      tHB(inst, kRemoveAll, kAlPic, 0);
      tPic(inst, kAlPic, i, art::px::kTurn[st == kLrCover + 3 ? 3 : 2], z, (a.w - side) >> 1, (a.h - side) >> 1);
      tHB(inst, kSetVisibility, kAlPic, 1);
    }
  }
  if (lanes)
    laneCellDraw(g);  // both terminals, the drive's double buffer
}
void lanerowTestStep() {
  if (!g_lrAt)
    return;
  if (g_lrStep && nowMs() - g_lrAt < lrDur(g_lrStep - 1))
    return;
  static const char *const kWhat[kLrSteps] = {
      "frame 23 shown, 35 colour blocks shown, 36 not touched",
      "36 hidden",
      "frame 23 shown again",
      "36 hidden again",
      "35 drawn again only",
      "36 emptied only",
      "36 shown, empty",
      "frame 23 shown and 35 drawn again",
      "nothing for 10 s",
      "a white block in 36 (x 200..280), 36 shown",
      "edges: bars 0..5 rows / columns from each edge in 31 and 35, centre ticks",
      "fill rule: solid block, 2 px columns, 2 px rows in 31",
      "right turn centred in 31, 3 lanes through laneCellDraw",
      "straight centred in 31, 5 lanes (one recommended)",
      "right turn centred in 31, 8 lanes"};
  u32 st = g_lrStep;
  g_dbg = 0;
  g_probeMs = nowMs();  // the answers to the log
  char m[220];
  if (!g_hostOf[0]) {
    logT("CarPlayMenu: HUD: v1.7.08 lanerowtest: no HUDTerminal 82/00 in the registry, nothing drawn");
    g_lrAt = 0;
    g_lrStep = 0;
    return;
  }
  if (st >= kLrSteps) {  // over: both terminals emptied and hidden
    for (int z = 0; z < 2; z++) {
      if (!g_hostOf[z])
        continue;
      u8 inst = instOf(z);
      static const u16 kH[4] = {kLtA, kLtB, kAlPic, kAlPicB};
      for (int k = 0; k < 4; k++) {
        tHB(inst, kRemoveAll, kH[k], 0);
        tHB(inst, kSetVisibility, kH[k], 0);
      }
      g_laneShown[z] = 0;
      if (!g_shown)
        tHB(inst, kSetVisibility, 0x17, 0);
    }
    logT("CarPlayMenu: HUD: v1.7.08 lanerowtest: over, 31 32 35 36 emptied and hidden on both terminals");
    g_lrAt = 0;
    g_lrStep = 0;
    redrawSoon();
    return;
  }
  if (st < kLrCover) {
    u8 inst = instOf(0);
    lrCounter(inst, st);
    lrCover(inst, st);
  } else
    lrPartB(st);
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.08 lanerowtest step %u of %u (%u ms)%s: %s", st, kLrSteps - 1, lrDur(st),
           st < kLrCover ? " on 82/00" : " on 82/00 and 82/02", kWhat[st]);
  logT(m);
  g_lrStep = st + 1;
  u32 t = nowMs();
  g_lrAt = t ? t : 1;
}
// v1.7.09 "probetest" (the owner's Tests folder, its only row: Test: lane probe). One trip to the car for every open question (the
// owner, 2026-12-07: a test is tens of minutes of the owner's day, so each covers every hypothesis at once, past every known limit).
// Both terminals at once (filmed one at a time: the owner presses it twice). After every drawing into the lane cell 35 its pair 36
// is hidden (2026-12-07: while 36 shows, 35 under it is dimmed), unless the step is about 36.
//   0 ruler: in 31 and 35, a ruler line with ticks every 10 px (50: long) past the cell's width, and a diagonal staircase band
//     whose x says the row (the cluster's 31: 5 rows a step to y 190, 35: 2 rows a step to y 60; the HUD's 31: 3 rows to y 102,
//     35: 2 rows from y 40 to 120): the rows and columns each cell shows, beyond the sizes we know
//   1 edges: combs of 3 px teeth on each edge of 31 and 35, tooth k starting / ending k - 4 lines from the edge line (only what
//     is not negative: the cluster's top and left start at the edge)
//   2..4 tips: bright arrows side by side in 35 (straight: as drawn, + the top 2 / 3 / 4 / 6 rows / the whole head again as a
//     staircase polygon (level and upright edges only), 3 rows lower, the 2-row tip alone; left: as drawn, + the tip's 3 / 6
//     columns / the whole head); in 31 the big straight arrow as drawn (2), + its top 4 rows (3), + 12 rows (4; the HUD: 8)
//   5..17 cell 36: 35 with colour blocks; 5 36 shown over it, 6 36 hidden, 7 35 shown only, 8 36 hidden, 9 a polygon added to 35
//     only, 10 36 hidden, 11 35 emptied and drawn again only, 12 36 hidden, 13 nothing for 10 s, 14 frame 23 hidden and shown,
//     15 36 hidden, then 20e 35 -> 36 and 36 -> 35, 16 35 hidden and 36 shown alone (empty), 17 35 shown and 36 hidden
//   18..24 the drive's drawing (laneCellDraw, the arrow centred in 31): 3 lanes (the first drawing), 5, 8, 5, frame 23 hidden and
//     shown then 3, the lanes hidden (laneCellHide, a route's end), 5 (the first drawing again)
//   25 negative coordinates, last (a refusal or a bad state can spoil nothing after it): bars starting at -3 / -2 / -1 and 0 on
//     the top and left of 31 and 35 (the HUD's 35: the left), each its own polygon
// Then 31 32 35 36 emptied and hidden, frame 23 hidden if nothing of ours is shown; logged step by step.
volatile u32 g_pbAt, g_pbStep;
const u32 kPbSteps = 26;
u32 pbDur(u32 st) {
  return st <= 1 ? 6000 : st <= 4 ? 5000 : st == 13 ? 10000 : st <= 17 ? 3000 : st <= 24 ? 2500 : 6000;
}
void pbPoly(u8 inst, u16 h, u16 &idx, const int *xy, int k) {  // a polygon, negative coordinates sent as they are (s16)
  static u8 d[kPolyMsg];
  if (k < 3 || k > (int)kPolyPts)
    return;
  be16(d, h);
  be16(d + 2, idx++);
  d[4] = 3;
  d[5] = (u8)k;
  for (int i = 0; i < k; i++) {
    be16(d + 6 + 4 * i, (u16)(s16)xy[2 * i]);
    be16(d + 8 + 4 * i, (u16)(s16)xy[2 * i + 1]);
  }
  tSend(inst, kAddPolygon, d, 6 + 4 * (u32)k);
}
void pbRect(u8 inst, u16 h, u16 &idx, int x0, int y0, int x1, int y1) {
  int p[8] = {x0, y0, x1, y0, x1, y1, x0, y1};
  pbPoly(inst, h, idx, p, 4);
}
// a staircase polygon over n runs of consecutive lines (n >= 2): level and upright edges through the pixel centres; cols: the runs
// are columns (x = at, rows lo..hi); offset by ox, oy
void pbStair(u8 inst, u16 h, u16 &idx, const probe::Run *r, int n, bool cols, int ox, int oy) {
  static int p[2 * kPolyPts];
  int k = 0;
  auto put = [&](int a, int b) {  // a: along the run, b: the line
    int x = cols ? b : a, y = cols ? a : b;
    if (k && p[2 * k - 2] == x + ox && p[2 * k - 1] == y + oy)
      return;
    if (k < (int)kPolyPts) {
      p[2 * k] = x + ox;
      p[2 * k + 1] = y + oy;
      k++;
    }
  };
  if (n < 2)
    return;
  put(r[0].lo, r[0].at);
  put(r[0].hi, r[0].at);
  for (int i = 1; i < n; i++)
    if (r[i].hi != r[i - 1].hi) {
      put(r[i - 1].hi, r[i].at);
      put(r[i].hi, r[i].at);
    }
  put(r[n - 1].hi, r[n - 1].at);
  put(r[n - 1].lo, r[n - 1].at);
  for (int i = n - 1; i >= 1; i--)
    if (r[i - 1].lo != r[i].lo) {
      put(r[i].lo, r[i].at);
      put(r[i - 1].lo, r[i].at);
    }
  if (k >= 3)
    pbPoly(inst, h, idx, p, k);
}
// a band of blocks w wide, one a step of `rows` lines, from line y0 to y1, moving `dx` right a step from x0: drawn as staircase
// polygons of 20 lines each
void pbBand(u8 inst, u16 h, u16 &idx, int x0, int dx, int w, int y0, int y1, int rows) {
  static probe::Run r[24];
  int n = 0, x = x0, k = 0;
  for (int y = y0; y <= y1; y++) {
    r[n].at = (short)y;
    r[n].lo = (short)x;
    r[n].hi = (short)(x + w - 1);
    n++;
    if (++k == rows) {
      k = 0;
      x += dx;
    }
    if (n == 20 || y == y1) {
      pbStair(inst, h, idx, r, n, false, 0, 0);
      r[0] = r[n - 1];  // the next piece starts on the last line again (no gap)
      n = 1;
    }
  }
}
// a ruler line: rows y..y+1 from x 0 to x1, ticks 2 px wide every 10 px up to `len` (50: twice) above it; comb polygons of 16 ticks
void pbRuler(u8 inst, u16 h, u16 &idx, int y, int x1, int len) {
  static int p[2 * kPolyPts];
  for (int t0 = 0; t0 <= x1; t0 += 150) {  // 16 ticks a polygon, the next one starting on the last tick
    int k = 0, t1 = t0 + 150 < x1 ? t0 + 150 : x1, last = t0;
    p[k++] = t0, p[k++] = y + 1;
    for (int x = t0; x <= t1; x += 10) {
      int l = len, q = x;
      while (q >= 50)
        q -= 50;
      if (!q)
        l = len << 1;
      p[k++] = x, p[k++] = y;
      p[k++] = x, p[k++] = y - l;
      p[k++] = x + 1, p[k++] = y - l;
      p[k++] = x + 1, p[k++] = y;
      last = x + 1;
    }
    p[k++] = last, p[k++] = y + 1;
    pbPoly(inst, h, idx, p, k >> 1);
    if (t1 == x1)
      break;
  }
}
// a comb of 8 teeth, 3 px wide, `pitch` apart from u0 along an edge; tooth i reaches out to the line tip[i]; the comb's back two
// lines at `back`. edge: 0 top (lines are rows, the tips above the back), 1 bottom, 2 left (lines are columns), 3 right
void pbComb(u8 inst, u16 h, u16 &idx, int edge, int u0, int pitch, const int *tip, int back) {
  static int p[2 * 40];
  int k = 0, dir = edge == 0 || edge == 2 ? 1 : -1;  // from the tips towards the back
  auto put = [&](int u, int v) {
    p[k++] = edge < 2 ? u : v;
    p[k++] = edge < 2 ? v : u;
  };
  put(u0, back + dir);
  for (int i = 0; i < 8; i++) {
    int u = u0 + pitch * i;
    put(u, tip[i]);
    put(u + 2, tip[i]);
    put(u + 2, back);
    if (i < 7)
      put(u + pitch, back);
  }
  put(u0 + pitch * 7 + 2, back + dir);
  pbPoly(inst, h, idx, p, k >> 1);
}
struct PbCell {
  u16 h;
  int w, y0, y1;  // its width, its first and last row (the HUD's lane cell: 73..89)
};
PbCell pbCell(int z, bool lane) {
  PbCell c;
  c.h = lane ? kLtA : kAlPic;
  c.w = lane ? kLcW[z] : kAl[z].w;
  c.y0 = lane ? kLcY0[z] : 0;
  c.y1 = lane ? kLcY0[z] + (z ? 16 : 39) : kAl[z].h - 1;
  return c;
}
void pbShow(u8 inst, u16 h) {  // shown; in the lane cell 36 hidden after it (no dim layer)
  tHB(inst, kSetVisibility, h, 1);
  if (h == kLtA)
    tHB(inst, kSetVisibility, kLtB, 0);
}
void pbEdges(u8 inst, const PbCell &c) {
  u16 i = 1;
  int t[8];
  tHB(inst, kRemoveAll, c.h, 0);
  tFill(inst, c.h, 6);
  int ym = (c.y0 + c.y1) >> 1, xm = c.w >> 1;
  for (int k = 0; k < 8; k++)
    t[k] = c.y0 - 4 + k < 0 ? 0 : c.y0 - 4 + k;  // top: tooth k starts k - 4 rows from the first row (not above 0)
  pbComb(inst, c.h, i, 0, 30, 6, t, c.y0 + 10);
  for (int k = 0; k < 8; k++)
    t[k] = c.y1 + 4 - k;  // bottom: tooth k ends 4 - k rows past the last
  pbComb(inst, c.h, i, 1, c.w - 90, 6, t, c.y1 - 10);
  if (c.y1 - c.y0 >= 30) {  // left and right (not in the HUD's 17-row lane cell: its columns are on the ruler)
    int u0 = ym - 20 < c.y0 ? c.y0 : ym - 20, pitch = c.y1 - c.y0 < 60 ? 5 : 6;
    for (int k = 0; k < 8; k++)
      t[k] = k < 4 ? 0 : k - 4;  // left: tooth k starts at column k - 4 (not left of 0)
    pbComb(inst, c.h, i, 2, u0, pitch, t, 14);
    for (int k = 0; k < 8; k++)
      t[k] = c.w - 1 + 4 - k;  // right: tooth k ends 4 - k columns past the last
    pbComb(inst, c.h, i, 3, u0, pitch, t, c.w - 15);
  }
  pbRect(inst, c.h, i, xm - 1, ym - 3, xm + 1, ym + 3);  // the centre
  pbShow(inst, c.h);
}
void pbRulerScene(u8 inst, int z) {
  for (int lane = 0; lane < 2; lane++) {
    PbCell c = pbCell(z, lane);
    u16 i = 1;
    tHB(inst, kRemoveAll, c.h, 0);
    tFill(inst, c.h, 6);
    int yr = lane ? (z ? 81 : 20) : (c.y1 >> 1);
    pbRuler(inst, c.h, i, yr, c.w + 40, lane && z ? 3 : 4);
    if (!lane)
      pbBand(inst, c.h, i, 2, z ? 3 : 5, z ? 2 : 3, 0, z ? 102 : 190, z ? 3 : 5);
    else
      pbBand(inst, c.h, i, 2, 4, 3, z ? 40 : 0, z ? 120 : 60, 2);
    pbShow(inst, c.h);
  }
}
void pbLaneGlyph(u8 inst, u16 h, u16 &idx, int z, bool left, int ox, int oy) {  // a bright lane arrow as the drive draws it
  if (!z) {
    const art::Pic &pc = art::px::kLane[laneCellNamed(left ? "l" : "s", left ? "l" : "s")];
    for (u32 j = 0; j < pc.n; j++) {
      const art::px::Slot &sl = art::px::kSlot[pc.at + j];
      if (j && art::px::kSlot[pc.at + j - 1].at[0] == sl.at[0] && art::px::kSlot[pc.at + j - 1].n[0] == sl.n[0])
        continue;
      lcPoly(inst, h, idx++, art::px::kPts0 + 2 * sl.at[0], sl.n[0], ox, oy, false, art::px::kLaneW[0]);
    }
  } else {
    const art::Pic &q = art::px::kSimple[left ? 1 : 0];
    for (u32 j = 0; j < q.n; j++) {
      const art::Pic &pp = art::px::kSimplePoly[q.at + j];
      lcPoly(inst, h, idx++, art::px::kPtsS + 2 * pp.at, pp.n, ox, oy, false, art::px::kSimpleW[left ? 1 : 0]);
    }
  }
}
void pbTips(u8 inst, int z, u32 sc) {
  PbCell c = pbCell(z, true);
  u16 i = 1;
  tHB(inst, kRemoveAll, c.h, 0);
  tFill(inst, c.h, 4);
  const probe::Run *rs = z ? probe::kHudS : probe::kLaneS, *rl = z ? probe::kHudL : probe::kLaneL;
  int ns = z ? probe::kHudSN : probe::kLaneSN, nl = z ? probe::kHudLN : probe::kLaneLN;
  if (sc != 3) {  // straight: as drawn, + 2 / 3 / 4 / 6 rows / the head as a staircase, 3 rows lower, the tip alone
    static const int kRows[6] = {0, 2, 3, 4, 6, 99};
    for (int k = 0; k < 8; k++) {
      int ox = z ? 4 + 22 * k : 2 + 35 * k;
      if (k < 6) {
        pbLaneGlyph(inst, c.h, i, z, false, ox, c.y0);
        int n = kRows[k] < ns ? kRows[k] : ns;
        if (n >= 2)
          pbStair(inst, c.h, i, rs, n, false, ox, c.y0);
      } else if (k == 6)
        pbLaneGlyph(inst, c.h, i, z, false, ox, c.y0 + 3);
      else
        pbStair(inst, c.h, i, rs, 2, false, ox, c.y0);
    }
  } else {  // left: as drawn, + 3 / 6 columns / the head as a staircase
    static const int kCols[4] = {0, 3, 6, 99};
    for (int k = 0; k < 4; k++) {
      int ox = z ? 10 + 40 * k : 10 + 65 * k;
      pbLaneGlyph(inst, c.h, i, z, true, ox, c.y0);
      int n = kCols[k] < nl ? kCols[k] : nl;
      if (n >= 2)
        pbStair(inst, c.h, i, rl, n, true, ox, c.y0);
    }
  }
  pbShow(inst, c.h);
  // 31: the big straight arrow centred; + its top 4 rows (3), 12 (4; the HUD: 8) as a staircase
  const AlGeo &a = kAl[z];
  int side = art::px::kSide[z], bx = (a.w - side) >> 1, by = (a.h - side) >> 1;
  u16 j = 1;
  tHB(inst, kRemoveAll, kAlPic, 0);
  tPic(inst, kAlPic, j, art::px::kTurn[3], z, bx, by);
  int nb = sc == 2 ? 0 : sc == 3 ? 4 : z ? 8 : 12;
  if (nb) {
    tFill(inst, kAlPic, (u8)kFill);
    pbStair(inst, kAlPic, j, z ? probe::kBig1 : probe::kBig0, nb, false, bx, by);
  }
  tHB(inst, kSetVisibility, kAlPic, 1);
}
void pbBlocks(u8 inst, int z, bool empty) {  // 35: colour blocks over all its rows (not shown here)
  PbCell c = pbCell(z, true);
  u16 i = 1;
  if (empty)
    tHB(inst, kRemoveAll, c.h, 0);
  static const u8 kCol[4] = {3, 4, 5, 6};
  for (int k = 0; k < 4; k++) {
    tFill(inst, c.h, kCol[k]);
    if (z)
      pbRect(inst, c.h, i, 10 + 25 * k, c.y0, 30 + 25 * k, c.y1);
    else
      pbRect(inst, c.h, i, 10 + 45 * k, c.y0, 50 + 45 * k, c.y1);
  }
}
void pbCover(u8 inst, int z, u32 st) {
  PbCell c = pbCell(z, true);
  switch (st) {
    case 5:
      tHB(inst, kRemoveAll, kAlPic, 0);
      tHB(inst, kSetVisibility, kAlPic, 0);
      tHB(inst, kRemoveAll, kLtB, 0);
      pbBlocks(inst, z, true);
      tHB(inst, kSetVisibility, kLtA, 1);
      tHB(inst, kSetVisibility, kLtB, 1);
      break;
    case 6:
    case 8:
    case 10:
    case 12:
      tHB(inst, kSetVisibility, kLtB, 0);
      break;
    case 7:
      tHB(inst, kSetVisibility, kLtA, 1);
      break;
    case 9: {
      u16 i = 20;
      tFill(inst, c.h, 6);
      pbRect(inst, c.h, i, z ? 120 : 200, c.y0, z ? 130 : 215, c.y1);
      break;
    }
    case 11:
      pbBlocks(inst, z, true);
      break;
    case 14:
      tHB(inst, kSetVisibility, 0x17, 0);
      tHB(inst, kSetVisibility, 0x17, 1);
      break;
    case 15:
      tHB(inst, kSetVisibility, kLtB, 0);
      alSwitch(inst, kLtA, kLtB);
      alSwitch(inst, kLtB, kLtA);
      break;
    case 16:
      tHB(inst, kSetVisibility, kLtA, 0);
      tHB(inst, kSetVisibility, kLtB, 1);
      break;
    case 17:
      tHB(inst, kSetVisibility, kLtA, 1);
      tHB(inst, kSetVisibility, kLtB, 0);
      break;
    default:
      break;
  }
}
void pbLaneSet(Guide &g, int k) {  // 3 lanes, 5 with a recommended one, 8
  static const int kN[3] = {3, 5, 8};
  static const short kL[3][8][4] = {
      {{0, 1000, -90, 1000}, {1, 0, 0, 1000}, {1, 0, 0, 90}},
      {{0, 1000, -180, -90}, {1, 1000, 0, 1000}, {2, 0, 0, 1000}, {1, 0, 0, 90}, {0, 1000, 90, 1000}},
      {{0, 1000, -90, 1000}, {0, 1000, -90, 1000}, {1, 1000, 0, 1000}, {2, 0, 0, 1000}, {1, 1000, 0, 1000}, {1, 1000, 0, 1000},
       {1, 0, 0, 90}, {0, 1000, 90, 1000}}};
  memset(&g, 0, sizeof g);
  g.nl = (u32)kN[k];
  for (u32 n = 0; n < g.nl; n++) {
    Lane &L = g.lanes[n];
    L.status = (u32)kL[k][n][0];
    L.hl = kL[k][n][1];
    for (int a = 2; a < 4; a++)
      if (kL[k][n][a] != 1000)
        L.ang[L.na++] = kL[k][n][a];
  }
}
void pbDrive(u32 st) {
  static const signed char kSet[7] = {0, 1, 2, 1, 0, -1, 1};
  int k = kSet[st - 18];
  for (int z = 0; z < 2; z++) {
    if (!g_hostOf[z] || (z && !g_mirror))
      continue;
    u8 inst = instOf(z);
    const AlGeo &a = kAl[z];
    if (st == 18) {  // from the steps before: both lane cells empty and hidden, laneCellDraw starts afresh
      tHB(inst, kRemoveAll, kLtA, 0);
      tHB(inst, kRemoveAll, kLtB, 0);
      tHB(inst, kSetVisibility, kLtA, 0);
      tHB(inst, kSetVisibility, kLtB, 0);
      g_laneShown[z] = 0;
    }
    if (st == 22) {
      tHB(inst, kSetVisibility, 0x17, 0);
      tHB(inst, kSetVisibility, 0x17, 1);
    }
    if (k >= 0) {
      u16 i = 1;
      int side = art::px::kSide[z];
      tHB(inst, kRemoveAll, kAlPic, 0);
      tPic(inst, kAlPic, i, art::px::kTurn[k == 1 ? 3 : 2], z, (a.w - side) >> 1, (a.h - side) >> 1);
      tHB(inst, kSetVisibility, kAlPic, 1);
    }
  }
  if (k >= 0) {
    Guide g;
    pbLaneSet(g, k);
    laneCellDraw(g);
  } else
    laneCellHide();
}
void pbNegative(u8 inst, int z) {  // bars starting at -3, -2, -1 and 0 on the top and the left, each its own polygon
  for (int lane = 0; lane < 2; lane++) {
    PbCell c = pbCell(z, lane);
    u16 i = 1;
    tHB(inst, kRemoveAll, c.h, 0);
    tFill(inst, c.h, 6);
    if (c.y0 == 0)
      for (int k = 0; k < 4; k++)
        pbRect(inst, c.h, i, 10 + 6 * k, k - 3, 12 + 6 * k, k + 9);
    int ym = (c.y0 + c.y1) >> 1;
    for (int k = 0; k < 4; k++)
      pbRect(inst, c.h, i, k - 3, ym - 10 + 5 * k, k + 9, ym - 8 + 5 * k);
    pbShow(inst, c.h);
  }
}
void probeTestStep() {
  if (!g_pbAt)
    return;
  if (g_pbStep && nowMs() - g_pbAt < pbDur(g_pbStep - 1))
    return;
  static const char *const kWhat[kPbSteps] = {
      "ruler: ticks every 10 px past the cells, a diagonal band whose x says the row (31 and 35)",
      "edges: combs on each edge of 31 and 35, tooth k starting / ending k - 4 lines from the edge (none negative)",
      "tips: straight lane arrows as drawn, + 2 / 3 / 4 / 6 rows / the head as a staircase, 3 rows lower, the tip alone; 31 the "
      "big straight as drawn",
      "tips: left lane arrows as drawn, + 3 / 6 columns / the head as a staircase; 31 the big straight + its top 4 rows",
      "tips: the straight lane arrows again; 31 the big straight + its top 12 rows (the HUD: 8)",
      "36: 35 colour blocks shown, 36 shown over it (empty)",
      "36: hidden",
      "36: 35 shown only (204)",
      "36: hidden",
      "36: a polygon added to 35 only",
      "36: hidden",
      "36: 35 emptied and drawn again only",
      "36: hidden",
      "36: nothing for 10 s",
      "36: frame 23 hidden and shown",
      "36: hidden, then 20e 35 -> 36 and 36 -> 35",
      "36: 35 hidden, 36 shown alone (empty)",
      "36: 35 shown, 36 hidden",
      "drive: 3 lanes (the first drawing), the arrow centred",
      "drive: 5 lanes",
      "drive: 8 lanes",
      "drive: 5 lanes",
      "drive: frame 23 hidden and shown, 3 lanes",
      "drive: the lanes hidden (a route's end)",
      "drive: 5 lanes (the first drawing again)",
      "negative coordinates: bars from -3 / -2 / -1 / 0 on the top and left of 31 and 35"};
  u32 st = g_pbStep;
  g_dbg = 0;
  g_probeMs = nowMs();  // the answers to the log
  if (!g_hostOf[0] && !g_hostOf[1]) {
    logT("CarPlayMenu: HUD: v1.7.09 probetest: no HUDTerminal in the registry, nothing drawn");
    g_pbAt = 0;
    g_pbStep = 0;
    return;
  }
  if (st >= kPbSteps) {  // over
    for (int z = 0; z < 2; z++) {
      if (!g_hostOf[z])
        continue;
      u8 inst = instOf(z);
      static const u16 kH[4] = {kLtA, kLtB, kAlPic, kAlPicB};
      for (int k = 0; k < 4; k++) {
        tHB(inst, kRemoveAll, kH[k], 0);
        tHB(inst, kSetVisibility, kH[k], 0);
      }
      g_laneShown[z] = 0;
      if (!g_shown)
        tHB(inst, kSetVisibility, 0x17, 0);
    }
    logT("CarPlayMenu: HUD: v1.7.09 probetest: over, 31 32 35 36 emptied and hidden on both terminals");
    g_pbAt = 0;
    g_pbStep = 0;
    redrawSoon();
    return;
  }
  if (st >= 18 && st <= 24)
    pbDrive(st);
  else
    for (int z = 0; z < 2; z++) {
      if (!g_hostOf[z] || (z && !g_mirror))
        continue;
      u8 inst = instOf(z);
      if (st <= 5 || st == 25)  // not in the steps about 36 after the first (frame 23 has its own step there)
        tHB(inst, kSetVisibility, 0x17, 1);
      if (st == 0) {
        tHB(inst, kRemoveAll, kAlPicB, 0);
        tHB(inst, kSetVisibility, kAlPicB, 0);
        pbRulerScene(inst, z);
      } else if (st == 1) {
        pbEdges(inst, pbCell(z, false));
        pbEdges(inst, pbCell(z, true));
      } else if (st <= 4)
        pbTips(inst, z, st);
      else if (st <= 17)
        pbCover(inst, z, st);
      else
        pbNegative(inst, z);
    }
  char m[260];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.09 probetest step %u of %u (%u ms): %s", st, kPbSteps - 1, pbDur(st), kWhat[st]);
  logT(m);
  g_pbStep = st + 1;
  u32 t = nowMs();
  g_pbAt = t ? t : 1;
}
// ---- v1.7.10 tests (the owner's Tests folder: three rows; the drive's drawing waits while one runs: scriptStep in the worker) ----
// Test: quick ("staletest", about 3 s, both terminals; for a stop while guiding): the state the tests of 2026-12-07 left before
// both drives whose HUD distance stood too far right from the route's start (until the BMW camera warning wrote its texts):
// drawn past the cells' edges (v1.7.09's ruler scene and negative bars in 31 and 35), then 31 32 35 36 emptied and hidden and
// frame 23 hidden; then the guidance drawn again at once (the next worker step). If the distance shifts now, the earlier test's
// state is the cause (a guess until then).
// Test: HUD texts ("abtest", about 1.5 min, both terminals, the HUD filmed): our own guidance drawn by drawManeuver with made-up
// maneuvers, the step's number as small squares in the picture's top left corner (3 a row).
//   A, the distance too far right: 1 baseline (650 m); 2 a route's start from cleared terminals (start marker "0 m", 1.1 km,
//   650 m: the order the iPhone gave on 12-07); 3 the same after the test state above; then 4..8 the state of 3 made again,
//   then one candidate each: 4 the texts written in the BMW navigation's order (street, unit, distance), 5 the distance in
//   UTF-16, 6 c07 "00 26 00 17 02" to the HUD (the navigation's at each warning), 7 the distance bar shown for 1 s, 8 frame 23
//   hidden and shown (v0.9 panel fix). Where the distance comes back to its place, that is what puts it right.
//   B, the HUD blank after a camera warning (2026-12-07 evening): 9 a maneuver with 3 lanes; 10 the same drawn again as after a
//   warning (the whole picture, texts again) and the panel fix 0.8 s later; 11 a new maneuver drawn (no panel fix); 12 as 10
//   without lanes; 13 c07 first, then as 10; 14 the panel fix alone. Where the HUD goes blank, that step's part is the cause.
// Test: cluster lanes ("lanegallery", about 15 s, the cluster filmed): the 35 lane pictures of the cluster's lane cell, 7 a page
// at the drive's pitch (40 px), grey parts in 3 and bright parts in 4, the page's number as squares in 31: the 23 px heads, the
// curves and the top rows drawn again (hud_art_px.py caps).
// Each ends with the terminals cleared (drawClear, 31 32 35 36 emptied and hidden) and the guidance drawn again if a route runs.
void panelFix();
volatile u32 g_scAt, g_scStep, g_scKind;  // the running test: 1 quick, 2 HUD texts, 3 cluster lanes, 4 HUD text shift, 5 camera warning; g_scAt 0: none
struct ScStep {
  unsigned char label, act;  // the step's number (squares), what is done
  unsigned short ms;         // then waited
};
enum {
  kScResidue = 1, kScEmpty, kScBase, kScClear, kScStart, kScKm, kScM, kScStockOrder, kScWide, kScC07, kScBarOn, kScBarOff,
  kScPanel, kScLanes3, kScAgain, kScNewMan, kScAgainNoLanes, kScPage, kScEnd, kScLanesOff, kScWide3,
  // v1.7.13 Test: camera warning (kind 5, camDo)
  kCpBase, kCpHidden, kCpOn35, kCpOn36, kCpNoLanes,                   // the case's start: our guidance drawn as when driving
  kCwText, kCwBar, kCwC07, kCwLanes,                                  // a warning as the BMW navigation makes it (HUD only)
  kCxEmpty, kCxDrawHidden, kCxShowHidden, kCxHideShown, kCxSwap, kCxPicPoly, kCxPicSwap, kCxDist, kCx25,  // one call kind each
  kCxLanesC07, kCxLanesC07Bar, kCxInPlace, kCxAppear, kCxOverwrite,   // ways to draw lanes during a warning
  kCb200, kCb150, kCb100, kCb50, kCb0,                                // the bar counted down (end 00)
  kCxRedraw, kCxPanel, kCx17, kCxC07Texts,                            // after the warning
  kTUtf, kTC07, kTIso                                                 // text shift: UTF-16 texts, c07, texts as always
};
const ScStep kScQuick[] = {{0, kScResidue, 1500}, {0, kScEmpty, 1000}, {0, kScEnd, 0}};
#define SC_REMAKE(n) {n, kScResidue, 1000}, {n, kScEmpty, 500}, {n, kScStart, 1000}, {n, kScKm, 1000}, {n, kScM, 1500}
const ScStep kScTexts[] = {
    {1, kScClear, 300}, {1, kScBase, 3000},
    {2, kScClear, 300}, {2, kScStart, 1000}, {2, kScKm, 1000}, {2, kScM, 3000},
    {3, kScClear, 300}, SC_REMAKE(3), {3, 0, 1500},
    SC_REMAKE(4), {4, kScStockOrder, 3000},
    SC_REMAKE(5), {5, kScWide, 3000},
    SC_REMAKE(6), {6, kScC07, 3000},
    SC_REMAKE(7), {7, kScBarOn, 1000}, {7, kScBarOff, 2000},
    SC_REMAKE(8), {8, kScPanel, 3000},
    {9, kScClear, 300}, {9, kScLanes3, 3000},
    {10, kScAgain, 800}, {10, kScPanel, 2500},
    {11, kScNewMan, 3000},
    {12, kScAgainNoLanes, 800}, {12, kScPanel, 2500},
    {13, kScC07, 300}, {13, kScAgain, 800}, {13, kScPanel, 2500},
    {14, kScPanel, 3000},
    {0, kScEnd, 0}};
#undef SC_REMAKE
const ScStep kScGallery[] = {{1, kScPage, 2500}, {2, kScPage, 2500}, {3, kScPage, 2500}, {4, kScPage, 2500}, {5, kScPage, 2500},
                             {0, kScEnd, 0}};
// v1.7.12 Test: HUD text shift (the HUD's texts too far right from the ignition and every route start until the BMW navigation's
// camera sequence: texts 1a 1c 1b, the bar, c07; 2026-12-07 / 12-08). Run right after the ignition, no route, the HUD filmed. No
// clearing first: the shifted state is drawn on as it is. 1 made-up guidance (shifted?), 2 the HUD's lane cells alone hidden, 3 the
// guidance with its lanes again, 4 c07 alone, 5 the three texts in UTF-16 in the BMW navigation's order, 6 the panel hidden and
// shown, 7 a route's start drawn again (shifted again?), 8-10 the panel, UTF-16, c07 again in the other order. Each step's number
// as squares in the picture's top left.
const ScStep kScShift[] = {
    {1, kScBase, 4000}, {2, kScLanesOff, 4000}, {3, kScBase, 3000}, {4, kScC07, 4000}, {5, kScWide3, 4000}, {6, kScPanel, 4000},
    {7, kScClear, 300}, {7, kScStart, 1500}, {7, kScKm, 1500}, {7, kScM, 3000},
    {8, kScPanel, 4000}, {9, kScWide3, 4000}, {10, kScC07, 4000},
    {0, kScEnd, 0}};
// v1.7.13 Test: camera warning (the owner, 2026-12-08: the HUD's camera warnings went early when CarPlay drew the HUD's lanes during
// them, 2026-12-07 19:59 and 2026-12-08 09:25; the HUD blank after some). Right after the ignition, no route, the HUD filmed.
// The BMW navigation's warning on the HUD is only texts 1a 1c 1b, the bar 35 (metres, ending 00), c07 twice, the texts again (logs
// 2026-12-07/08: no polygon, no visibility call); the texts' contents are not known (the answers do not carry them): made up here.
// 1-4 text shift: drawn (shifted?), UTF-16 texts alone, c07, texts as always. Then each case: our guidance (the number as tens bars
// and unit squares), the warning, one thing of ours: 5 nothing, 6 the shown lane cell emptied, 7 lanes into the hidden cell, 8 the
// hidden cell shown, 9 the shown cell hidden, 10 20e of the cells, 11 the whole lane drawing, 12 a polygon in the picture, 13 the
// picture buffers swapped and back, 14 the distance text, 15 0x25 hidden; 16 lanes + c07, 17 lanes + c07 + the bar, 18 lanes drawn
// between the bar and c07, 19 in place in 35, 20 in place in 36, 21 lanes appearing (35 shown), 22 drawn over without emptying,
// 23 no warning: the three ways one after another; 24 the bar counted down to 0, then waited; 25 our redraw after a warning, 26 the
// panel fix, 27 0x17 shown, 28 c07 + the texts.
#define CW(n) {n, kCwText, 500}, {n, kCwBar, 500}, {n, kCwC07, 400}, {n, kCwText, 2000}
#define CASE(n, prep, x) {n, prep, 1200}, CW(n), {n, x, 2500}
const ScStep kScCam[] = {
    {1, kCpBase, 3000}, {2, kTUtf, 3000}, {3, kTC07, 3000}, {4, kTIso, 3000},
    CASE(5, kCpBase, 0), CASE(6, kCpBase, kCxEmpty), CASE(7, kCpBase, kCxDrawHidden), CASE(8, kCpHidden, kCxShowHidden),
    CASE(9, kCpBase, kCxHideShown), CASE(10, kCpHidden, kCxSwap), CASE(11, kCpBase, kCwLanes), CASE(12, kCpBase, kCxPicPoly),
    CASE(13, kCpBase, kCxPicSwap), CASE(14, kCpBase, kCxDist), CASE(15, kCpBase, kCx25),
    CASE(16, kCpBase, kCxLanesC07), CASE(17, kCpBase, kCxLanesC07Bar),
    {18, kCpBase, 1200}, {18, kCwText, 500}, {18, kCwBar, 300}, {18, kCwLanes, 400}, {18, kCwC07, 400}, {18, kCwText, 4500},
    CASE(19, kCpOn35, kCxInPlace), CASE(20, kCpOn36, kCxInPlace), CASE(21, kCpNoLanes, kCxAppear), CASE(22, kCpBase, kCxOverwrite),
    {23, kCpBase, 1500}, {23, kCwLanes, 2000}, {23, kCxInPlace, 2000}, {23, kCxOverwrite, 2000},
    {24, kCpBase, 1200}, CW(24), {24, kCb200, 800}, {24, kCb150, 800}, {24, kCb100, 800}, {24, kCb50, 800}, {24, kCb0, 4000},
    {25, kCxRedraw, 2500}, {26, kCxPanel, 2500}, {27, kCx17, 2500}, {28, kCxC07Texts, 2500},
    {0, kScEnd, 0}};
#undef CASE
#undef CW
const ScStep *scTable(u32 kind, u32 &n) {
  n = kind == 1 ? sizeof kScQuick / sizeof kScQuick[0] : kind == 2 ? sizeof kScTexts / sizeof kScTexts[0]
                                                    : kind == 4 ? sizeof kScShift / sizeof kScShift[0]
                                                    : kind == 5 ? sizeof kScCam / sizeof kScCam[0]
                                                                : sizeof kScGallery / sizeof kScGallery[0];
  return kind == 1 ? kScQuick : kind == 2 ? kScTexts : kind == 4 ? kScShift : kind == 5 ? kScCam : kScGallery;
}
bool scDraws(u32 act) {  // the action draws the picture with the step's number itself
  return act == kScBase || act == kScStart || act == kScKm || act == kScLanes3 || act == kScAgain || act == kScAgainNoLanes ||
         act == kScNewMan;
}
// a made-up maneuver: 0 the start marker, 1 right (index 2), 2 left (index 3), with 3 lanes (pbLaneSet) unless noLanes
Guide scGuide(int which, bool noLanes) {
  Guide g;
  pbLaneSet(g, 0);
  if (noLanes || !which)
    g.nl = 0;
  g.active = true;
  g.type = which == 0 ? 11 : which == 1 ? 2 : 1;
  g.index = (u32)(which + 1);
  g.angle = which == 1 ? 90 : which == 2 ? -90 : 0;
  copyS(g.road, sizeof g.road, which ? "Test street" : "Test start");
  g.units = 5;
  return g;
}
void scMark(u32 label) {  // the step's number: squares in the picture's top left corner (3 a row), on both terminals
  if (!label)
    return;
  for (int z = 0; z < 2; z++) {
    if (!g_hostOf[z] || (z && !g_mirror))
      continue;
    u8 inst = instOf(z);
    u16 i = 100;
    tFill(inst, g_visible, 4);
    for (u32 k = 0; k < label && k < 15; k++)
      ltBlock(inst, g_visible, i, 2 + 6 * (int)(k % 3), 2 + 6 * (int)(k / 3), 5 + 6 * (int)(k % 3), 5 + 6 * (int)(k / 3));
  }
}
void scDraw(const Guide &g, const char *dn, const char *du, u32 label) {
  drawManeuver(g, dn, du, 0);
  scMark(label);
}
void scEmpty() {  // 31 32 35 36 emptied and hidden, frame 23 hidden: on both terminals
  for (int z = 0; z < 2; z++) {
    if (!g_hostOf[z])
      continue;
    u8 inst = instOf(z);
    static const u16 kH[4] = {kLtA, kLtB, kAlPic, kAlPicB};
    for (int k = 0; k < 4; k++) {
      tHB(inst, kRemoveAll, kH[k], 0);
      tHB(inst, kSetVisibility, kH[k], 0);
    }
    tHB(inst, kSetVisibility, 0x17, 0);
    g_laneShown[z] = 0;
  }
  g_shown = false;
  g_onScreen = false;
}
void scC07() {  // the BMW navigation's panel switch, to the HUD
  u8 d[5] = {0x00, 0x26, 0x00, 0x17, 0x02};
  if (g_hostOf[1])
    tSend(2, 0xC07, d, 5);
}
void scPage(u32 page) {  // the cluster's lane cell: lane pictures 7 (page - 1) .. 7 page - 1, grey in 3, bright in 4; 31 the squares
  if (!g_hostOf[0])
    return;
  u8 inst = instOf(0);
  tHB(inst, kSetVisibility, 0x17, 1);
  tHB(inst, kRemoveAll, kAlPicB, 0);
  tHB(inst, kSetVisibility, kAlPicB, 0);
  lrCounter(inst, page - 1);
  tHB(inst, kRemoveAll, kLtA, 0);
  int first = 7 * ((int)page - 1), left = lcLeft(0, 7, 40);
  u16 idx = 1;
  for (int tone = 1; tone >= 0; tone--) {
    tFill(inst, kLtA, tone ? 3 : 4);
    for (int i = 0; i < 7 && first + i < art::kLaneCellN; i++) {
      const art::Pic &pc = art::px::kLane[first + i];
      int ox = left + i * 40 + ((40 - art::px::kLaneW[0]) >> 1);
      for (u32 j = 0; j < pc.n; j++) {
        const art::px::Slot &sl = art::px::kSlot[pc.at + j];
        if (j && art::px::kSlot[pc.at + j - 1].at[0] == sl.at[0] && art::px::kSlot[pc.at + j - 1].n[0] == sl.n[0])
          continue;
        if ((art::kPolys[sl.base].tone == 1) != (tone == 1))
          continue;
        lcPoly(inst, kLtA, idx++, art::px::kPts0 + 2 * sl.at[0], sl.n[0], ox, kLcY0[0], false, art::px::kLaneW[0]);
      }
    }
  }
  tHB(inst, kSetVisibility, kLtA, 1);
  tHB(inst, kSetVisibility, kLtB, 0);  // after 35: no dim layer (2026-12-07)
  g_laneShown[0] = 0;
}
void scDo(const ScStep &st) {
  static Guide cur;
  switch (st.act) {
    case kScResidue:  // drawn past the cells' edges, as v1.7.09's test did
      for (int z = 0; z < 2; z++) {
        if (!g_hostOf[z] || (z && !g_mirror))
          continue;
        u8 inst = instOf(z);
        tHB(inst, kSetVisibility, 0x17, 1);
        pbRulerScene(inst, z);
        pbNegative(inst, z);
      }
      break;
    case kScEmpty:
      scEmpty();
      break;
    case kScClear:
      drawClear();
      break;
    case kScBase:
      cur = scGuide(1, false);
      scDraw(cur, "650", "m", st.label);
      break;
    case kScStart:  // a route's first picture: the start marker, "0 m"
      cur = scGuide(0, false);
      scDraw(cur, "0", "m", st.label);
      break;
    case kScKm:  // the first maneuver: 1.1 km
      cur = scGuide(1, false);
      scDraw(cur, "1.1", "km", st.label);
      break;
    case kScM:  // the distance goes on: the texts only, distance then unit (the worker's order)
      setText(hDist, "650");
      setText(hUnit, "m");
      break;
    case kScStockOrder:  // the BMW navigation's order: street, unit, distance
      setText(hStreet, cur.road);
      setText(hUnit, "m");
      setText(hDist, "650");
      break;
    case kScWide:
      g_encTest = kEncWide16;
      setText(hDist, "650");
      g_encTest = -1;
      break;
    case kScWide3:  // v1.7.12: street, unit, distance (the BMW navigation's order), all three UTF-16
      g_encTest = kEncWide16;
      g_encTestAll = true;
      setText(hStreet, cur.road);
      setText(hUnit, "m");
      setText(hDist, "650");
      g_encTest = -1;
      g_encTestAll = false;
      break;
    case kScLanesOff:  // v1.7.12: the HUD's lane cells (82/02) emptied and hidden, nothing else; the cluster's stay
      if (g_hostOf[1] && g_mirror) {
        u8 inst = instOf(1);
        tHB(inst, kRemoveAll, kLaneA, 0);
        tHB(inst, kRemoveAll, kLaneB, 0);
        tHB(inst, kSetVisibility, kLaneA, 0);
        tHB(inst, kSetVisibility, kLaneB, 0);
        g_laneShown[1] = 0;
      }
      break;
    case kScC07:
      scC07();
      break;
    case kScBarOn: {
      callHB(kSetVisibility, 0x35, 1);
      u8 v[7] = {0x00, 0x35, 0, 0, 0, 128, 0x02};
      call(0x227, v, 7);
      break;
    }
    case kScBarOff:
      callHB(kSetVisibility, 0x35, 0);
      break;
    case kScPanel:
      panelFix();
      break;
    case kScLanes3:
      cur = scGuide(1, false);
      scDraw(cur, "300", "m", st.label);
      break;
    case kScAgain:  // as after a warning: texts written again, the whole picture
    case kScAgainNoLanes:
      if (st.act == kScAgainNoLanes)
        cur.nl = 0;
      else if (!cur.nl)  // after 12: the maneuver of 9 again, with its lanes
        cur = scGuide(1, false);
      scDraw(cur, "300", "m", st.label);
      break;
    case kScNewMan:
      cur = scGuide(2, false);
      scDraw(cur, "250", "m", st.label);
      break;
    case kScPage:
      scPage(st.label);
      break;
    default:
      break;
  }
}
// v1.7.13: the step's number on both terminals, in the picture's top left: tens as bars (8 x 3), then units as squares (5 a row)
void scMark2(u32 label) {
  if (!label)
    return;
  for (int z = 0; z < 2; z++) {
    if (!g_hostOf[z] || (z && !g_mirror))
      continue;
    u8 inst = instOf(z);
    u16 i = 100, h = z ? mirrorHandle(g_visible) : g_visible;
    tFill(inst, h, 4);
    u32 t = 0, u = label;
    while (u >= 10)
      u -= 10, t++;
    for (u32 k = 0; k < t; k++)
      ltBlock(inst, h, i, 2 + 11 * (int)k, 2, 10 + 11 * (int)k, 4);
    for (u32 k = 0, c = 0, r = 0; k < u; k++) {
      ltBlock(inst, h, i, 2 + 5 * (int)c, 8 + 5 * (int)r, 4 + 5 * (int)c, 10 + 5 * (int)r);
      if (++c == 5)
        c = 0, r++;
    }
  }
}
bool camDraws(u32 act) {  // the case's first step draws the guidance itself: the number after it
  return act >= kCpBase && act <= kCpNoLanes;
}
Guide camGuide(int k) {  // the made-up right turn with lane set k (pbLaneSet: 3, 5, 8 lanes)
  Guide g = scGuide(1, false), t;
  pbLaneSet(t, k);
  g.nl = t.nl;
  memcpy(g.lanes, t.lanes, sizeof g.lanes);
  return g;
}
void camHudText(u16 h, const char *s) {  // a text on the HUD alone, ISO-8859-15 (coding 01)
  u8 d[40];
  u32 n = 0;
  be16(d, h);
  n = 2;
  d[n++] = 1;
  while (*s && n < sizeof d - 1)
    d[n++] = (u8)*s++;
  d[n++] = 0;
  tSend(2, 0x210, d, n);
}
void camBar(u32 m) {  // the bar 35 on the HUD as the BMW navigation sends it (ending 00)
  u8 d[7] = {0x00, 0x35, 0, 0, (u8)(m >> 8), (u8)m, 0x00};
  tSend(2, 0x227, d, 7);
}
void camC07() {
  u8 d[5] = {0x00, 0x26, 0x00, 0x17, 0x02};
  tSend(2, 0xC07, d, 5);
  tSend(2, 0xC07, d, 5);
}
void camDo(const ScStep &st) {
  static Guide cur;
  static int set;
  bool hud = g_hostOf[1] && g_mirror;
  u8 h2 = 2;
  u16 shown = g_laneShown[1], hid = shown == kLaneA ? kLaneB : kLaneA;
  switch (st.act) {
    case kCpBase:
    case kCpHidden:
    case kCpOn35:
    case kCpOn36:
    case kCpNoLanes: {
      set = 0;
      cur = st.act == kCpNoLanes ? scGuide(1, true) : camGuide(0);
      redrawSoon();
      drawManeuver(cur, "650", "m", 0);
      for (int k = 0; k < 2 && hud && ((st.act == kCpOn35 && g_laneShown[1] != kLaneA) || (st.act == kCpOn36 && g_laneShown[1] != kLaneB)); k++)
        laneCellDraw(cur);
      if (st.act == kCpHidden && hud) {  // the next lanes already in the hidden cell (not shown)
        Guide g = camGuide(1);
        u16 hh = g_laneShown[1] == kLaneA ? kLaneB : kLaneA;
        tHB(h2, kRemoveAll, hh, 0);
        lcHud(h2, hh, g, g.nl, false);
      }
      break;
    }
    case kCwText:
      camHudText(0x1a, "Camera");
      camHudText(0x1c, "m");
      camHudText(0x1b, "221");
      break;
    case kCwBar:
      camBar(221);
      break;
    case kCwC07:
      camC07();
      break;
    case kCwLanes:  // the whole lane drawing as when driving (both terminals), the next lane set
    case kCxLanesC07:
    case kCxLanesC07Bar:
      set = set == 2 ? 0 : set + 1;
      cur = camGuide(set);
      laneCellDraw(cur);
      if (st.act != kCwLanes)
        camC07();
      if (st.act == kCxLanesC07Bar)
        camBar(221);
      break;
    case kCxEmpty:
      if (hud && shown)
        tHB(h2, kRemoveAll, shown, 0);
      break;
    case kCxDrawHidden:
      if (hud) {
        Guide g = camGuide(1);
        tHB(h2, kRemoveAll, hid, 0);
        lcHud(h2, hid, g, g.nl, false);
      }
      break;
    case kCxShowHidden:
      if (hud) {
        tHB(h2, kSetVisibility, hid, 1);
        g_laneShown[1] = hid;  // both shown now; the next drawing goes on as from the hidden one
      }
      break;
    case kCxHideShown:
      if (hud && shown) {
        tHB(h2, kSetVisibility, shown, 0);
        g_laneShown[1] = 0;
      }
      break;
    case kCxSwap:
      if (hud && shown) {
        u8 d[4] = {(u8)(shown >> 8), (u8)shown, (u8)(hid >> 8), (u8)hid};
        tSend(h2, kSwitchVisibility, d, 4);
        g_laneShown[1] = hid;
      }
      break;
    case kCxPicPoly:
      if (hud) {
        u16 i = 120, pv = mirrorHandle(g_visible);
        tFill(h2, pv, 4);
        ltBlock(h2, pv, i, 104, 60, 112, 68);
      }
      break;
    case kCxPicSwap:
      if (hud) {
        u16 a = mirrorHandle(g_visible), b = mirrorHandle(otherBuf(g_visible));
        u8 d[4] = {(u8)(a >> 8), (u8)a, (u8)(b >> 8), (u8)b}, e[4] = {d[2], d[3], d[0], d[1]};
        tSend(h2, kSwitchVisibility, d, 4);
        usleep(300000);
        tSend(h2, kSwitchVisibility, e, 4);
      }
      break;
    case kCxDist:
      camHudText(0x1b, "200");
      break;
    case kCx25:
      tHB(h2, kSetVisibility, 0x25, 0);
      break;
    case kCxInPlace:  // the shown cell emptied and drawn again, no visibility call, no 20e
    case kCxOverwrite:  // the shown cell drawn over with the same item numbers, not emptied
      if (hud && shown) {
        set = set == 2 ? 0 : set + 1;
        cur = camGuide(set);
        if (st.act == kCxInPlace)
          tHB(h2, kRemoveAll, shown, 0);
        lcHud(h2, shown, cur, cur.nl, false);
      }
      break;
    case kCxAppear:  // no lanes before: 35 drawn, shown, 36 hidden (as laneCellDraw from nothing)
      if (hud) {
        cur = camGuide(1);
        tHB(h2, kRemoveAll, kLaneA, 0);
        lcHud(h2, kLaneA, cur, cur.nl, false);
        tHB(h2, kSetVisibility, kLaneA, 1);
        tHB(h2, kSetVisibility, kLaneB, 0);
        g_laneShown[1] = kLaneA;
      }
      break;
    case kCb200:
      camBar(200);
      break;
    case kCb150:
      camBar(150);
      break;
    case kCb100:
      camBar(100);
      break;
    case kCb50:
      camBar(50);
      break;
    case kCb0:
      camBar(0);
      break;
    case kCxRedraw:  // as when driving after a warning: the whole picture again
      redrawSoon();
      drawManeuver(cur, "650", "m", 0);
      break;
    case kCxPanel:
      panelFix();
      break;
    case kCx17:
      tHB(h2, kSetVisibility, 0x17, 1);
      break;
    case kCxC07Texts:
    case kTIso:  // the three texts as always (both terminals), the BMW navigation's order
      if (st.act == kCxC07Texts)
        camC07();
      setText(hStreet, cur.road);
      setText(hUnit, "m");
      setText(hDist, "650");
      break;
    case kTUtf:
      g_encTest = kEncWide16;
      g_encTestAll = true;
      setText(hStreet, cur.road);
      setText(hUnit, "m");
      setText(hDist, "650");
      g_encTest = -1;
      g_encTestAll = false;
      break;
    case kTC07: {
      u8 d[5] = {0x00, 0x26, 0x00, 0x17, 0x02};
      tSend(2, 0xC07, d, 5);
      break;
    }
    default:
      break;
  }
}
// v1.9.06 Test: separators ("septest", about 30 s, parked, no route, both terminals filmed; the owner, 2026-12-11: the middle dot
// after the time left looked wide): "0:10" and a made-up 8-character street (the length of the street in the owner's photo, whose
// last character the cell cut; no real names in the public repository) with five separators, 3 s each, twice: 1 " · " (as now), 2 "·", 3 one space, 4 " | ", 5 "|". The number in the distance cell
// (digits show on both terminals) and in the picture's top left. Replaces v1.8.02's Test: v1.8.02 (its steps decided).
struct StScene {
  unsigned char label, act;  // act: 0 the three texts, 3 the same with a code point beyond U+FFFF, 4 the compass (arg: heading | 16
                             // joined | 32 GPS lost), 5 all 16 headings (arg: 16 joined)
  const char *street, *dist, *unit;
  unsigned char arg;
};
// "0:10" + separator + "가나다라마바사아"
const StScene kSt[] = {
    {1, 0, "0:10 \xc2\xb7 \xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "1", "", 0},
    {2, 0, "0:10\xc2\xb7\xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "2", "", 0},
    {3, 0, "0:10 \xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "3", "", 0},
    {4, 0, "0:10 | \xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "4", "", 0},
    {5, 0, "0:10|\xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "5", "", 0},
    {1, 0, "0:10 \xc2\xb7 \xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "1", "", 0},
    {2, 0, "0:10\xc2\xb7\xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "2", "", 0},
    {3, 0, "0:10 \xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "3", "", 0},
    {4, 0, "0:10 | \xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "4", "", 0},
    {5, 0, "0:10|\xea\xb0\x80\xeb\x82\x98\xeb\x8b\xa4\xeb\x9d\xbc\xeb\xa7\x88\xeb\xb0\x94\xec\x82\xac\xec\x95\x84", "5", "", 0},
};
const u32 kStN = sizeof kSt / sizeof kSt[0], kStMs = 3000;
volatile u32 g_stStep, g_stAt, g_stPhase;
void stTexts(const char *street, const char *dist, const char *unit) {
  setText(hStreet, street);
  setText(hDist, dist);
  setText(hUnit, unit);
}
void stMark(u32 label) {  // the picture shown and emptied, then the number
  callH(kRemoveAll, g_visible);
  callHB(kSetVisibility, g_visible, 1);
  scMark2(label);
}
// true while it runs; one scene a kStMs (the compass steps 5 s)
bool streetStep() {
  u32 i = g_scStep;
  u32 now = nowMs();
  if (i && now - g_scAt < (i <= kStN && kSt[i - 1].act >= 4 ? 5000u : kStMs))
    return true;
  g_dbg = 0;
  g_probeMs = now;
  if (!g_hostOf[0] && !g_hostOf[1]) {
    logT("CarPlayMenu: HUD: v1.9.06 test (separators): no HUDTerminal in the registry, nothing drawn");
    g_scAt = 0;
    return false;
  }
  if (!i) {  // the start: our drawing cleared, the panel and its texts shown (the tests' rule: shown without a route)
    drawClear();
    scEmpty();
    for (int z = 0; z < 2; z++)
      if (g_hostOf[z] && (!z || g_mirror))
        tHB(instOf(z), kSetVisibility, 0x17, 1);
    callHB(kSetVisibility, hFrame, 1);
    callHB(kSetVisibility, hStreet, 1);
    callHB(kSetVisibility, hDist, 1);
    callHB(kSetVisibility, hUnit, 1);
    callHB(kSetVisibility, otherBuf(g_visible), 0);
  }
  if (i >= kStN) {
    drawClear();
    scEmpty();
    g_lastType = g_lastIndex = ~0u;
    memset(g_lastNum, 0xff, sizeof g_lastNum);
    memset(g_lastUnit, 0xff, sizeof g_lastUnit);
    memset(g_lastRoad, 0xff, sizeof g_lastRoad);
    logT("CarPlayMenu: HUD: v1.9.06 test (separators): over, the terminals cleared; the position or the route's guidance drawn again");
    g_scAt = 0;
    redrawSoon();
    return false;
  }
  const StScene &sc = kSt[i];
  char m[400];
  if (sc.act <= 3) {
    stMark(sc.label);
    g_textAstral = sc.act == 3;
    stTexts(sc.street, sc.dist, sc.unit);
    g_textAstral = 0;
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.9.06 test (separators): step %u: street \"%s\", distance \"%s\", unit \"%s\"%s", sc.label, sc.street, sc.dist,
             sc.unit, sc.act == 3 ? " (U+1F3B5 as a UTF-16 pair)" : "");
    logT(m);
  } else {
    stTexts(sc.street, "", "");
    bool merge = sc.arg & 16;
    if (sc.act == 4) {
      u32 t0 = nowMs(), n = cmpDraw(sc.arg & 15, sc.arg & 32, merge);
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.02 test: step %u: the compass, heading %u, %s%s: %u polygons, %u ms", sc.label, sc.arg & 15,
               merge ? "pieces joined by bridges" : "pieces alone", sc.arg & 32 ? ", GPS lost" : "", n, nowMs() - t0);
      logT(m);
    } else {
      u32 all = nowMs(), polys = 0;
      for (int d = 0; d < 16; d++) {
        u32 t0 = nowMs(), n = cmpDraw(d, false, merge);
        polys += n;
        snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.02 test: step %u: heading %d, %s: %u polygons, %u ms", sc.label, d,
                 merge ? "joined" : "alone", n, nowMs() - t0);
        logT(m);
      }
      snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.02 test: step %u: 16 headings %s: %u polygons, %u ms in all", sc.label,
               merge ? "joined" : "alone", polys, nowMs() - all);
      logT(m);
    }
    g_cmpDir = -1;
  }
  g_scStep = i + 1;
  now = nowMs();
  g_scAt = now ? now : 1;
  return true;
}
// true while a test runs (the worker sends nothing else meanwhile)
// v1.9.09 Test: type 0 vs 4 ("txtest", the owner, 2026-12-13): does transmission type 4 draw faster than 0 on this car? One scene
// (a right turn, the five-lane set with a recommended lane, three texts) drawn 20 times, type 0 and 4 in turn, 2.5 s apart. Each
// round: the time the drawing calls took to go out, and the time until the cluster had answered every one of them (at most 3 s), the
// calls, and the pictures refused. A summary line per type at the end (median and worst). g_tx is the round's type (no automatic
// switch meanwhile: g_txFixed) and goes back to what it was. Its number (1-20) in the picture's top left, as the other tests.
const u32 kTxRounds = 20, kTxGapMs = 2500;
volatile u32 g_txtStep;
u32 g_txtDraw[kTxRounds], g_txtDone[kTxRounds], g_txtCalls[kTxRounds], g_txtRef[kTxRounds], g_txtMiss[kTxRounds];
u32 g_txtSaveTx;
int g_txtSaveFixed;
void txSort(u32 *v, u32 n) {
  for (u32 i = 1; i < n; i++)
    for (u32 j = i; j && v[j - 1] > v[j]; j--) {
      u32 t = v[j];
      v[j] = v[j - 1];
      v[j - 1] = t;
    }
}
void txSummary(u32 type) {
  u32 d[kTxRounds], e[kTxRounds], n = 0, calls = 0, ref = 0, miss = 0;
  for (u32 r = type ? 1 : 0; r < kTxRounds; r += 2) {
    d[n] = g_txtDraw[r];
    e[n] = g_txtDone[r];
    calls += g_txtCalls[r];
    ref += g_txtRef[r];
    miss += g_txtMiss[r];
    n++;
  }
  txSort(d, n);
  txSort(e, n);
  char m[300];
  snprintf(m, sizeof m,
           "CarPlayMenu: HUD: v1.9.09 test (type 0 vs 4): type %u, %u rounds: calls out median %u ms (worst %u), all answered median %u ms "
           "(worst %u), %u calls, %u pictures refused, %u rounds not all answered in 3 s",
           type, n, d[n >> 1], d[n - 1], e[n >> 1], e[n - 1], calls, ref, miss);
  logT(m);
}
bool txTestStep() {
  u32 i = g_txtStep, now = nowMs();
  if (i && now - g_scAt < kTxGapMs)
    return true;
  g_dbg = 0;
  g_probeMs = now;
  if (!g_hostOf[0] && !g_hostOf[1]) {
    logT("CarPlayMenu: HUD: v1.9.09 test (type 0 vs 4): no HUDTerminal in the registry, nothing drawn");
    g_scAt = 0;
    return false;
  }
  if (!i) {
    g_txtSaveTx = g_tx;
    g_txtSaveFixed = g_txFixed;
    g_txFixed = 1;
    drawClear();
    scEmpty();
    for (int z = 0; z < 2; z++)
      if (g_hostOf[z] && (!z || g_mirror))
        tHB(instOf(z), kSetVisibility, 0x17, 1);
    callHB(kSetVisibility, hFrame, 1);
    logf1("CarPlayMenu: HUD: v1.9.09 test (type 0 vs 4): start, the type in use %u", g_txtSaveTx);
  }
  if (i >= kTxRounds) {
    g_tx = g_txtSaveTx;
    g_txFixed = g_txtSaveFixed;
    txSummary(0);
    txSummary(4);
    drawClear();
    scEmpty();
    g_lastType = g_lastIndex = ~0u;
    memset(g_lastNum, 0xff, sizeof g_lastNum);
    memset(g_lastUnit, 0xff, sizeof g_lastUnit);
    memset(g_lastRoad, 0xff, sizeof g_lastRoad);
    logf1("CarPlayMenu: HUD: v1.9.09 test (type 0 vs 4): over, type %u again; the position or the route's guidance drawn again", g_tx);
    g_scAt = 0;
    redrawSoon();
    return false;
  }
  u32 type = (i & 1) ? 4 : 0;
  g_tx = type;
  Guide g;
  pbLaneSet(g, 1);
  g.active = true;
  g.type = (i & 2) ? 1 : 2;  // left / right in turn: every round a new picture
  g.index = i;
  char dn[8];
  snprintf(dn, sizeof dn, "%u", 100 + i * 10);
  snprintf(g.road, sizeof g.road, "Test %u type %u", i + 1, type);
  u32 s0 = g_sent, a0 = g_answers, r0 = g_picRefused, t0 = nowMs();
  drawManeuver(g, dn, "m");
  scMark2(i + 1);
  u32 t1 = nowMs(), sent = g_sent - s0, t2 = t1;
  while (g_answers - a0 < sent && nowMs() - t0 < 3000) {
    usleep(2000);
    t2 = nowMs();
  }
  if (g_answers - a0 >= sent)
    t2 = nowMs();
  g_txtDraw[i] = t1 - t0;
  g_txtDone[i] = t2 - t0;
  g_txtCalls[i] = sent;
  g_txtRef[i] = g_picRefused - r0;
  g_txtMiss[i] = g_answers - a0 < sent ? 1 : 0;
  char m[240];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.9.09 test (type 0 vs 4): round %u, type %u: %u calls out in %u ms, %u of them answered in %u ms, %u refused",
           i + 1, type, sent, g_txtDraw[i], g_answers - a0, g_txtDone[i], g_txtRef[i]);
  logT(m);
  g_txtStep = i + 1;
  g_scAt = nowMs();
  return true;
}
// v1.9.12 Test: bitmap ("bmtest", the owner, 2026-12-14; plan: the project's bitmap-test-plan): does the 6WB HUD (82/02) take
// pictures as C05 (ImageAddBitmap, format 0x81: 32-bit RLE, ABGR with alpha; clusterhud's 6WB profile, seen in emulation only)?
// Car 2026-12-14 (v1.9.13): every cell answers a C05, the HUD shows it on 44/45 (184 x 89, where our arrow is, with our texts, no
// flash on a swap), 39/40 with frame 38 on, 24/25 for a moment; 31/32 and 19/20 show nothing; the cluster shows a small picture on
// 24, 44, 39. One call of type 1 is the fastest (a 2 KB arrow about 0.2 s, about 40 ms a KB); type 4 is not answered.
// v1.9.14 (the owner, 2026-12-14 11:25-12:27; plan: the project's v1.9.14-plan), one test a thing to film, each on a thread of its
// own (the worker draws nothing meanwhile: scriptStep), parked, no route (a route stops it); the step's name in the street line:
//   bmtest  (Tests row 440, the HUD): R rulers in 44 (its size, the HUD's frame 250 x 116, clusterhud's box 482 x 211 at (-194,-49))
//           over our polygons; K the lane cell 35 (lanes at (0,0) and (0,73)), 33, 29; A which is on top, 31's polygons or 44;
//           B alpha; E the time to put a picture together and code it; G the guidance as now and as the improved bitmap; C the
//           compass as now and as a bitmap; S three ways to swap; F the frame rate; then 5 s with nothing of the test
//   bmtestk (row 450, the cluster): K the small picture on 33, 29, 35, 48, 50; R rulers on 24 44 39 33 29 35 48 (the size answered,
//           221 x 158, 412 x 329)
//   bmtestn (row 460, the headlights, the HUD): polygon lanes and bitmap lanes; lights on, off; the HUD off and on by its button
volatile int g_bmRun;
u32 g_bmMode;  // 0 the HUD, 1 the cluster, 2 the headlights, 3 v2.0's picture swap
u32 g_bmChk;
const u32 kBmSegMax = 57344 - 10;
u8 g_bmMsg[57344 + 16];  // one C05 call: the 10-byte head and its share of the picture
u8 g_bmPic[150000];      // a picture coded here (a 412 x 329 ruler is the largest)
const u8 kBmInst = 2;    // the HUD
void bmLog(const char *m) {
  char b[300];
  snprintf(b, sizeof b, "CarPlayMenu: HUD: v1.9.14 bitmap test: %s", m);
  logT(b);
}
// a route, or the HUD gone: stop (checked at most every 500 ms)
bool bmGoOn() {
  if (g_bmStop)
    return false;
  u32 now = nowMs();
  if (now - g_bmChk < 500)
    return true;
  g_bmChk = now;
  Guide g;
  if (!g_hostOf[g_bmZ] || (readGuide(g) && g.active)) {
    g_bmStop = 1;
    bmLog(g_hostOf[g_bmZ] ? "a route started: stopped" : "the terminal left the registry: stopped");
    return false;
  }
  return true;
}
bool bmSleep(u32 ms) {
  u32 t0 = nowMs();
  while (nowMs() - t0 < ms) {
    if (!bmGoOn())
      return false;
    usleep(20000);
  }
  return true;
}
// one call to the HUD, waited for: 1 taken, -1 refused (g_bmErrCode), 0 no answer in waitMs; *ms the time to the answer
int bmCall(u16 fkt, const u8 *d, u32 n, u32 tx, u32 waitMs = 1500, u32 *ms = 0) {
  u16 host = g_hostOf[g_bmZ];
  if (!host || g_bmStop)
    return 0;
  u32 a0 = g_bmAck, e0 = g_bmErr, t0 = nowMs();
  noteSent(fkt, d, n);
  g_dbg = 0;
  dbgLine(g_bmZ ? "out 82/02" : "out 82/00", fkt, kOpStartResultAck, d, n < 24 ? n : 24);
  if (!send(host, kFBlock, (u8)(g_bmZ ? 2 : 0), fkt, kOpStartResultAck, d, n, tx))
    return 0;
  int r = 0;
  while (nowMs() - t0 < waitMs) {
    if (g_bmAck != a0) {
      r = 1;
      break;
    }
    if (g_bmErr != e0) {
      r = -1;
      break;
    }
    usleep(1000);
  }
  if (ms)
    *ms = nowMs() - t0;
  return r;
}
int bmHB(u16 fkt, u16 h, u8 b) {
  u8 d[3] = {(u8)(h >> 8), (u8)h, b};
  return bmCall(fkt, d, 3, g_tx);
}
int bmH(u16 fkt, u16 h) {
  u8 d[2] = {(u8)(h >> 8), (u8)h};
  return bmCall(fkt, d, 2, g_tx);
}
int bmSwitch(u16 hide, u16 show) {
  u8 d[4] = {(u8)(hide >> 8), (u8)hide, (u8)(show >> 8), (u8)show};
  return bmCall(kSwitchVisibility, d, 4, g_tx);
}
int bmC07(u8 a, u8 b) {  // c07 [00 a 00 b 02]
  u8 d[5] = {0, a, 0, b, 2};
  return bmCall(0xC07, d, 5, g_tx);
}
// a text in ISO-8859-15 (01), shown
void bmText(u16 h, const char *s) {
  u8 d[48];
  u32 n = 0;
  d[n++] = (u8)(h >> 8);
  d[n++] = (u8)h;
  d[n++] = 1;
  for (const char *q = s; *q && n < 44; q++)
    d[n++] = (u8)*q;
  d[n++] = 0;
  bmCall(kSetText, d, n, g_tx);
  bmHB(kSetVisibility, h, 1);
}
void bmLabel(const char *s, bool frame38 = false) {
  bmText(0x1a, s);
  if (frame38)
    bmText(0x2a, s);
}
// a picture's C05 calls: seg data bytes a call, type tx. 1 all taken, -1 refused (at the first), 0 an unanswered call
struct BmRes {
  int r;
  u32 calls, ms, worst;
};
BmRes bmPic(u16 h, const u8 *data, u32 len, u32 tx, u32 seg, int x = 0, int y = 0) {
  BmRes res = {1, 0, 0, 0};
  if (seg > kBmSegMax)
    seg = kBmSegMax;
  u32 segs = 0;
  for (u32 o = 0; o < len; o += seg)
    segs++;
  if (!segs || segs > 255) {
    res.r = 0;
    return res;
  }
  u32 t0 = nowMs();
  for (u32 k = 0, o = 0; k < segs; k++, o += seg) {
    u32 part = len - o < seg ? len - o : seg;
    u8 *m = g_bmMsg;
    m[0] = (u8)(h >> 8);
    m[1] = (u8)h;
    m[2] = (u8)((u32)x >> 8);
    m[3] = (u8)x;
    m[4] = (u8)((u32)y >> 8);
    m[5] = (u8)y;
    m[6] = 0x81;
    m[7] = (u8)(k + 1);
    m[8] = (u8)segs;
    m[9] = 0;
    memcpy(m + 10, data + o, part);
    u32 ms = 0;
    int r = bmCall(0xC05, m, 10 + part, tx, 3000, &ms);
    res.calls++;
    if (ms > res.worst)
      res.worst = ms;
    if (r <= 0) {
      res.r = r;
      break;
    }
  }
  res.ms = nowMs() - t0;
  return res;
}
// show h (its pair p hidden): 204 h on, 20E p -> h, 204 p off (the 6WB needs SetVisibility as well as the swap)
void bmShow(u16 h, u16 p) {
  bmHB(kSetVisibility, h, 1);
  bmSwitch(p, h);
  bmHB(kSetVisibility, p, 0);
}
void bmHide(u16 h) {
  bmH(kRemoveAll, h);
  bmHB(kSetVisibility, h, 0);
}
void bmLogRes(const char *what, const BmRes &r) {
  char m[200];
  snprintf(m, sizeof m, "%s: %s, %u calls in %u ms (slowest call %u ms)", what,
           r.r > 0 ? "taken" : r.r < 0 ? "refused" : "not answered", r.calls, r.ms, r.worst);
  if (r.r < 0) {
    char e[260];
    snprintf(e, sizeof e, "%s, code %02x to fkt %03x", m, g_bmErrCode, g_bmErrFkt);
    bmLog(e);
    return;
  }
  bmLog(m);
}
// ---- v1.9.14: pictures put together and coded on the head unit (tools/art/bm14.py's pieces, src/hudbm14.h) ----
// The canvas is cell 44's 184 x 89, four bytes a pixel in the coded order A B G R (alpha 0: all zero). bmPut decodes a piece onto it
// (bm14.py put's rule: alpha 0 nothing; onto an empty pixel or at alpha 255 copied; else each colour (old * (255 - a) + new * a) *
// 257 + 32768 >> 16, the alpha the larger), bmEnc codes rows again with bm_test.py rle32's runs (the same bytes for the same picture).
const u32 kCvW = 184, kCvH = 89;
u8 g_cv[286 * 116 * 4];  // v2.4: room for the extended bitmap (hudbgx.h); g_cvW x g_cvH in use, its first column and row g_cvOx, g_cvOy
u32 g_cvW = kCvW, g_cvH = kCvH;
int g_cvOx, g_cvOy;
void cvSize(u32 w, u32 h, int ox, int oy) {  // an empty canvas of w x h
  g_cvW = w, g_cvH = h, g_cvOx = ox, g_cvOy = oy;
  memset(g_cv, 0, w * h * 4);
}
u8 g_bmRow[512 * 4];
u8 g_bmPicB[16384];  // the second picture of the swap step
struct BmEnc {
  u8 *o;
  u32 n, cap;
  bool bad;
};
void encByte(BmEnc &e, u8 b) {
  if (e.n < e.cap)
    e.o[e.n++] = b;
  else
    e.bad = true;
}
void encPix(BmEnc &e, const u8 *p) {
  for (int k = 0; k < 4; k++)
    encByte(e, p[k]);
}
bool pixEq(const u8 *a, const u8 *b) {
  return a[0] == b[0] && a[1] == b[1] && a[2] == b[2] && a[3] == b[3];
}
void encBegin(BmEnc &e, u8 *o, u32 cap, u32 w, u32 h) {
  e.o = o, e.n = 0, e.cap = cap, e.bad = false;
  encByte(e, (u8)(w >> 8)), encByte(e, (u8)w), encByte(e, (u8)(h >> 8)), encByte(e, (u8)h);
}
void encRow(BmEnc &e, const u8 *row, u32 w) {
  u32 i = 0;
  while (i < w) {
    u32 n = 1;
    while (i + n < w && n < 127 && pixEq(row + 4 * (i + n), row + 4 * i))
      n++;
    if (n >= 2) {
      encByte(e, (u8)(0x80 | n));
      encPix(e, row + 4 * i);
      i += n;
      continue;
    }
    n = 1;
    while (i + n < w && n < 127 && (i + n + 1 >= w || !pixEq(row + 4 * (i + n), row + 4 * (i + n + 1))))
      n++;
    encByte(e, (u8)n);
    for (u32 q = 0; q < n; q++)
      encPix(e, row + 4 * (i + q));
    i += n;
  }
}
u32 encEnd(BmEnc &e) {
  while (e.n & 7)
    encByte(e, 0);
  return e.bad ? 0 : e.n;
}
u32 cvCode(u8 *out, u32 cap) {
  BmEnc e;
  encBegin(e, out, cap, g_cvW, g_cvH);
  for (u32 j = 0; j < g_cvH; j++)
    encRow(e, g_cv + j * g_cvW * 4, g_cvW);
  return encEnd(e);
}
void cvPix(int x, int y, const u8 *s) {
  x -= g_cvOx, y -= g_cvOy;
  if (x < 0 || y < 0 || x >= (int)g_cvW || y >= (int)g_cvH || !s[0])
    return;
  u8 *t = g_cv + ((u32)y * g_cvW + (u32)x) * 4;
  u32 a = s[0];
  if (a == 255 || !t[0]) {
    t[0] = s[0], t[1] = s[1], t[2] = s[2], t[3] = s[3];
    return;
  }
  for (int c = 1; c < 4; c++)
    t[c] = (u8)((((u32)t[c] * (255 - a) + (u32)s[c] * a) * 257 + 32768) >> 16);
  if (a > t[0])
    t[0] = (u8)a;
}
void bmPut(const B14 &pc, int x0, int y0) {
  const u8 *d = pc.d;
  u32 n = pc.n;
  if (n < 4)
    return;
  u32 w = (u32)d[0] << 8 | d[1], h = (u32)d[2] << 8 | d[3], p = 4;
  for (u32 j = 0; j < h; j++)
    for (u32 i = 0; i < w;) {
      if (p >= n)
        return;
      u8 c = d[p++];
      u32 k = c & 0x7f;
      if (!k)
        return;
      if (c & 0x80) {
        if (p + 4 > n)
          return;
        for (u32 q = 0; q < k; q++)
          cvPix(x0 + (int)(i + q), y0 + (int)j, d + p);
        p += 4;
      } else {
        if (p + 4 * k > n)
          return;
        for (u32 q = 0; q < k; q++)
          cvPix(x0 + (int)(i + q), y0 + (int)j, d + p + 4 * q);
        p += 4 * k;
      }
      i += k;
    }
}
// the scenes (bm14.py SCENES): 0 an exit to the right, lanes straight not, straight not, straight can, right recommended;
// 1 a right turn, lanes left not, straight can, right recommended. way: 0 s, 1 l, 2 r, 3 u; state 0 not, 1 can, 2 recommended
struct BmLaneW {
  u8 way, st;
};
const BmLaneW kBmSc0[4] = {{0, 0}, {0, 0}, {0, 1}, {2, 2}}, kBmSc1[3] = {{1, 0}, {0, 1}, {2, 2}};
int bmLaneX(u32 i, u32 n) {  // bm14.py lane_x
  return 60 - 11 - 3 + (int)i * 22 - ((int)n - 1) * 11;
}
u32 bmScene(int k, int t, u8 *out, u32 cap) {
  cvSize(kCvW, kCvH, 0, 0);
  bmPut(kB14Arrow[k][t], 24, 0);
  const BmLaneW *L = k ? kBmSc1 : kBmSc0;
  u32 n = k ? 3 : 4;
  for (u32 i = 0; i < n; i++)
    bmPut(kB14Lane[t][L[i].way][L[i].st], bmLaneX(i, n), 72);
  return cvCode(out, cap);
}
u32 bmCompass(u32 h8, u8 *out, u32 cap) {  // 0, 45 .. 315 degrees
  cvSize(kCvW, kCvH, 0, 0);
  bmPut(kB14Card[h8 & 7], 24, 0);
  bmPut(kB14Tape[h8 & 7], 0, 72);
  return cvCode(out, cap);
}
// the headlights test's lanes: left of nothing, three lanes (not, can, recommended) right of the arrow's box, rows 28..44
u32 bmHlLanes(int t, u8 *out, u32 cap) {
  cvSize(kCvW, kCvH, 0, 0);
  for (u32 i = 0; i < 3; i++)
    bmPut(kB14Lane[t][i == 2 ? 2 : 0][i], 116 - 3 + (int)i * 22, 28);
  return cvCode(out, cap);
}
// the frame-rate counter: three digits; heavy: 8 rows of pixels that all differ (about 6 KB more), moved on with the counter
u32 bmCounter(u32 v, bool heavy, u8 *out, u32 cap) {
  cvSize(kCvW, kCvH, 0, 0);
  u32 dg[3] = {0, 0, 0};
  while (v >= 1000)
    v -= 1000;
  while (v >= 100)
    v -= 100, dg[0]++;
  while (v >= 10)
    v -= 10, dg[1]++;
  dg[2] = v;
  for (u32 i = 0; i < 3; i++)
    bmPut(kB14Digit[dg[i]], 56 + (int)i * 24, 4);
  if (heavy) {
    static const u8 kCol[7][3] = {{255, 0, 0}, {255, 160, 0}, {255, 255, 0}, {0, 255, 0}, {0, 200, 255}, {0, 0, 255}, {255, 0, 255}};
    u32 c0 = dg[2];
    for (u32 j = 56; j < 64; j++) {
      u32 c = c0;
      for (u32 i = 0; i < kCvW; i++) {
        u8 *t = g_cv + (j * kCvW + i) * 4;
        t[0] = 255, t[1] = kCol[c][2], t[2] = kCol[c][1], t[3] = kCol[c][0];
        if (++c == 7)
          c = 0;
      }
      if (++c0 >= 7)
        c0 -= 7;
    }
  }
  return cvCode(out, cap);
}
// ---- the ruler: lines every 50 (x cyan, y yellow, 2 px) with their values, ticks every 10 along the top and the left, a white
// border, the cell's own (0,0) a red square and its far edges (cw - 2 .. cw - 1, ch - 2 .. ch - 1) magenta, the picture's corners
// top right blue, bottom left green, bottom right orange. Values are the cell's coordinates: the picture's own plus (ox, oy).
const u16 kRulDig[11] = {0x7b6f, 0x2c97, 0x73e7, 0x73cf, 0x5bc9, 0x79cf, 0x79ef, 0x7249, 0x7bef, 0x7bcf, 0x01c0};  // 3 x 5, '-' last
void rulSet(u8 *row, u32 w, int x, u8 r, u8 g, u8 b) {
  if (x < 0 || x >= (int)w)
    return;
  u8 *t = row + 4 * (u32)x;
  t[0] = 255, t[1] = b, t[2] = g, t[3] = r;
}
// v mod 50 and mod 10 for the ruler's values (v >= -1000): by constants, so a multiplication (the car's libc has no __aeabi_uidiv;
// a subtraction loop was turned into a division by the compiler)
int rulMod50(int v) {
  return (int)((u32)(v + 1000) % 50u);
}
int rulMod10(int v) {
  return (int)((u32)(v + 1000) % 10u);
}
// row gy (0..9) of a number drawn twice the glyphs' size, its left edge at x0
void rulNum(u8 *row, u32 w, int x0, int v, u32 gy) {
  u32 ch[5], n = 0;
  if (v < 0)
    ch[n++] = 10, v = -v;
  static const int kP[3] = {100, 10, 1};
  bool any = false;
  for (int k = 0; k < 3; k++) {
    u32 d = 0;
    while (v >= kP[k])
      v -= kP[k], d++;
    if (d || any || k == 2)
      ch[n++] = d, any = true;
  }
  u32 gr = gy >> 1;
  for (u32 c = 0; c < n; c++) {
    u32 bits = (u32)(kRulDig[ch[c]] >> (3 * (4 - gr))) & 7;
    for (u32 col = 0; col < 3; col++)
      if (bits & (4u >> col)) {
        int x = x0 + (int)(8 * c + 2 * col);
        rulSet(row, w, x, 255, 255, 255);
        rulSet(row, w, x + 1, 255, 255, 255);
      }
  }
}
void rulRow(u32 y, u32 w, u32 h, int ox, int oy, u32 cw, u32 chh, u8 *row) {
  memset(row, 0, w * 4);
  int Y = (int)y + oy, my = rulMod50(Y), ty = rulMod10(Y);
  int mx = rulMod50(ox), tx = rulMod10(ox);
  for (u32 x = 0; x < w; x++) {
    int X = (int)x + ox;
    if (mx < 2)
      rulSet(row, w, (int)x, 0, 200, 255);
    if (my < 2)
      rulSet(row, w, (int)x, 255, 220, 0);
    if ((y < 7 && tx < 2) || (x < 7 && ty < 2))
      rulSet(row, w, (int)x, 255, 255, 255);
    if (x < 2 || y < 2 || x + 2 >= w || y + 2 >= h)
      rulSet(row, w, (int)x, 255, 255, 255);
    if (cw && Y >= 0 && Y < (int)chh && X >= 0 && X < (int)cw && (X + 2 >= (int)cw || Y + 2 >= (int)chh))
      rulSet(row, w, (int)x, 255, 0, 255);
    if (X >= 0 && X < 8 && Y >= 0 && Y < 8)
      rulSet(row, w, (int)x, 255, 0, 0);
    if (x + 8 >= w && y < 8)
      rulSet(row, w, (int)x, 0, 80, 255);
    if (x < 8 && y + 8 >= h)
      rulSet(row, w, (int)x, 0, 255, 0);
    if (x + 8 >= w && y + 8 >= h)
      rulSet(row, w, (int)x, 255, 140, 0);
    if (++mx == 50)
      mx = 0;
    if (++tx == 10)
      tx = 0;
  }
  if (y >= 9 && y < 19) {  // the x values along the top
    int m = rulMod50(ox);
    for (u32 x = 0; x < w; x++) {
      if (!m && x + 20 < w)
        rulNum(row, w, (int)x + 3, (int)x + ox, y - 9);
      if (++m == 50)
        m = 0;
    }
  }
  if (my >= 3 && my < 13 && y >= 20)  // the y values along the left
    rulNum(row, w, 9, Y - my, (u32)(my - 3));
}
u32 bmRuler(u32 w, u32 h, int ox, int oy, u32 cw, u32 chh, u8 *out, u32 cap) {
  if (w > 512)
    return 0;
  BmEnc e;
  encBegin(e, out, cap, w, h);
  for (u32 y = 0; y < h; y++) {
    rulRow(y, w, h, ox, oy, cw, chh, g_bmRow);
    encRow(e, g_bmRow, w);
  }
  return encEnd(e);
}
// ---- steps ----
// a call to the terminal tested without waiting for its answer (the swap and frame-rate steps)
void bmNw(u16 fkt, const u8 *d, u32 n) {
  u16 host = g_hostOf[g_bmZ];
  if (!host || g_bmStop)
    return;
  noteSent(fkt, d, n);
  g_dbg = 0;
  dbgLine(g_bmZ ? "out 82/02" : "out 82/00", fkt, kOpStartResultAck, d, n);
  send(host, kFBlock, (u8)(g_bmZ ? 2 : 0), fkt, kOpStartResultAck, d, n, g_tx);
}
void bmNwHB(u16 fkt, u16 h, u8 b) {
  u8 d[3] = {(u8)(h >> 8), (u8)h, b};
  bmNw(fkt, d, 3);
}
void bmNwSwitch(u16 hide, u16 show) {
  u8 d[4] = {(u8)(hide >> 8), (u8)hide, (u8)(show >> 8), (u8)show};
  bmNw(kSwitchVisibility, d, 4);
}
// a picture into h (cleared first), shown with p hidden (the way that works: 204 h on, 20E, 204 p off, each answered)
BmRes bmInto(u16 h, u16 p, const u8 *d, u32 n, int x = 0, int y = 0) {
  bmH(kRemoveAll, h);
  BmRes r = n ? bmPic(h, d, n, 1, kBmSegMax, x, y) : BmRes{0, 0, 0, 0};
  bmShow(h, p);
  return r;
}
u16 g_bmShown;  // 44 or 45: the one of the pair shown
u16 bmHid() {
  return g_bmShown == 0x2c ? 0x2d : 0x2c;
}
BmRes bm44(const u8 *d, u32 n, int x = 0, int y = 0) {
  u16 h = bmHid(), p = h == 0x2c ? 0x2d : 0x2c;
  BmRes r = bmInto(h, p, d, n, x, y);
  g_bmShown = h;
  return r;
}
void bmPolysOff() {  // our picture and lane cells hidden on the HUD (for a bitmap in 44)
  bmHB(kSetVisibility, 0x1f, 0);
  bmHB(kSetVisibility, 0x20, 0);
  bmHB(kSetVisibility, 0x23, 0);
  bmHB(kSetVisibility, 0x24, 0);
}
u32 bmAsk(u16 c) {  // C04 [c][01]: the size answered as w << 16 | h (0 none)
  u32 z = g_bmZ;
  u8 q[3] = {(u8)(c >> 8), (u8)c, 1};
  g_cellW[z][c] = g_cellH[z][c] = 0;
  bmCall(0xC04, q, 3, g_tx);
  bmSleep(250);
  return (u32)g_cellW[z][c] << 16 | g_cellH[z][c];
}
// a guide drawn with our polygons, as the scene k of the bitmaps; road: the step's name in the street line
Guide bmGuide(int k, const char *road, u32 index) {
  Guide g;
  memset(&g, 0, sizeof g);
  static const short kL[2][4][3] = {{{0, 1000, 0}, {0, 1000, 0}, {1, 0, 0}, {2, 90, 90}}, {{0, 1000, -90}, {1, 0, 0}, {2, 90, 90}}};
  g.nl = k ? 3 : 4;
  for (u32 n = 0; n < g.nl; n++) {
    Lane &L = g.lanes[n];
    L.status = (u32)kL[k][n][0];
    L.hl = kL[k][n][1];
    L.ang[L.na++] = kL[k][n][2];
  }
  g.active = true;
  g.type = k ? 2 : 8;  // a right turn; an off-ramp, its angle to the right
  g.angle = k ? 90 : 45;
  g.index = index;
  copyS(g.road, sizeof g.road, road);
  return g;
}
int bmT() {  // day 0, night 1
  return g_night == 1 ? 1 : 0;
}
// R: the ruler in 44, our polygons (scene 0) drawn as a reference: the cell's size at (0,0), the HUD's frame 250 x 116 at (0,0),
// clusterhud's extended box 482 x 211 at (-194,-49) (the owner 12:03: larger than the cell, the lane cell's own coordinates were not
// where it shows either)
bool bmhRulers() {
  static const struct {
    u32 w, h;
    int x, y;
  } kR[3] = {{184, 89, 0, 0}, {250, 116, 0, 0}, {482, 211, -194, -49}};
  char m[200];
  for (int k = 0; k < 3; k++) {
    if (!bmGoOn())
      return false;
    snprintf(m, sizeof m, "R%d ruler %ux%u", k + 1, kR[k].w, kR[k].h);
    Guide g = bmGuide(0, m, 40 + (u32)k);
    drawManeuver(g, "300", "m");
    u32 len = bmRuler(kR[k].w, kR[k].h, kR[k].x, kR[k].y, 184, 89, g_bmPic, sizeof g_bmPic);
    BmRes r = bm44(g_bmPic, len, kR[k].x, kR[k].y);
    snprintf(m, sizeof m, "R%d cell %u: ruler %u x %u at (%d,%d), %u bytes, with our polygons (31, 35)", k + 1, g_bmShown, kR[k].w,
             kR[k].h, kR[k].x, kR[k].y, len);
    bmLogRes(m, r);
    if (!bmSleep(6000))
      return false;
  }
  bmHide(0x2c);
  bmHide(0x2d);
  drawClear();
  scEmpty();
  bmHB(kSetVisibility, 0x17, 1);
  return true;
}
// K: other cells: the lane cell 35 (its pictures at (0,0) and at (0,73), the picture plane's rows where its polygons show), 33, 29
bool bmhCells() {
  char m[200];
  static const struct {
    u16 c;
    int y;
    bool lanes;
  } kK[4] = {{0x23, 0, true}, {0x23, 73, true}, {0x21, 0, false}, {0x1d, 0, false}};
  for (int k = 0; k < 4; k++) {
    if (!bmGoOn())
      return false;
    u16 c = kK[k].c, p = (u16)(c + 1);
    snprintf(m, sizeof m, "K%d c%u y%d", k + 1, c, kK[k].y);
    bmLabel(m);
    u32 sz = bmAsk(c);
    BmRes r = kK[k].lanes ? bmInto(c, p, kB14Lanes35.d, kB14Lanes35.n, 0, kK[k].y) : bmInto(c, p, kBmSmall, kBmSmallLen);
    snprintf(m, sizeof m, "K%d 82/02 cell %u: size %u x %u; %s at (0,%d)", k + 1, c, sz >> 16, sz & 0xffff,
             kK[k].lanes ? "five lanes 184 x 17" : "the small picture", kK[k].y);
    bmLogRes(m, r);
    if (!bmSleep(4000))
      return false;
    bmHide(c);
    bmHide(p);
  }
  return true;
}
// A: which is on top: a polygon block in 31 and a red frame with a window in 44; B: alpha levels in 44 over the same block
bool bmhLayers() {
  char m[200];
  bmLabel("A layers");
  tHB(kBmInst, kRemoveAll, 0x1f, 0);
  tFill(kBmInst, 0x1f, 4);
  tRect(kBmInst, 0x1f, 1, 10, 10, 110, 62);
  bmShow(0x1f, 0x20);
  BmRes r = bm44(kB14Window.d, kB14Window.n);
  snprintf(m, sizeof m, "A cell %u: a red frame round a window over a white polygon block in 31 (10,10)-(110,62)", g_bmShown);
  bmLogRes(m, r);
  if (!bmSleep(6000))
    return false;
  bmLabel("B alpha");
  r = bm44(kB14Alpha.d, kB14Alpha.n);
  snprintf(m, sizeof m, "B cell %u: white and blue at alpha 255 192 128 96 64 32, white darker instead, over the block", g_bmShown);
  bmLogRes(m, r);
  if (!bmSleep(7000))
    return false;
  bmHide(0x1f);
  bmHide(0x20);
  bmHide(0x2c);
  bmHide(0x2d);
  return true;
}
// E: the time the head unit takes to put a picture together and code it (20 times each)
void bmhCompose() {
  char m[240];
  u32 n[3] = {0, 0, 0}, ms[3];
  for (int k = 0; k < 3; k++) {
    u32 t0 = nowMs();
    for (int i = 0; i < 20; i++)
      n[k] = k < 2 ? bmScene(k, bmT(), g_bmPic, sizeof g_bmPic) : bmCompass((u32)i & 7, g_bmPic, sizeof g_bmPic);
    ms[k] = nowMs() - t0;
  }
  snprintf(m, sizeof m, "E put together and coded 20 times: scene 0 %u ms (%u bytes), scene 1 %u ms (%u bytes), compass %u ms (%u bytes)",
           ms[0], n[0], ms[1], n[1], ms[2], n[2]);
  bmLog(m);
}
// G: the guidance as now (our polygons) and as the improved bitmap in 44, two scenes, two rounds each
bool bmhGuide() {
  char m[200];
  for (int r = 0; r < 4; r++) {
    if (!bmGoOn())
      return false;
    int k = r & 1;
    snprintf(m, sizeof m, "G%d poly", r + 1);
    Guide g = bmGuide(k, m, 50 + (u32)r);
    drawManeuver(g, k ? "150" : "300", "m");
    bmLog(m);
    if (!bmSleep(5000))
      return false;
    snprintf(m, sizeof m, "G%d bitmap", r + 1);
    bmLabel(m);
    bmPolysOff();
    u32 t0 = nowMs(), len = bmScene(k, bmT(), g_bmPic, sizeof g_bmPic), tc = nowMs() - t0;
    BmRes res = bm44(g_bmPic, len);
    snprintf(m, sizeof m, "G%d cell %u: scene %d (%s), put together and coded in %u ms, %u bytes", r + 1, g_bmShown, k,
             bmT() ? "night" : "day", tc, len);
    bmLogRes(m, res);
    if (!bmSleep(5000))
      return false;
    bmHide(0x2c);
    bmHide(0x2d);
  }
  drawClear();
  scEmpty();
  bmHB(kSetVisibility, 0x17, 1);
  return true;
}
// C: the compass as now (polygons, 8 headings) and as the bitmap (card and tape in 44)
bool bmhCompass() {
  char m[200];
  for (u32 d = 0; d < 8; d++) {
    if (!bmGoOn())
      return false;
    cmpDraw((int)(2 * d), false, false);
    snprintf(m, sizeof m, "C poly %u", d * 45);
    bmLabel(m);
    if (!bmSleep(1500))
      return false;
  }
  drawClear();
  scEmpty();
  bmHB(kSetVisibility, 0x17, 1);
  for (u32 d = 0; d < 8; d++) {
    if (!bmGoOn())
      return false;
    snprintf(m, sizeof m, "C bitmap %u", d * 45);
    bmLabel(m);
    u32 len = bmCompass(d, g_bmPic, sizeof g_bmPic);
    BmRes r = bm44(g_bmPic, len);
    snprintf(m, sizeof m, "C cell %u: compass %u degrees, %u bytes", g_bmShown, d * 45, len);
    bmLogRes(m, r);
    if (!bmSleep(1500))
      return false;
  }
  bmHide(0x2c);
  bmHide(0x2d);
  return true;
}
// S: swapping two pictures (each into the hidden cell, waited for) with the visibility calls not waited for: 0 as now (204 new on,
// 20E, 204 old off), 1 the old off first (204 old off, 20E, 204 new on), 2 the swap alone (20E)
bool bmhSwap() {
  char m[200];
  u32 la = bmScene(0, bmT(), g_bmPic, sizeof g_bmPic), lb = bmScene(1, bmT(), g_bmPicB, sizeof g_bmPicB);
  BmRes r = bm44(g_bmPic, la);
  bmLogRes("S first picture", r);
  for (int meth = 0; meth < 3; meth++) {
    static const char *const kName[3] = {"on, swap, off", "off, swap, on", "swap alone"};
    snprintf(m, sizeof m, "S%d %s", meth + 1, kName[meth]);
    bmLabel(m);
    u32 worst = 0;
    for (int i = 0; i < 6; i++) {
      if (!bmGoOn())
        return false;
      u16 h = bmHid(), o = g_bmShown;
      bool b = g_bmShown == 0x2c ? (i & 1) == 0 : (i & 1) != 0;
      bmH(kRemoveAll, h);
      r = bmPic(h, b ? g_bmPicB : g_bmPic, b ? lb : la, 1, kBmSegMax);
      if (r.ms > worst)
        worst = r.ms;
      if (meth == 0)
        bmNwHB(kSetVisibility, h, 1), bmNwSwitch(o, h), bmNwHB(kSetVisibility, o, 0);
      else if (meth == 1)
        bmNwHB(kSetVisibility, o, 0), bmNwSwitch(o, h), bmNwHB(kSetVisibility, h, 1);
      else
        bmNwSwitch(o, h);
      g_bmShown = h;
      if (!bmSleep(1200))
        return false;
    }
    snprintf(m, sizeof m, "S%d %s: 6 swaps, the slowest picture %u ms", meth + 1, kName[meth], worst);
    bmLog(m);
  }
  bmHide(0x2c);
  bmHide(0x2d);
  return true;
}
// F: the frame rate: a counter (small, then with 8 rows of differing pixels, about 6 KB more), each picture into the hidden cell
// (its answer waited for) and swapped in without waiting, as fast as that goes, 6 s each
bool bmhFps() {
  char m[220];
  for (int heavy = 0; heavy < 2; heavy++) {
    snprintf(m, sizeof m, "F %s", heavy ? "8 KB" : "small");
    bmLabel(m);
    u32 t0 = nowMs(), frames = 0, lo = ~0u, hi = 0, bytes = 0, sum = 0;
    while (nowMs() - t0 < 6000 && frames < 600) {  // 600: 100 a second at most (and an end where the clock stands still)
      if (!bmGoOn())
        return false;
      u32 len = bmCounter(frames, heavy != 0, g_bmPic, sizeof g_bmPic);
      bytes = len;
      u16 h = bmHid(), o = g_bmShown;
      BmRes r = bmPic(h, g_bmPic, len, 1, kBmSegMax);
      if (r.r <= 0) {
        bmLogRes("F picture", r);
        break;
      }
      if (r.ms < lo)
        lo = r.ms;
      if (r.ms > hi)
        hi = r.ms;
      sum += r.ms;
      bmNwHB(kSetVisibility, h, 1), bmNwSwitch(o, h), bmNwHB(kSetVisibility, o, 0);
      g_bmShown = h;
      frames++;
    }
    snprintf(m, sizeof m, "F %s: %u pictures in %u ms (the last %u bytes), each answered in %u..%u ms, %u ms in all", heavy ? "heavy" : "small",
             frames, nowMs() - t0, bytes, lo == ~0u ? 0 : lo, hi, sum);
    bmLog(m);
    if (!bmSleep(1000))
      return false;
  }
  bmHide(0x2c);
  bmHide(0x2d);
  return true;
}
// the end: the cells used cleared and hidden, frames 38 and 47 off, 23 on, 5 s with nothing of the test (G: does anything stay)
void bmEnd(const u16 *cells, u32 n) {
  for (u32 i = 0; i < n; i++) {
    bmH(kRemoveAll, cells[i]);
    bmHB(kSetVisibility, cells[i], 0);
  }
  bmHB(kSetVisibility, 0x26, 0);
  bmHB(kSetVisibility, 0x2f, 0);
  bmHB(kSetVisibility, 0x17, 1);
  bmLabel("End check 5 s");
  bmSleep(5000);
  bmText(0x1a, "");
}
const u16 kBmHudCells[12] = {0x2c, 0x2d, 0x23, 0x24, 0x21, 0x22, 0x1d, 0x1e, 0x1f, 0x20, 0x27, 0x28};
#include "hudgear.h"  // v3.0: the gear and the driving mode
#include "hudbg.h"  // v1.9.16: the HUD's guidance as one bitmap
// v1.9.16 (the owner, 2026-12-14 13:52-15:28; the project's v1.9.16-plan): only what is not known yet, short.
//   B1..B4 four ways to swap two different pictures (the compass at 0 and 90 degrees in turn; v1.9.15's S step swapped the same
//     picture: its alternation was always the same value), three swaps each, 1.5 s apart: B1 show, swap, hide, each answer waited
//     for (v1.9.15: 0.3 s of both at once); B2 the same without waiting; B3 hide, swap, show without waiting (the bitmap guidance's
//     way until this says otherwise); B4 the swap (20E) alone
//   U the distance's unit over cell 44: a ruler on the cell's left (a tick every px, longer every 5 and 10 px, numbers at 10..40),
//     the HUD's distance and unit texts "5 m", "300 m", "1.2 km", "12.5 km", "999 m", 3 s each: how far "km" and long numbers come in
bool bmhSwap4() {
  char m[200];
  u32 la = bmCompass(0, g_bmPic, sizeof g_bmPic), lb = bmCompass(2, g_bmPicB, sizeof g_bmPicB);
  BmRes r = bm44(g_bmPic, la);
  bmLogRes("B first picture", r);
  bool b = true;  // the next picture: lb, then la, ...
  for (int meth = 0; meth < 4; meth++) {
    static const char *const kName[4] = {"show, swap, hide (waited)", "show, swap, hide", "hide, swap, show", "swap alone"};
    snprintf(m, sizeof m, "B%d %s", meth + 1, kName[meth]);
    bmLabel(m);
    u32 worst = 0;
    for (int i = 0; i < 3; i++) {
      if (!bmGoOn())
        return false;
      u16 h = bmHid(), o = g_bmShown;
      bmH(kRemoveAll, h);
      r = bmPic(h, b ? g_bmPicB : g_bmPic, b ? lb : la, 1, kBmSegMax);
      b = !b;
      if (r.ms > worst)
        worst = r.ms;
      u32 t0 = nowMs();
      if (meth == 0)
        bmHB(kSetVisibility, h, 1), bmSwitch(o, h), bmHB(kSetVisibility, o, 0);
      else if (meth == 1)
        bmNwHB(kSetVisibility, h, 1), bmNwSwitch(o, h), bmNwHB(kSetVisibility, o, 0);
      else if (meth == 2)
        bmNwHB(kSetVisibility, o, 0), bmNwSwitch(o, h), bmNwHB(kSetVisibility, h, 1);
      else
        bmNwSwitch(o, h);
      snprintf(m, sizeof m, "B%d swap %d: picture %u ms, the swap's calls %u ms", meth + 1, i + 1, r.ms, nowMs() - t0);
      bmLog(m);
      g_bmShown = h;
      if (!bmSleep(1500))
        return false;
    }
    snprintf(m, sizeof m, "B%d %s: 3 swaps, the slowest picture %u ms", meth + 1, kName[meth], worst);
    bmLog(m);
  }
  bmHide(0x2c);
  bmHide(0x2d);
  return true;
}
u32 bmUnitRuler(u8 *out, u32 cap) {
  cvSize(kCvW, kCvH, 0, 0);
  const BgRgb w = {255, 255, 255}, sky = {70, 185, 255};
  for (int x = 0; x <= 48; x++) {
    int len = x % 10 == 0 ? 8 : x % 5 == 0 ? 5 : 2;
    for (int y = 28; y < 28 + len; y++)
      bgPix(x, y, x % 10 == 0 ? sky : w, 255);
  }
  for (int k = 1; k <= 4; k++) {
    char nb[4];
    snprintf(nb, sizeof nb, "%d", k * 10);
    bgValue(k * 10, 48, nb, 3, -1, 0, sky, sky);
  }
  return cvCode(out, cap);
}
bool bmhUnits() {
  u32 len = bmUnitRuler(g_bmPic, sizeof g_bmPic);
  BmRes r = bm44(g_bmPic, len);
  bmLogRes("U ruler", r);
  static const char *const kD[5] = {"5", "300", "1.2", "12.5", "999"}, *const kU[5] = {"m", "m", "km", "km", "m"};
  for (int i = 0; i < 5; i++) {
    char m[80];
    snprintf(m, sizeof m, "U%d %s %s", i + 1, kD[i], kU[i]);
    bmLabel(m);
    bmText(0x1b, kD[i]);
    bmText(0x1c, kU[i]);
    bmLog(m);
    if (!bmSleep(3000))
      return false;
  }
  bmText(0x1b, "");
  bmText(0x1c, "");
  bmHide(0x2c);
  bmHide(0x2d);
  return true;
}
bool bmHud() {
  bmLog("start (v1.9.16): the HUD (82/02): B1..B4 swaps, U the distance's unit");
  g_bmShown = 0x2d;
  bool ok = bmhSwap4() && bmhUnits();
  if (ok) {
    bmLabel("End check 3 s");
    bmSleep(3000);
  }
  drawClear();
  scEmpty();
  bmEnd(kBmHudCells, 12);
  return ok;
}
// the cluster (82/00): other cells with the small picture, then rulers on the cells that may take a picture
bool bmCluster() {
  bmLog("start: the cluster (82/00): K cells 33 29 35 48 50, R rulers on 44 39 33 29 35 48 24");
  char m[220];
  static const u16 kK[5] = {0x21, 0x1d, 0x23, 0x30, 0x32}, kKf[5] = {0x17, 0x17, 0x17, 0x2f, 0x2f};
  for (int k = 0; k < 5; k++) {
    if (!bmGoOn())
      return false;
    u16 c = kK[k], p = (u16)(c + 1);
    snprintf(m, sizeof m, "Kk%d c%u", k + 1, c);
    bmLabel(m);
    u32 sz = bmAsk(c);
    bmHB(kSetVisibility, kKf[k], 1);
    BmRes r = bmInto(c, p, kBmSmall, kBmSmallLen);
    snprintf(m, sizeof m, "Kk%d 82/00 cell %u (frame %u): size %u x %u; the small picture", k + 1, c, kKf[k], sz >> 16, sz & 0xffff);
    bmLogRes(m, r);
    if (!bmSleep(3500))
      return false;
    bmHide(c);
    bmHide(p);
    if (kKf[k] != 0x17)
      bmHB(kSetVisibility, kKf[k], 0);
  }
  // v1.9.15: 24 last (car 2026-12-14: its picture, the band at the top of the middle screen, stayed after it was hidden and covered
  // the others' rulers at the same place); each cell emptied after its step
  static const u16 kR[7] = {0x2c, 0x27, 0x21, 0x1d, 0x23, 0x30, 0x18}, kRf[7] = {0x26, 0x26, 0x17, 0x17, 0x17, 0x2f, 0x17};
  for (int k = 0; k < 7; k++) {
    u16 c = kR[k], p = (u16)(c + 1);
    u32 sz = bmAsk(c), aw = sz >> 16, ah = sz & 0xffff;
    struct {
      u32 w, h;
    } sizes[3] = {{aw, ah}, {221, 158}, {412, 329}};
    bmHB(kSetVisibility, kRf[k], 1);
    for (int s = 0; s < 3; s++) {
      if (!bmGoOn())
        return false;
      u32 w = sizes[s].w, h = sizes[s].h;
      if (!s && (!w || !h || w > 512 || (w == 221 && h == 158) || (w == 412 && h == 329)))
        continue;
      snprintf(m, sizeof m, "Rk c%u %ux%u", c, w, h);
      bmLabel(m);
      u32 len = bmRuler(w, h, 0, 0, aw, ah, g_bmPic, sizeof g_bmPic);
      BmRes r = bmInto(c, p, g_bmPic, len);
      snprintf(m, sizeof m, "Rk 82/00 cell %u (frame %u, size answered %u x %u): ruler %u x %u, %u bytes", c, kRf[k], aw, ah, w, h, len);
      bmLogRes(m, r);
      if (!bmSleep(3500))
        return false;
    }
    bmHide(c);
    bmHide(p);
    bmH(kRemoveAll, c);
    bmH(kRemoveAll, p);
    if (kRf[k] != 0x17)
      bmHB(kSetVisibility, kRf[k], 0);
  }
  return true;
}
// the headlights (the owner 12:26: D, done by him): our polygon guidance (arrow in 31, lanes in 35: not, can, recommended) and the
// bitmap lanes in 44 right of the arrow; the bitmap turned to night colours when CarPlay's night mode comes; then the HUD switched
// off and on by its button: do the pictures stay?
bool bmhLanesShow(int t) {
  char m[160];
  u32 len = bmHlLanes(t, g_bmPic, sizeof g_bmPic);
  BmRes r = bm44(g_bmPic, len);
  snprintf(m, sizeof m, "N cell %u: the bitmap lanes in %s colours", g_bmShown, t ? "night" : "day");
  bmLogRes(m, r);
  return r.r > 0;
}
void bmhPrompt(const char *s, u32 idx) {
  Guide g = bmGuide(0, s, idx);
  g.nl = 3;
  static const short kL[3][3] = {{0, 1000, 0}, {1, 0, 0}, {2, 90, 90}};
  for (u32 n = 0; n < 3; n++) {
    Lane &L = g.lanes[n];
    memset(&L, 0, sizeof L);
    L.status = (u32)kL[n][0];
    L.hl = kL[n][1];
    L.ang[L.na++] = kL[n][2];
  }
  g.type = 2;
  g.angle = 90;
  drawManeuver(g, "300", "m");
}
// waits up to ms for CarPlay's night mode to be want; returns the time it took (~0u: not seen)
u32 bmWaitNight(int want, u32 ms) {
  u32 t0 = nowMs();
  while (nowMs() - t0 < ms) {
    if (g_night == want)
      return nowMs() - t0;
    if (!bmSleep(100))
      return ~0u;
  }
  return ~0u;
}
bool bmLights() {
  char m[200];
  bmLog("start: the headlights (82/02): polygon lanes in 35 and bitmap lanes in 44; lights on, off; the HUD off and on");
  g_bmShown = 0x2d;
  bmhPrompt("N1 lights ON", 60);
  int t = bmT();
  bmhLanesShow(t);
  snprintf(m, sizeof m, "N1 lights on asked (night %d now)", g_night);
  bmLog(m);
  u32 w = bmWaitNight(1, 30000);
  if (g_bmStop)
    return false;
  snprintf(m, sizeof m, "N1 night %s", w == ~0u ? "not seen in 30 s" : "seen");
  if (w != ~0u) {
    u32 t0 = nowMs();
    bmhLanesShow(1);
    snprintf(m, sizeof m, "N1 night seen after %u ms; the bitmap in night colours %u ms later", w, nowMs() - t0);
  }
  bmLog(m);
  bmhPrompt("N2 hold 10 s", 61);
  if (!bmSleep(10000))
    return false;
  bmhPrompt("N3 lights OFF", 62);
  w = bmWaitNight(0, 30000);
  if (g_bmStop)
    return false;
  snprintf(m, sizeof m, "N3 day %s", w == ~0u ? "not seen in 30 s" : "seen");
  if (w != ~0u) {
    u32 t0 = nowMs();
    bmhLanesShow(0);
    snprintf(m, sizeof m, "N3 day seen after %u ms; the bitmap in day colours %u ms later", w, nowMs() - t0);
  }
  bmLog(m);
  bmhPrompt("N4 hold 5 s", 63);
  if (!bmSleep(5000))
    return false;
  bmhPrompt("N5 HUD off then on", 64);
  bmLog("N5 the HUD off and on again by its button (20 s), nothing sent");
  if (!bmSleep(20000))
    return false;
  bmLabel("N6 check");
  bmLog("N6 check: nothing sent since the HUD came back (8 s)");
  if (!bmSleep(8000))
    return false;
  {
    u32 t = nowMs(), off = g_hudOffMs, on = g_hudOnMs;
    char m[200];
    snprintf(m, sizeof m, "N6 the HUD's own signal (82/00 C01): hidden %s %u ms ago, shown %s %u ms ago", off ? "seen" : "not seen",
             off ? t - off : 0, on ? "seen" : "not seen", on ? t - on : 0);
    bmLog(m);
  }
  bmhPrompt("N7 sent again", 65);
  bmhLanesShow(bmT());
  bmLog("N7 everything sent again");
  if (!bmSleep(6000))
    return false;
  return true;
}
const u16 kBmClusterCells[18] = {0x21, 0x22, 0x1d, 0x1e, 0x23, 0x24, 0x30, 0x31, 0x32, 0x33, 0x18, 0x19, 0x2c, 0x2d, 0x27, 0x28, 0x1f, 0x20};
// v2.0 Test: picture swap ("bgswap", row 440; the owner, 2026-12-15 10:32): can a picture go into the HUD's hidden cell without
// emptying it first, or without waiting for the emptying's answer (about 0.3 s a picture, the 12-15 08:05 drive)? Not known: every
// picture so far went after RemoveAll and its answer. Two risks: RemoveAll (type 0) and C05 (type 1) go by different channels, so
// an unwaited RemoveAll may come after the new picture and empty it; without RemoveAll the old picture may show through the new
// one's transparent parts. Each round: both cells get an orange block (the way of today), then the hidden one a white ring with a
// hole and the round's letter in sky blue, by a (no RemoveAll), b (RemoveAll not waited) or c (today's way), shown for 6 s. Seen
// orange in the hole or around the ring: the old picture shows through; nothing: the cell was emptied by the new picture.
// a, b, c twice, about 70 s, parked, no route; film the HUD.
void bgSwapPic(int mode) {  // mode -1: the orange block; 0..2: the ring and a / b / c
  cvSize(kCvW, kCvH, 0, 0);
  const BgRgb org = { 251, 116, 59 }, wht = { 250, 250, 250 }, sky = { 70, 185, 255 };
  if (mode < 0) {
    bgRect(0, 0, (int)kCvW - 1, (int)kCvH - 1, org);
    return;
  }
  for (int y = 0; y < (int)kCvH; y++)
    for (int x = 0; x < 140; x++) {
      int dx = x - 70, dy = y - 44, r2 = dx * dx + dy * dy;
      if (r2 <= 40 * 40 && r2 >= 22 * 22)
        bgPix(x, y, wht, 255);
    }
  bgRect(146, 20, 176, 68, sky);  // the round's mark: a sky-blue bar with a, b, c's number of gaps cut in it
  for (int k = 0; k < mode + 1; k++)
    for (int y = 24 + k * 14; y <= 29 + k * 14; y++)
      for (int x = 146; x <= 176; x++) {
        u8 *t = g_cv + ((u32)y * kCvW + (u32)x) * 4;
        t[0] = t[1] = t[2] = t[3] = 0;
      }
}
int bgSwapPut(u16 cell, int mode, int rm, u32 *bytes) {  // rm: bgUpload's (0 none, 1 not waited, 2 waited)
  bgSwapPic(mode);
  cvShrink();
  u32 len = cvCode(g_bgPic, sizeof g_bgPic);
  *bytes = len;
  return len ? bgUpload(cell, len, rm) : 0;
}
bool bgSwapTest() {
  bmLog("v2.0 Test: picture swap: a no RemoveAll, b RemoveAll not waited, c RemoveAll waited (today), twice; a ring with a hole "
        "over an orange block: orange seen = the old picture shows through");
  for (int round = 0; round < 6; round++) {
    int m = round % 3;
    u32 n = 0, t0 = nowMs();
    int r1 = bgSwapPut(kBgA, -1, 2, &n);
    bmHB(kSetVisibility, kBgB, 0);
    bmHB(kSetVisibility, kBgA, 1);
    int r2 = bgSwapPut(kBgB, -1, 2, &n);
    if (!bmSleep(1500))
      return false;
    u32 t1 = nowMs();
    int r3 = bgSwapPut(kBgB, m, m, &n);  // into the hidden cell, as a picture of the guidance (bgSend)
    u32 up = nowMs() - t1;
    bmHB(kSetVisibility, kBgA, 0);
    bmSwitch(kBgA, kBgB);
    bmHB(kSetVisibility, kBgB, 1);
    char b[200];
    snprintf(b, sizeof b, "v2.0 Test: picture swap: round %d (%c): blocks %d %d, ring %d (%u bytes, %u ms with its emptying), %u ms in all",
             round + 1, 'a' + m, r1, r2, r3, n, up, nowMs() - t0);
    bmLog(b);
    if (!bmSleep(6000))
      return false;
  }
  bmHB(kSetVisibility, kBgA, 0);
  bmHB(kSetVisibility, kBgB, 0);
  bmH(kRemoveAll, kBgA);
  bmH(kRemoveAll, kBgB);
  g_bgShown = 0;
  g_bgKey = 0;
  g_bgDirty = true;
  return true;
}
void *bmThread(void *) {
  g_bmStop = 0;
  g_bmChk = 0;
  g_bmZ = g_bmMode == 1 ? 0 : 1;
  g_bmOn = 1;
  g_probeMs = nowMs();
  Guide g;
  if (!g_hostOf[g_bmZ]) {
    bmLog(g_bmZ ? "no HUD (82/02) in the registry: nothing done" : "no cluster (82/00) in the registry: nothing done");
  } else if (readGuide(g) && g.active) {
    bmLog("a route is active: the test needs none (parked, no route)");
  } else {
    drawClear();
    scEmpty();
    bmHB(kSetVisibility, 0x17, 1);
    if (g_bmMode != 1) {
      // v1.9.15 (car 2026-12-14 13:00): 44/45 are in frame 38 (0x26) and show only while it is shown; v1.9.14 never showed it, so
      // none of its HUD bitmaps was seen (v1.9.13's showed after its step L2 had shown frame 38). Its texts 41-43 emptied first.
      bmText(0x29, "");
      bmText(0x2a, "");
      bmText(0x2b, "");
      bmHB(kSetVisibility, 0x26, 1);
    }
    bool ok;
    if (g_bmMode == 1) {
      ok = bmCluster();
      bmEnd(kBmClusterCells, 18);
    } else if (g_bmMode == 2) {
      ok = bmLights();
      drawClear();
      scEmpty();
      bmEnd(kBmHudCells, 12);
    } else if (g_bmMode == 3) {
      if (g_bgShown)
        bgHide(false);
      ok = bgSwapTest();
    } else
      ok = bmHud();
    drawClear();
    scEmpty();
    bmLog(ok ? "over: the position or the route's guidance drawn again" : "stopped early: cleared, the position or the guidance drawn again");
  }
  g_bmOn = 0;
  g_navMs = 0;  // our own calls are not the BMW navigation's
  g_burstN = 0;
  g_lastType = g_lastIndex = ~0u;
  memset(g_lastNum, 0xff, sizeof g_lastNum);
  memset(g_lastUnit, 0xff, sizeof g_lastUnit);
  memset(g_lastRoad, 0xff, sizeof g_lastRoad);
  g_bmRun = 0;
  g_scAt = 0;
  redrawSoon();
  return 0;
}
bool scriptStep() {
  if (!g_scAt)
    return false;
  if (g_scKind == 6)  // v1.8.02 (v1.8.01: Test: street texts)
    return streetStep();
  if (g_scKind == 7)  // v1.9.09
    return txTestStep();
  if (g_scKind == 8)  // v1.9.12: bmThread runs
    return g_bmRun != 0;
  u32 n;
  const ScStep *tb = scTable(g_scKind, n);
  u32 i = g_scStep;
  if (i && nowMs() - g_scAt < tb[i - 1].ms)
    return true;
  static const char *const kName[6] = {"", "quick", "HUD texts", "cluster lanes", "HUD text shift", "camera warning"};
  g_dbg = 0;
  g_probeMs = nowMs();  // the answers to the log
  if (!g_hostOf[0] && !g_hostOf[1]) {
    logf1("CarPlayMenu: HUD: v1.7.10 test %u: no HUDTerminal in the registry, nothing drawn", g_scKind);
    g_scAt = 0;
    return false;
  }
  if (i >= n || tb[i].act == kScEnd) {
    drawClear();
    scEmpty();
    g_lastType = g_lastIndex = ~0u;
    memset(g_lastNum, 0xff, sizeof g_lastNum);
    memset(g_lastUnit, 0xff, sizeof g_lastUnit);
    memset(g_lastRoad, 0xff, sizeof g_lastRoad);
    char m[160];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.10 test %s: over, the terminals cleared, the guidance drawn again if a route runs",
             kName[g_scKind < 6 ? g_scKind : 0]);
    logT(m);
    g_scAt = 0;
    redrawSoon();
    return false;
  }
  if (g_scKind == 5) {  // v1.7.13: the number once a case, after its guidance (or before a step that draws none)
    bool first = !i || tb[i - 1].label != tb[i].label;
    if (first && !camDraws(tb[i].act))
      scMark2(tb[i].label);
    camDo(tb[i]);
    if (first && camDraws(tb[i].act))
      scMark2(tb[i].label);
  } else
    scDo(tb[i]);
  if (g_scKind == 4 && tb[i].act != kScClear && !scDraws(tb[i].act))  // v1.7.12: the number after every step
    scMark(tb[i].label);
  char m[160];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.7.10 test %s: step %u (number %u), action %u, %u ms", kName[g_scKind < 6 ? g_scKind : 0], i,
           tb[i].label, tb[i].act, tb[i].ms);
  logT(m);
  g_scStep = i + 1;
  u32 t = nowMs();
  g_scAt = t ? t : 1;
  return true;
}
void runCmds() {
  int fd = open(kCmd, 0);
  if (fd < 0)
    return;
  static char b[8192];
  long n = read(fd, b, sizeof b - 1);
  close(fd);
  unlink(kCmd);
  if (n <= 0)
    return;
  b[n] = 0;
  g_dbg = 0;  // log this batch and the cluster's answers, even after the first 600 lines and without debug_log
  u32 pt = nowMs();
  g_probeMs = pt ? pt : 1;
  u32 ran = 0;
  u8 inst = 0;    // "@2": the following calls go to 82/02
  u32 tx = g_tx;  // 1.5.2: "tx 0" / "tx 4": the following calls go with that transmission type (else the one in use)
  for (char *l = b; *l;) {
    char *e = l;
    while (*e && *e != '\n')
      e++;
    char sv = *e;
    *e = 0;
    if (lineIs(l, "pxtest")) {  // v1.6.02: the scenes on both terminals, from the first (pxTestStep)
      g_pxScene = 0;
      g_pxTestAt = 1;
      ran++;
    } else if (lineIs(l, "masktest")) {  // v1.7.03 (clusterTestStep, g_ctMode 1)
      g_ctMode = 1;
      g_ctStep = 0;
      g_ctAt = 1;
      ran++;
    } else if (lineIs(l, "clustertest")) {  // v1.7.02, v1.7.03 (clusterTestStep)
      g_ctMode = 0;
      g_ctStep = 0;
      g_ctAt = 1;
      ran++;
    } else if (lineIs(l, "staletest") || lineIs(l, "abtest") || lineIs(l, "lanegallery") || lineIs(l, "shifttest") ||
               lineIs(l, "camtest") || lineIs(l, "septest")) {  // v1.7.10 (scriptStep), v1.9.06 septest (v1.8.02: v1802test)
      g_scKind = lineIs(l, "septest") ? 6 : l[0] == 'c' ? 5 : l[1] == 'h' ? 4 : l[0] == 's' ? 1 : l[0] == 'a' ? 2 : 3;
      g_scStep = 0;
      g_scAt = 1;
      ran++;
    } else if (lineIs(l, "demotest")) {  // v2.0 Test: sample screens (demoGuide)
      Guide g;
      if (g_demoAt)
        ;
      else if (readGuide(g) && g.active)
        logT("CarPlayMenu: HUD: v2.0 Test: sample screens: a route is active: the test needs none (parked, no route)");
      else {
        u32 t = nowMs();
        g_demoAt = t ? t : 1;
        logT("CarPlayMenu: HUD: v2.0 Test: sample screens: 0 s no route, 15 s a song, 25 s departure, 37 s far, 49 s near, 61 s "
             "now, 73 s roundabout, 85 s destination ahead, 88 s the route's end, over at 120 s");
      }
      ran++;
    } else if (lineIs(l, "bmtest") || lineIs(l, "bmtestk") || lineIs(l, "bmtestn") || lineIs(l, "bgswap")) {  // v1.9.12 (bmThread);
      if (!g_bmRun) {  // v1.9.14: k the cluster, n the headlights; v2.0: bgswap the picture swap (bgSwapTest)
        g_bmMode = lineIs(l, "bmtestk") ? 1 : lineIs(l, "bmtestn") ? 2 : lineIs(l, "bgswap") ? 3 : 0;
        g_bmRun = 1;
        g_scKind = 8;
        g_scAt = 1;
        int t;
        if (pthread_create(&t, 0, bmThread, 0) != 0) {
          g_bmRun = 0;
          g_scAt = 0;
          logT("CarPlayMenu: HUD: v1.9.14 bitmap test: no thread");
        }
      }
      ran++;
    } else if (lineIs(l, "txtest")) {  // v1.9.09 (txTestStep)
      g_scKind = 7;
      g_txtStep = 0;
      g_scAt = 1;
      ran++;
    } else if (lineIs(l, "probetest")) {  // v1.7.09 (probeTestStep)
      g_pbStep = 0;
      g_pbAt = 1;
      ran++;
    } else if (lineIs(l, "lanerowtest")) {  // v1.7.08 (lanerowTestStep)
      g_lrStep = 0;
      g_lrAt = 1;
      ran++;
    } else if (lineIs(l, "aligntest")) {  // v1.7.04, v1.7.05 (alignTestStep; v1.7.01's "lanetest" gone)
      g_alStep = 0;
      g_alAt = 1;
      ran++;
    } else if (lineIs(l, "barrange")) {  // v1.6.07 (barRangeStep)
      g_rtStep = 0;
      g_rtAt = 1;
      ran++;
    } else if (lineIs(l, "bartest")) {  // v1.6.03: the distance bar, both terminals (barTestStep)
      g_barTestStep = 0;
      g_barTestAt = 1;
      ran++;
    } else if (lineIs(l, "map1") || lineIs(l, "map2") || lineIs(l, "colors") || cmdIs(l, "clear")) {  // v1.1, v1.2
      if (!g_hostOf[inst ? 1 : 0])
        logf1("CarPlayMenu: HUD: test channel: no HUDTerminal 82/%02x in the registry, %u skipped", inst, 0);
      else if (l[0] == 'c' && l[1] == 'l')
        testClear(inst, l + 5);
      else if (l[0] == 'c')
        testColors(inst);
      else if (l[3] == '1')
        testMap1(inst);
      else
        testMap2(inst);
      ran++;
    } else if (*l == '@') {
      inst = (u8)(l[1] == '2' ? 2 : 0);
      if (!g_hostOf[inst ? 1 : 0])
        logf1("CarPlayMenu: HUD: test channel: no HUDTerminal 82/%02x in the registry, its calls are skipped", inst);
    } else if (l[0] == 't' && l[1] == 'x') {
      char *q = l + 2;
      while (*q == ' ')
        q++;
      if ((*q == '0' || *q == '4') && (!q[1] || q[1] == ' ' || q[1] == '\r')) {
        tx = (u32)(*q - '0');
        if (tx != g_tx) {
          u32 t = nowMs();
          g_txAside = t ? t : 1;
        }
        logf1("CarPlayMenu: HUD: test channel: transmission type %u for the calls below", tx);
      } else if (g_log)
        g_log("CarPlayMenu: HUD: test channel: \"tx\" takes 0 or 4, line skipped");
    } else if (*l && *l != '#') {
      u32 fkt = 0;
      char *q = l;
      while (hexv(*q) >= 0)
        fkt = fkt << 4 | (u32)hexv(*q++);
      u8 d[128];
      u32 k = 0;
      int hi = -1;
      for (; *q && k < sizeof d; q++) {
        int v = hexv(*q);
        if (v < 0)
          continue;
        if (hi < 0)
          hi = v;
        else {
          d[k++] = (u8)(hi << 4 | v);
          hi = -1;
        }
      }
      u16 host = g_hostOf[inst ? 1 : 0];  // exactly the terminal asked for, no copies
      if (fkt && host) {
        noteSent((u16)fkt, d, k);
        dbgLine(inst ? "out 82/02" : "out ", (u16)fkt, kOpStartResultAck, d, k);
        send(host, kFBlock, inst, (u16)fkt, kOpStartResultAck, d, k, tx);
        usleep(20000);
        ran++;
      }
    }
    *e = sv;
    l = sv ? e + 1 : e;
  }
  logf1("CarPlayMenu: HUD: test channel ran %u calls", ran);
}

// The installer's choice (carplaymenu/cluster: most / kombi / both). "kombi": librghook-kombi.so sends the directions to the Ethernet
// KOMBI and nothing is drawn here, even on a car that also has a MOST HUDTerminal; "most", "both" or no file: drawn here as before.
bool kombiOnly() {
  int fd = open("/var/opt/hmi/data/rw/carplaymenu/cluster", 0);
  if (fd < 0)
    return false;
  char b[8] = { 0 };
  long n = read(fd, b, sizeof b - 1);
  close(fd);
  (void)n;
  return b[0] == 'k';
}

// ---- set-up: terminals, handles, picture size -----------------------------------------------------------------------------------
// The handle map per terminal, kept for the next start and for the sender in mm-ipod (it starts long after the navigation's set-up):
// hud_handles (82/00), hud_handles_2 (82/02), "frame street distance unit pictureA pictureB bar" (hudhandles.h format / parse).
const char *handlesFile(int slot) {
  return slot ? HUD_SWITCHES "hud_handles_2" : HUD_SWITCHES "hud_handles";  // the settings folder (a test's own with HUD_SWITCHES)
}
void saveMap(int slot, const hudh::Map &m) {
  char t[64];
  u32 n = hudh::format(m, t, sizeof t);
  if (!n)
    return;
  int fd = open(handlesFile(slot), 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
  if (fd < 0)
    return;
  write(fd, t, n);
  close(fd);
}
bool loadMap(int slot, hudh::Map &m) {
  int fd = open(handlesFile(slot), 0);
  if (fd < 0)
    return false;
  char t[64];
  long n = read(fd, t, sizeof t - 1);
  close(fd);
  if (n <= 0)
    return false;
  t[n] = 0;
  return hudh::parse(t, m);
}
void logMap(const char *head, const hudh::Map &m, const char *why) {
  char t[200];
  snprintf(t, sizeof t, "CarPlayMenu: HUD: %s: panel %u street %u distance %u unit %u picture %u/%u bar %u (%s)", head,
           (u32)m.frame, (u32)m.street, (u32)m.dist, (u32)m.unit, (u32)m.bufA, (u32)m.bufB, (u32)m.bar, why);
  if (g_log)
    logT(t);
}
// hud_text_handles (ghackt, issue #9): "<street> <distance> <unit>" (decimal or 0x hex; 0 = that text not drawn) for a cluster whose
// texts the set-up did not give (the F25 X3: 0x0c 0x12 0x0f, verified by its owner)
// On a 6WB every guidance instance is 0x17 or above: handles below that are a 6WA cluster's (issue #10, 1.2.11: a BMW F36 with a 6WB
// tried issue #9's F25 workaround "0x0c 0x12 0x0f", which moved the texts where the 6WB has nothing). Not taken there, and logged.
void textOverride() {
  u32 th[3];
  if (readNums("hud_text_handles", th, 3) == 3 && th[0] < 0x100 && th[1] < 0x100 && th[2] < 0x100) {
    for (int i = 0; i < 3; i++)
      if (g_6wb && th[i] && th[i] < 0x17) {
        logf1("CarPlayMenu: HUD: hud_text_handles %u %u %u ignored: 6WA instances on a 6WB (texts on 0x1a 0x1b 0x1c; delete it)", th[0],
              th[1], th[2]);
        return;
      }
    hStreet = (u16)th[0];
    hDist = (u16)th[1];
    hUnit = (u16)th[2];
    logf1("CarPlayMenu: HUD: texts on street %u, distance %u, unit %u (switch hud_text_handles)", hStreet, hDist, hUnit);
  }
}
bool g_measureDue = true;  // the picture buffer's size is to be asked (at start, and after the handles changed)
void drawClear();
// the terminal drawn on gets these handles; what is on show is cleared first (on the old ones) and drawn again on the new ones
void useMap(const hudh::Map &m, const char *why) {
  if (g_shown)
    drawClear();
  hFrame = m.frame;
  hStreet = m.street;
  hDist = m.dist;
  hUnit = m.unit;
  hBufA = m.bufA;
  hBufB = m.bufB;
  hBar = m.bar;
  g_visible = hBufB;  // drawClear's rule: buffer B is the one shown when nothing is drawn
  g_mapKnown = true;
  g_measureDue = true;
  char head[40];
  snprintf(head, sizeof head, "handles on 82/%02x", g_inst);
  logMap(head, m, why);
  textOverride();
}
// the other terminal's map: its copies use it, and (unless hud_inst decided) the copies start
void useMirrorMap(const hudh::Map &m, const char *why) {
  g_mmap = m;
  g_mmapKnown = true;
  char head[48];
  snprintf(head, sizeof head, "handles on 82/%02x (copies)", instOf(1 - slotOf(g_inst)));
  logMap(head, m, why);
  if (!g_mirrorFixed && !g_mirror) {
    g_mirror = 1;
    logf1("CarPlayMenu: HUD: copies to HUDTerminal 82/%02x (the navigation set it up; hud_inst \"%u\" stops them)",
          instOf(1 - slotOf(g_inst)), g_inst);
  }
}
// a set-up the DSI thread completed (g_learnt): kept, and used
void takeLearnt() {
  int me = slotOf(g_inst);
  for (int sl = 0; sl < 2; sl++) {
    int v = g_learnt[sl];
    if (!v)
      continue;
    g_learnt[sl] = 0;
    hudh::Map m = g_learntMap[sl];
    if (fixedHandles()) {  // v1.6.03: seen, not followed, not kept
      logMap("the navigation's set-up seen, not followed (fixed 6WB handles)", m, "v1.6.03");
      continue;
    }
    saveMap(sl, m);
    const char *why = v == 2 ? "from the navigation's set-up, frames 11-13, untried" : "from the navigation's set-up";
    if (sl == me)
      useMap(m, why);
    else
      useMirrorMap(m, why);
  }
}

// 1.3.8 (ghackt/Carplay-advanced-installer issue #2, BMW F10 6WB with windscreen HUD, HUD-only): on a 6WB both HUDTerminals were
// on the cluster (82/00 and 82/02 at 0102) and nothing went to 82/02, the probable windscreen HUD (F-series clusters render its
// picture), because the copies only started from the navigation's set-up, which a HUD-only install starts too late to see. On a
// 6WB with 82/02 in the registry the copies now start with the same 6WB handles (82/02's own set-up, once seen, replaces them).
// Not on a 6WA or a MINI (there 82/02 is the kombi terminal); hud_inst decides instead ("0": no copies).
void mirror6wb() {
  int sl = slotOf(g_inst);
  if (g_mirrorFixed || g_mirror || sl < 0 || !g_hostOf[1 - sl])
    return;
  g_mirror = 1;
  if (g_mmapKnown)
    logf1("CarPlayMenu: HUD: 6WB: copies to HUDTerminal 82/%02x at device %04x with its set-up's handles (hud_inst \"%u\" stops them)",
          instOf(1 - sl), g_hostOf[1 - sl], g_inst);
  else
    logf1("CarPlayMenu: HUD: 6WB: copies to HUDTerminal 82/%02x at device %04x with the same 6WB handles (hud_inst \"%u\" stops them)",
          instOf(1 - sl), g_hostOf[1 - sl], g_inst);
}
int g_boxMode6wa = -1;   // the box before use6wb, for use6wa (1.4.9)
bool g_layoutSwitch;     // hud_layout decided: no plane check
bool g_planeChecked, g_fell6wa;
void use6wb(const char *why) {
  if (!g_6wb)
    g_boxMode6wa = g_boxMode;
  g_6wb = true;
  g_boxMode = kBox6wa;  // the plane has its own mapping (polygon)
  if (g_car == kCarAuto && !g_auto6wb && !g_autoLearn) {  // v1.9.06
    g_auto6wb = true;
    if (g_log)
      logT("CarPlayMenu: HUD: v1.9.06 car type Other (automatic) on a 6WB: as the menu's BMW 6WB cluster");
  }
  if (fixedHandles()) {  // v1.6.03: the 6WB handles whatever was kept or learnt
    if (g_shown)
      drawClear();
    hFrame = 0x17;
    hStreet = 0x1a;
    hDist = 0x1b;
    hUnit = 0x1c;
    hBufA = 0x1f;
    hBufB = 0x20;
    hBar = 0x35;
    g_visible = hBufB;
    g_mmapKnown = false;  // the copies: the same handles (g_mapKnown stays as it is: a plane check can still fall to the 6WA)
    g_measureDue = true;
    textOverride();
  } else if (!g_mapKnown) {
    hFrame = 0x17;
    hStreet = 0x1a;
    hDist = 0x1b;
    hUnit = 0x1c;
    hBufA = 0x1f;
    hBufB = 0x20;
    g_visible = hBufB;
    textOverride();
  }
  if (g_log) {
    char m[160];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: cluster layout 6WB (%s): texts ISO-8859-15, outlines%s", why,
             fixedHandles() ? "; fixed handles (v1.6.03): panel 23 street 26 distance 27 unit 28 picture 31/32 bar 53, both terminals"
             : g_mapKnown   ? ", the set-up's handles"
                            : "; area 0x17, texts 0x1a-0x1c, picture 0x1f/0x20");
    logT(m);
  }
  mirror6wb();
}
// ImageGetSize (C04, it only reads) for the 6WB plane 0x1F and the 6WA picture 5, in the 6WB form [handle][01] and the F54 form
// [handle], each with transmission type 0 and 4 (1.3.2: nbt-android-auto asked a 6WB's sizes with 4, the BMW navigation's own)
void askSizes() {
  const u8 p1[] = { 0, 0x1f, 1 }, p2[] = { 0, 5, 1 }, p3[] = { 0, 0x1f }, p4[] = { 0, 5 };
  for (u32 tx = 0; tx <= 4; tx += 4) {
    call(0xC04, p1, 3, false, tx);
    call(0xC04, p2, 3, false, tx);
    call(0xC04, p3, 2, false, tx);
    call(0xC04, p4, 2, false, tx);
  }
}
// Which layout the cluster has: ImageGetSize for 0x1F and 5 (askSizes). Only the instances the navigation created have a size (the
// F54 answers 0 x 0 for the others, measured 2026-11-13). 0x1F alone with a size = 6WB; 1.3.8: 0x1F with the plane's 221 x 158 =
// 6WB even when 5 answers too (a BMW F10 6WB answered 5 with 126 x 126 and was drawn on the 6WA handles, unseen; issue #2). The switch file hud_layout ("6wa" or "6wb")
// decides instead. No size at all: the 6WA profile as a guess (g_layoutGuess), asked again later (layoutRetry) and given up for the
// 6WB layout when the cluster refuses the picture calls on the 6WA handles (refusedSwitch).
void detectLayout() {
  int fd = open("/var/opt/hmi/data/rw/carplaymenu/hud_layout", 0);
  if (fd >= 0) {
    char b[8] = { 0 };
    long n = read(fd, b, sizeof b - 1);
    close(fd);
    (void)n;
    if (b[0] == '6' && (b[2] == 'b' || b[2] == 'B')) {
      g_layoutSwitch = true;
      use6wb("switch file hud_layout");
      return;
    }
    if (b[0] == '6') {
      g_layoutSwitch = true;
      if (g_log)
        logT("CarPlayMenu: HUD: cluster layout 6WA (switch file hud_layout)");
      return;
    }
  }
  if (fd < 0 && (g_car == kCar6wb || g_car == kCar6wbHud)) {  // the menu's car type (1.4.0)
    use6wb("car type BMW 6WB cluster");
    return;
  }
  if (fd < 0 && (g_car == kCar6wa || carMini())) {
    if (g_log)
      logT(g_car == kCarMiniHud ? "CarPlayMenu: HUD: cluster layout 6WA (car type MINI + HUD)"
           : g_car == kCarMini  ? "CarPlayMenu: HUD: cluster layout 6WA (car type MINI)"
                                : "CarPlayMenu: HUD: cluster layout 6WA (car type BMW 6WA cluster)");
    return;
  }
  askSizes();
  for (int i = 0; i < 30 && !(g_size1f && g_size5); i++)
    usleep(50000);
  logf1("CarPlayMenu: HUD: layout probe: ImageGetSize gave a size for 0x1f %u, for 5 %u", g_size1f, g_size5);
  if (g_size1f)
    logf1("CarPlayMenu: HUD: layout probe: 0x1f is %u x %u", g_w1f, g_h1f);
  if (g_plane1f)
    use6wb(g_size5 ? "ImageGetSize: 0x1f is the 221 x 158 plane, 5 answered too" : "ImageGetSize: 0x1f is the 221 x 158 plane");
  else if (g_size1f && !g_size5)
    use6wb("ImageGetSize");
  else if (g_size5) {
    if (g_log)
      logT("CarPlayMenu: HUD: cluster layout 6WA");
  } else {
    g_layoutGuess = !g_mapKnown;
    if (g_log)
      logT(g_mapKnown ? "CarPlayMenu: HUD: cluster layout not answered: the set-up's handles"
                       : "CarPlayMenu: HUD: cluster layout not answered: the 6WA profile for now (asked again; a 6WB if the cluster "
                         "refuses the 6WA handles)");
  }
}
// The size question unanswered: asked again every 10 s, 6 times (instances the navigation creates later, or a cluster slow to answer
// when the session starts). A later size for 0x1F alone switches to the 6WB layout. true = switched (the picture is drawn again).
u32 g_reprobeMs, g_reprobes;
bool layoutRetry(u32 now) {
  if (!g_layoutGuess || g_6wb || g_mapKnown)
    return false;
  if (g_plane1f || (g_size1f && !g_size5)) {
    g_layoutGuess = 0;
    use6wb("ImageGetSize, asked again");
    return true;
  }
  if (g_size5) {
    g_layoutGuess = 0;
    if (g_log)
      logT("CarPlayMenu: HUD: cluster layout 6WA (ImageGetSize, asked again)");
    return false;
  }
  if (g_reprobes >= 6 || (g_reprobeMs && now - g_reprobeMs < 10000))
    return false;
  if (!g_reprobeMs) {  // the first time: 10 s from now
    g_reprobeMs = now ? now : 1;
    return false;
  }
  g_reprobeMs = now ? now : 1;
  g_reprobes++;
  askSizes();
  return false;
}
// The 6WA profile guessed and the cluster refusing the picture calls on its handles while taking none: they are no instances
// there, so it is taken for a 6WB (1.3.2; a BMW 6WB that answered no size stayed dark with the 6WA handles, 2026-11-15). Once.
bool refusedSwitch() {
  if (!g_layoutGuess || g_6wb || g_mapKnown || g_picTaken || g_picRefused < 3 || txSuspect())
    return false;
  g_layoutGuess = 0;
  logf1("CarPlayMenu: HUD: the cluster refused %u picture calls on the 6WA handles and took none: the 6WB layout", g_picRefused);
  use6wb("the 6WA handles were refused");
  g_picRefused = g_picTaken = 0;
  return true;
}
// The picture box from the buffer's own size (ghackt's rule, issues #9 and #12): a buffer smaller than the 6WA box gets a square of
// 25/36 of its shorter side (at most 100), centred across, two thirds down the room left. 120 x 72 gives (35,15)-(85,65), the F54's
// MINI box, drawn as before; a buffer that holds the 6WA box gets the 6WA box. 0 x 0 is what the F54 answers for a handle that is
// no instance (2026-11-13): nothing changes (ghackt took it for the MINI box on the F25 X3, untried there).
// The divisions are by constants (no division helper on QNX).
void fitBox(u32 w, u32 h) {
  char m[160];
  g_fitW = w;  // v1.9.10 (miniHud)
  g_fitH = h;
  if (!w && !h) {  // not (yet) an instance: asked again after the navigation's set-up; on an F25 X3 without it, hud_box mini
    if (g_log)
      logT("CarPlayMenu: HUD: the picture buffer is 0 x 0 (not created, or not a picture here): the box stays");
    return;
  }
  if (w < 24 || h < 24 || w > 1023 || h > 1023) {
    logf1("CarPlayMenu: HUD: picture buffer %u x %u: not used, the box stays", w, h);
    return;
  }
  if (w >= 170 && h >= 120) {
    logf1("CarPlayMenu: HUD: picture buffer %u x %u holds the 6WA box", w, h);
    g_boxMode = kBox6wa;
    return;
  }
  u32 sd = (w < h ? w : h) * 25 / 36;
  if (sd > 100)
    sd = 100;
  int x = (int)((w - sd) / 2), y = (int)((h - sd + 1) * 2 / 3);
  if (x == 35 && y == 15 && sd == 50)
    g_boxMode = kBoxMini;
  else {
    Box b = { x, y, x + (int)sd, y + (int)sd };
    g_box = b;
    g_boxMode = kBoxFit;
  }
  snprintf(m, sizeof m, "fitted to the picture buffer, %u x %u", w, h);
  logBox(m);
}
// 1.4.9 (issue #13, F30 6WB): the 6WB layout only assumed (the menu's car type, the profile, the navigation's drawing), not set by
// hud_layout. Not every BMW 6WB cluster has the 221 x 158 plane on the profile's 0x1f/0x20: an F30 6WB drew on a 126 x 77 picture
// buffer in the 6WA layout (box 35 15 85 65 and its bar 21/22 hidden, PR #13). So:
//   * the picture buffer answers a real size that is not the plane: that buffer is a picture of its own size;
//   * or, with the profile's handles, the cluster refuses 3 picture calls on the plane and takes none: there is no plane there;
// then the 6WA layout is used (once; texts, no outlines, the box fitted to the picture's size: the set-up's buffer, else picture 5),
// with the copies as they were. A 6WB answering 221 x 158 (issue #2's F10), or not answering at all, is not touched.
void redrawSoon();
bool askSize(u16 h) {  // ImageGetSize on handle h in both forms, 2 s: g_askOk with g_askW x g_askHt
  g_askH = h;
  g_askOk = 0;
  g_askErr = 0;
  const u8 f1[] = { (u8)(h >> 8), (u8)h }, f2[] = { (u8)(h >> 8), (u8)h, 1 };
  call(0xC04, f1, 2);
  call(0xC04, f2, 3);
  for (int i = 0; i < 40 && !g_askOk && g_askErr < 2; i++)
    usleep(50000);
  return g_askOk;
}
void use6wa(const char *why, u32 w, u32 h) {
  if (g_shown)
    drawClear();
  g_6wb = false;
  g_auto6wb = false;  // v1.9.06: learning again
  g_fell6wa = true;
  g_planeChecked = true;
  g_boxMode = g_boxMode6wa >= 0 ? g_boxMode6wa : kBox6wa;
  if (!g_mapKnown) {  // the 6WA profile
    hFrame = 1;
    hStreet = 2;
    hDist = 3;
    hUnit = 4;
    hBufA = 5;
    hBufB = 6;
    g_visible = hBufB;
    textOverride();
  }
  g_picTaken = g_picRefused = 0;
  char m[200];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: cluster layout 6WA after all (%s): picture %u/%u, texts %u/%u/%u", why, hBufA, hBufB,
           hStreet, hDist, hUnit);
  if (g_log)
    logT(m);
  if (w && h && !g_boxFixed)
    fitBox(w, h);
  redrawSoon();
}
// after the picture buffer's size (measureBox): a real size other than the plane's
void planeCheck() {
  if (!g_6wb || g_layoutSwitch || g_planeChecked)
    return;
  g_planeChecked = true;
  if (!g_askOk)
    return;  // no answer: as before
  u32 w = g_askW, h = g_askHt;
  if (w == 221 && h == 158)
    return;  // the plane
  char m[160];
  if (g_mapKnown) {  // the set-up's picture buffer: 0 x 0 = not created yet (as before); a real size = a picture of that size
    if (!w || !h)
      return;
    snprintf(m, sizeof m, "the set-up's picture %u is %u x %u, not the 221 x 158 plane", hBufA, w, h);
    use6wa(m, w, h);
    return;
  }
  // the profile's 0x1f: 0 x 0 (no such picture here) or another size; only with a real picture 5 (the 6WA one) to go to
  u32 w0 = w, h0 = h;
  if (!(askSize(5) && g_askW && g_askHt)) {
    logf1("CarPlayMenu: HUD: 0x1f is %u x %u, not the 221 x 158 plane, and picture 5 has no size: the 6WB layout stays", w0, h0);
    return;
  }
  snprintf(m, sizeof m, "0x1f is %u x %u, not the 221 x 158 plane; picture 5 is %u x %u", w0, h0, g_askW, g_askHt);
  use6wa(m, g_askW, g_askHt);
}
// the worker's check: the plane's picture calls refused, none taken (the profile's handles only). true = switched
bool planeRefused() {
  if (!g_6wb || g_layoutSwitch || g_fell6wa || g_mapKnown || !g_firstDone || g_picTaken || g_picRefused < 3 || txSuspect())
    return false;  // judged on the first picture's answers (3 s after it), as its summary line; refusals with code 41: txRule first
  u32 r = g_picRefused;
  bool five = askSize(5) && g_askW && g_askHt;
  char m[160];
  if (five)
    snprintf(m, sizeof m, "the cluster refused %u picture calls on the plane 0x1f/0x20 and took none; picture 5 is %u x %u", r, g_askW,
             g_askHt);
  else
    snprintf(m, sizeof m, "the cluster refused %u picture calls on the plane 0x1f/0x20 and took none", r);
  use6wa(m, five ? g_askW : 0, five ? g_askHt : 0);
  return true;
}
// ---- 1.5.2 (issue #41): the transmission type (g_tx, above) ----
// the other type from now: the counts start again for it, and the next picture gets its own summary line
void txSwitch(const char *why) {
  u32 from = g_tx;
  g_tx = from ? 0 : 4;
  g_txSwitches++;
  g_tx41 = g_txTaken = g_txOther = g_echoes = 0;
  g_txSaved = false;
  g_picTaken = g_picRefused = 0;
  g_firstDone = false;
  g_firstMs = 0;
  char m[260];
  snprintf(m, sizeof m,
           "CarPlayMenu: HUD: transmission type %u instead of %u on HUDTerminal 82/%02x (%s; the switch hud_tx %u keeps %u)", g_tx,
           from, g_inst, why, from, from);
  if (g_log)
    g_log(m);
}
// the worker's check: 3 calls of ours refused with code 41 and none taken with the type in use -> the other one. true = switched
bool g_boxAnswered;  // measureBox had an answer this session
bool txRule() {
  if (!txAuto() || g_txTaken || g_tx41 < 3)
    return false;
  char why[120];
  snprintf(why, sizeof why, "it refused %u calls with code 41, not available, and took none", g_tx41);
  txSwitch(why);
  if (!g_boxAnswered)
    g_measureDue = true;  // the size question again, with the new type
  return true;
}
// 1.5.3 (issue #45, see g_tx): the worker's check after the first picture's summary: with 0, not one answer from the terminal drawn
// on (taken or refused, any code) while at least kSilentEchoes of our calls were seen going out -> 4, once (never from 4, never a
// second switch). true = switched.
const u32 kSilentEchoes = 4;
bool txSilence() {
  if (!txAuto() || g_tx != 0 || g_txSwitches || !g_firstDone || g_txTaken || g_tx41 || g_txOther || g_picTaken || g_picRefused ||
      g_heard0)
    return false;
  if (g_echoes < kSilentEchoes)
    return false;
  char why[140];
  snprintf(why, sizeof why, "it answered none of our calls, %u of which were seen going out on MOST", g_echoes);
  txSwitch(why);
  if (!g_boxAnswered)
    g_measureDue = true;  // the size question again, with the new type
  return true;
}
// the worker's step: a type that the terminal took is kept for the next start (4), or the kept 4 removed (0). Once per type.
void txKeep() {
  if (g_txFixed || !g_txTaken || g_txSaved)
    return;
  g_txSaved = true;
  if (g_tx == 4 && g_txKept != 4) {
    int fd = open(kTxFound, 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
    if (fd >= 0) {
      write(fd, "4\n", 2);
      close(fd);
      g_txKept = 4;
    }
    if (g_log)
      g_log(fd >= 0 ? "CarPlayMenu: HUD: the terminal takes transmission type 4: kept in hud_tx_found for the next start"
                    : "CarPlayMenu: HUD: the terminal takes transmission type 4 (hud_tx_found not written)");
  } else if (g_tx == 0 && g_txKept == 4) {
    unlink(kTxFound);
    g_txKept = 0;
    if (g_log)
      g_log("CarPlayMenu: HUD: the terminal takes transmission type 0: hud_tx_found removed");
  }
}
// ImageGetSize on the picture buffer with transmission type tx, in both forms, ticks x 50 ms for an answer (or two refusals)
void askBox(u32 tx, int ticks) {
  g_askH = hBufA;
  g_askOk = 0;
  g_askErr = 0;
  g_askErr41 = 0;
  g_askTx = 0;
  const u8 f1[] = { (u8)(hBufA >> 8), (u8)hBufA }, f2[] = { (u8)(hBufA >> 8), (u8)hBufA, 1 };
  call(0xC04, f1, 2, false, tx);
  call(0xC04, f2, 3, false, tx);
  for (int i = 0; i < ticks && !g_askOk && g_askErr < 2; i++)
    usleep(50000);
}
// ImageGetSize on the picture buffer, in the F54's form [handle] and the 6WB's [handle][01] (a cluster refuses the form it does not
// take); 2 s for an answer. A switch's box and the 6WB plane stay as they are.
// 1.5.2 (issue #41): refused with code 41 and no answer, automatic: asked again with the other transmission type (3 s, in case the
// answers to 4 come late). An answer there, or anything but code 41 again (the reporter's build had no answer with 4 and still
// drew with it), switches to that type; code 41 again keeps the type in use.
// v3.0 (issues #25 / #27, a 6WA's HUD): the arrow cell's size asked before a route was refused, the 6WA box stayed and the arrows were
// cut at the cell's 126 x 77. On a 6WA the last size answered is kept (hud_box_seen) and used when there is no answer, and the question
// is asked again every 10 s, 30 times at most
u32 g_boxRetryAt, g_boxTries;
void boxKeep(u32 w, u32 h) {
  u32 v[2] = { 0, 0 };
  if (w < 24 || h < 24 || w > 1023 || h > 1023 || (readNums("hud_box_seen", v, 2) == 2 && v[0] == w && v[1] == h))
    return;
  char t[24];
  int n = snprintf(t, sizeof t, "%u %u", w, h);
  int fd = open(HUD_SWITCHES "hud_box_seen", 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
  if (fd >= 0) {
    write(fd, t, (unsigned long)n);
    close(fd);
  }
}
void boxMissed() {
  if (g_car != kCar6wa || g_6wb || g_boxFixed)
    return;
  if (g_boxTries < 30) {
    g_boxTries++;
    g_boxRetryAt = (nowMs() + 10000u) | 1u;
  }
  u32 v[2];
  if (!g_boxAnswered && readNums("hud_box_seen", v, 2) == 2) {
    logf1("CarPlayMenu: HUD: v3.0: the size answered before is used: %u x %u", v[0], v[1]);
    fitBox(v[0], v[1]);
  }
}
void measureBox() {
  g_measureDue = false;
  askBox(g_tx, 40);
  if (g_tx == 0 && (g_askOk || g_askErr))
    g_heard0 = true;
  if (!g_askOk && g_askErr41 && txAuto()) {
    u32 other = g_tx ? 0 : 4;
    logf1("CarPlayMenu: HUD: the picture buffer %u's size was refused with code 41 (not available) with transmission type %u: "
          "asked with %u",
          hBufA, g_tx, other);
    askBox(other, 60);
    if (g_askOk && g_askTx && g_askTx != other)
      g_askOk = 0;  // an answer that says it is for the other type (a late one): not this one's
    if (g_askOk)
      txSwitch("the picture buffer's size was refused with code 41 and answered with the other type");
    else if (g_askErr41)
      logf1("CarPlayMenu: HUD: refused with code 41 with transmission type %u too: type %u stays", other, g_tx);
    else
      txSwitch(g_askErr ? "the picture buffer's size was refused with code 41, and with the other type with another code"
                        : "the picture buffer's size was refused with code 41, and the other type had no answer (the picture's "
                          "answers decide)");
  }
  if (!g_askOk) {
    logf1(g_askErr ? "CarPlayMenu: HUD: the picture buffer %u's size was refused: the box stays (hud_box sets one)"
                   : "CarPlayMenu: HUD: no answer for the picture buffer %u's size: the box stays (hud_box sets one)",
          hBufA);
    boxMissed();
    return;
  }
  g_boxAnswered = true;
  g_boxRetryAt = 0;
  if (g_car == kCar6wa && !g_6wb)
    boxKeep(g_askW, g_askHt);
  logf1("CarPlayMenu: HUD: picture buffer %u is %u x %u", hBufA, g_askW, g_askHt);
  if (g_6wb) {
    planeCheck();  // 1.4.9: a picture that is not the plane: the 6WA layout (fits the box itself)
    return;
  }
  if (g_boxFixed)
    return;
  fitBox(g_askW, g_askHt);
}
// the maps kept from an earlier start (also for the installer's clear of a left-over arrow, probe.cpp)
void loadKept() {
  hudh::Map m;
  int me = slotOf(g_inst);
  if (fixedHandles()) {  // v1.6.03: a kept map is not used (the 6WB layout sets the handles)
    if (g_log)
      logT("CarPlayMenu: HUD: car type 6WB: kept handles (hud_handles) not read, the fixed 6WB handles are used (v1.6.03)");
    return;
  }
  for (int sl = 0; sl < 2; sl++)
    if (!g_learnt[sl] && loadMap(sl, m)) {
      if (sl == me)
        useMap(m, "kept from an earlier start");
      else
        useMirrorMap(m, "kept from an earlier start");
    }
  if (!g_mapKnown)
    textOverride();
}
// once the terminal is known: the kept maps, the layout (the picture box follows in the worker)
void initTerminal() {
  loadKept();
  detectLayout();
}

// v0.9: after a speed camera warning the HUD (82/02) showed nothing of ours, whatever we drew, until the navigation's next C07
// (00 26 00 17 02, seen only when a warning begins). On the copies' terminal only: 1 = Visibility of the panel off and on again,
// 2 = the same C07 as the navigation's. Logged with what is sent; the answers follow in the log.
void panelFix() {
  u16 mh = mirrorHost();
  if (!mh || !g_registered)
    return;
  u8 mi = instOf(1 - slotOf(g_inst));
  u16 fr = mirrorHandle(hFrame);
  u8 a[3] = {(u8)(fr >> 8), (u8)fr, 0}, b[3] = {(u8)(fr >> 8), (u8)fr, 1};
  dbgOut(0x204, a, 3, mi);
  send(mh, kFBlock, mi, 0x204, kOpStartResultAck, a, 3, g_tx);
  usleep(100000);
  dbgOut(0x204, b, 3, mi);
  send(mh, kFBlock, mi, 0x204, kOpStartResultAck, b, 3, g_tx);
  logf1("CarPlayMenu: HUD: v0.9 panel fix: panel %u hidden and shown again on 82/%02x", fr, mi);
}
// a new picture at the next step (the layout changed under it)
void redrawSoon() {
  g_bgDirty = true;   // v1.9.16: the HUD's bitmap too
  g_gearRedo = true;  // v3.0
  g_addrRedo = true;  // v1.8.01: the position without a route too
  g_rbShown = false;  // v1.6.05: the distance bar shown and set again at the next step (both terminals)
  g_shown = false;
  g_fresh = true;
  g_lastType = g_lastIndex = ~0u;
  g_blinking = false;
  g_level = ~0u;
}
// The worker's step for g_coverMs (1.4.5, above navSeen): true = covered, send nothing of ours this tick. The first covered tick
// forgets the picture (redrawSoon), so the tick after the other client's last call + kCoverMs draws it whole again.
volatile u32 g_coverFrom, g_coverLogs;
volatile bool g_coverOff;
bool coverStep(u32 now) {
  u32 c = g_coverMs;
  bool recent = c && now - c < kCoverMs;
  if (recent && !g_coverOff && (g_shown || g_coverFrom)) {
    if (!g_coverFrom) {
      g_coverFrom = now ? now : 1;
      if (g_coverLogs < 20 && g_log) {
        g_coverLogs++;
        logT("CarPlayMenu: HUD: another client drew over the CarPlay picture (a warning?): CarPlay waits until it is done");
      }
      redrawSoon();  // nothing of ours until then, the whole picture after
      if (g_bgWa)
        bgHide(false);  // v2.6
    } else if (now - g_coverFrom > kCoverMaxMs) {
      g_coverOff = true;
      if (g_log)
        logT("CarPlayMenu: HUD: the other client keeps drawing: ignored for this session, CarPlay guidance draws");
    }
    if (!g_coverOff)
      return true;
  }
  if (g_coverFrom) {
    g_coverFrom = 0;
    if (g_coverLogs <= 20 && g_log)
      logT("CarPlayMenu: HUD: the other client is done: CarPlay guidance drawn again");
  }
  return false;
}
// v1.6 (car 2026-12-01, F33 6WB + HUD: a BMW navigation update mid-route deleted its HUD layout, fkt 203 on 82/00 at 162 s, and
// built it again, instances and frames, until 193 s; afterwards the HUD kept the street and distance of before though every text of
// ours was answered, and the camera warnings did not show). Now the delete starts a wait: nothing of ours is sent while the
// navigation builds (its 0x200 / 0x22B / 0x203 answered, kRebuildQuietMs after the last, at most kRebuildMaxMs); then the whole
// picture, texts and visibility are drawn again on both terminals, and the cover's state starts afresh (the 28 s build had passed
// kCoverMaxMs, which turned the cover off for the session). Start and end are logged.
const u32 kRebuildQuietMs = 6000, kRebuildMaxMs = 120000;
volatile u32 g_rebuildFrom, g_rebuildLast, g_rebuildCalls;
void rebuildSeen(u16 fkt, u8 inst) {  // the cluster's answer to another client's 0x200 / 0x22B / 0x203 (onData)
  u32 now = nowMs() ? nowMs() : 1;
  if (fkt == 0x203 && !g_rebuildFrom) {
    g_rebuildFrom = now;
    g_rebuildCalls = 0;
    char m[160];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: the BMW navigation deleted its layout on 82/%02x (fkt 203): CarPlay waits for its rebuild (v1.6)",
             inst);
    if (g_log)
      logT(m);
  }
  if (g_rebuildFrom) {
    g_rebuildLast = now;
    g_rebuildCalls++;
  }
}
// The cluster left the MOST network and is back (the ignition off and on with the head unit awake and CarPlay connected): it comes back
// empty. v3.0: a navigation that only deletes and builds its layout after that is handled by the wait above; one that gives no such
// sign left its arrow away until the route ended. So the return itself starts the wait: nothing of ours until the set-up has been
// quiet for kRebuildQuietMs (also when none comes), then everything again, the HUD's frame 38 and text shift too.
volatile bool g_backSeen;
void terminalBack() {
  u32 now = nowMs() ? nowMs() : 1;
  g_backSeen = true;
  if (!g_rebuildFrom) {
    g_rebuildFrom = now;
    g_rebuildCalls = 0;
  }
  g_rebuildLast = now;
  logT("CarPlayMenu: HUD: the cluster left the MOST network and is back: CarPlay waits for the BMW navigation's set-up, then draws "
       "everything again");
}
bool rebuildStep(u32 now) {  // true: the navigation builds its layout, send nothing of ours
  u32 f = g_rebuildFrom;
  if (!f)
    return false;
  if (now - g_rebuildLast < kRebuildQuietMs && now - f < kRebuildMaxMs) {
    if (g_shown)
      redrawSoon();
    return true;
  }
  g_rebuildFrom = 0;
  g_coverOff = false;
  g_coverFrom = 0;
  g_coverMs = 0;
  redrawSoon();
  if (g_backSeen) {  // v3.0: an empty cluster: as at the connection's start
    g_backSeen = false;
    if (g_bgOn && g_bgShown)
      bgHide(true);  // the bitmap's cells and what was sent into them: sent again
    g_bgFrameOk = false;
    g_shiftFixed = false;
  }
  memset(g_lastRoad, 0xff, sizeof g_lastRoad);
  memset(g_lastNum, 0xff, sizeof g_lastNum);
  memset(g_lastUnit, 0xff, sizeof g_lastUnit);
  char m[200];
  snprintf(m, sizeof m,
           "CarPlayMenu: HUD: the BMW navigation's layout rebuild is over after %u ms (%u set-up calls, last %u ms ago): CarPlay draws "
           "everything again on both terminals",
           now - f, g_rebuildCalls, now - g_rebuildLast);
  if (g_log)
    logT(m);
  return false;
}
// v1.8.02: the road of the BMW navigation's position (27b field 3; "" without one)
void roadNow(char *o) {
  PosTexts t;
  u32 sq;
  o[0] = 0;
  if (posSnap(t, sq) && t.n >= 4)
    copyS(o, kPosL, t.f[3]);
}
// v1.8.02: the route's first screen and the time left; v1.8.03: the departure screen (above), only for a route loaded in this session
// (g.loadMs new since the last one taken, while the route is on). Returns whether there is something to draw (have).
u32 g_departAt;  // v1.8.03: the departure screen's route started then (0: none); the song waits for its kDepartMs (songStep)
bool routeScreen(Guide &g, bool got, bool have) {
  static u32 loadSeen;
  static bool firstSaid;
  bool rOn = got && g.routeOn;
  if (got && !rOn)
    g_departAt = 0;
  if (rOn && g.loadMs && g.loadMs != loadSeen) {  // a route loaded (state 3) since the last departure: this is its start
    loadSeen = g.loadMs;
    u32 t0 = nowMs();
    g_departAt = t0 ? t0 : 1;
    firstSaid = false;
  }
  if (!rOn || !routeTextOn())  // v1.9.04: the menu's 6WA too
    return have;
  bool dep = g_departAt != 0, depText = dep && nowMs() - g_departAt < kDepartMs;
  if (!g.active) {  // no turn yet: the start marker for a route loaded here; else nothing of the route yet
    if (!dep)
      return have;
    routeFirst(g);
  } else if (depText) {  // v1.9.18: the destination (the HUD's bitmap has the time and distance left)
    if (g.dest[0]) {
      copyS(g.road, sizeof g.road, g.dest);
      g.roadFrom = 0;
    }
  } else
    return have;
  if (!firstSaid && g_log) {
    firstSaid = true;
    char m[300];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.9.18 departure screen (%s): \"%s\", remaining \"%s\" units %u, arrival %u",
             g.type == 11 ? "no turn yet: the start marker" : "a turn already there: its picture, the destination for 10 s", g.road,
             g.remS, g.remUnits, g.eta);
    logT(m);
  }
  return true;
}
// v1.8.02 (the owner, 2026-12-09): with the BMW navigation's GPS (c17) a speed camera warning also ends when, since the bar's last
// value, the car went kBarGoneCm, or it turned off the camera's road: the heading kBarTurnDeg10 or more away for kBarTurnMs, the road
// name (27b's road, not its dong) another (or none), at least kBarTurnCm gone. Logs of 2026-12-08/09 (7 warnings, 38 steps): between
// two values 3-67 m and at most 34 degrees; the road stayed while the dong changed; a turn's new road name came within a second of
// the turn (4 of 5), and on 2026-12-09 a left turn 30 m before the camera (no route, no 0) left the HUD waiting till the car was
// parked. With it, CarPlay's distance (150 m) and the 60 s wait after a new maneuver are not used (they stay for a car without c17).
// newBar: a new bar value since the last call. Returns -1 without the GPS, 0 to go on holding, 4 gone on, 5 turned off.
// v1.9.17 (a 6WA owner's log, 2026-12-13: a 6.4 km section control): its bar comes in 100 m steps about every 5 s, so at motorway
// speed the car went more than 100 m before the next value and the warning ended by the GPS 8 times, CarPlay's guidance and the BMW
// warning taking turns on the HUD. From a last value of kBarLongM on the end is kBarGoneLongCm on (the bar's own 0 still ends it).
const u32 kBarGoneCm = 10000, kBarTurnCm = 1500, kBarTurnDeg10 = 600, kBarTurnMs = 2000, kBarLongM = 1000, kBarGoneLongCm = 30000;
int barGps(bool newBar) {
  static u32 gOdo, gHdg, turnAt;
  static bool gOk;
  static char gRoad[kPosL];
  if (newBar) {
    gOk = false;
    turnAt = 0;
  }
  if (!gOk && distLive()) {  // the place, heading and road at the bar's last value (v2.2: or the car's speed without a GPS)
    gOk = true;
    gOdo = g_odoCm;
    gHdg = g_gpsHdg;
    roadNow(gRoad);
  }
  if (!gOk || !distLive())
    return -1;
  u32 gone = g_odoCm - gOdo, turnDeg = angDiff10(g_gpsHdg, gHdg);
  if (turnDeg >= kBarTurnDeg10) {
    if (!turnAt)
      turnAt = nowMs() ? nowMs() : 1;
  } else
    turnAt = 0;
  char rNow[kPosL];
  roadNow(rNow);
  bool turned = turnAt && nowMs() - turnAt >= kBarTurnMs && gone >= kBarTurnCm && !sameS(rNow, gRoad);
  u32 goneCm = g_barLast >= kBarLongM ? kBarGoneLongCm : kBarGoneCm;
  if (gone < goneCm && !turned)
    return 0;
  if (g_log) {
    char m[kPosL * 2 + 200];
    snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.8.02 warning over by the GPS (%s): %u m gone since the bar's last value, heading %u.%u degrees away, road \"%s\" then, \"%s\" now",
             gone < goneCm ? "turned off" : "gone on", div100(gone), turnDeg / 10, turnDeg % 10, gRoad, rNow);
    logT(m);
  }
  return gone < goneCm ? 5 : 4;
}
// v1.9.05 (the owner, 2026-12-11, after the MINI build's v1.6.47 hud_fast: in town, with many turns close together, a new turn
// came a little late): the worker slept 0.5 s between its looks at the guidance file, so what the iPhone sent (0x5201 about once a
// second) waited 0.25 s on average and 0.5 s at most. While our picture is on show it now looks every 0.1 s and wakes at once when
// the file says something else than at its last look: the maneuver (number, type, angle, junction, lanes), the distance, its unit
// or the street (the owner 13:16: the distance and the street too). Nothing more is sent than before (a text only when it changed,
// the picture only for a new maneuver, the calls paced as before): only sooner. One wake a change (a picture held back, as during a
// camera warning, does not wake it again and again). Not for an Ethernet KOMBI (librghook-kombi.so sends those), not with the
// switch file hud_fast_off (0.5 s as before; v1.9.06: always on otherwise, Setup's row taken out).
u32 g_fastWakes;  // early wakes for something new (the tests, the log)
u32 guideSig(const Guide &g) {  // what the worker shows from the file
  u32 h = ((g.type * 131 + g.index) * 131 + (u32)g.angle) * 31 + (u32)guideJ(g);
  h = (h * 31 + g.units) * 31 + (g.active ? 1 : 0) + (g.routeOn ? 2 : 0) + g.rs * 4;
  for (const char *q = g.distS; *q; q++)
    h = h * 31 + (u8)*q;
  for (const char *q = g.road; *q; q++)
    h = h * 31 + (u8)*q;
  return h;
}
void napFor(u32 us, bool kombi) {
  bool fast = !kombi && g_optFast && g_shown && g_enabled;
  u32 gk = kombi || !g_optGear ? 0 : gearKey();  // v3.0: a new gear wakes too
  if (!fast || us < 200000) {
    if (kombi || !g_optGear) {
      usleep(us);
      return;
    }
    for (u32 left = us; left;) {
      u32 step = left < 50000 ? left : 50000;
      usleep(step);
      left -= step;
      if (left && gearKey() != gk) {
        g_fastWakes++;
        return;
      }
    }
    return;
  }
  Guide q;
  bool have = fast && readGuide(q);
  u32 seen = have ? guideSig(q) : 0;  // what the worker has just read
  for (u32 left = us; left;) {
    u32 step = left < 100000 ? left : 100000;
    usleep(step);
    left -= step;
    if (!left)
      continue;
    if (g_optGear && gearKey() != gk) {  // v3.0
      g_fastWakes++;
      return;
    }
    if (!readGuide(q))
      continue;
    u32 sig = guideSig(q);
    if (have && sig == seen)
      continue;
    if (!have) {  // the file came only now: taken as the base
      have = true;
      seen = sig;
      continue;
    }
    g_fastWakes++;
    if (verbose() && (q.type != g_lastType || q.index != g_lastIndex))
      logf1("CarPlayMenu: HUD: v1.9.05 maneuver %u type %u: drawn without waiting for the next 0.5 s look", q.index, q.type);
    return;
  }
}
// v2.1 (the owner, 2026-12-18): "Copy logs to USB" / "Install update from USB" / "Restart head unit" on the street line of the
// cluster and the HUD, in English capitals kept short (the cluster shows about 17 capitals whole: findings/hud-texts.md): usb.sh
// writes kUsbShow, "R <text>" while it runs ("COPY 5/14", "INSTALL", "REBOOTING"), "D <text>" when done ("COPY OK 14", "INSTALL OK",
// "COPY FAIL NO USB"). A run's line gets the seconds since it was first seen ("COPY 5/14 12s"), so a number that stops going up
// means it stopped; a done line stays kUsbDoneMs, then the street line goes back to what it was. A done line already there when
// this process starts is not shown; a run's line that has not changed for kUsbStaleMs is taken as left over (usb.sh killed).
#ifndef HUD_USB_SHOW
#define HUD_USB_SHOW "/dev/shmem/carplaymenu-usb.show"
#endif
const u32 kUsbDoneMs = 10000, kUsbStaleMs = 600000;
void usbStep() {
  static char last[40], lastRun[16];
  static bool started, framed;
  static u32 runFrom, doneFrom, changedAt;
  char b[40];
  u32 n = 0;
  int fd = open(HUD_USB_SHOW, 0);
  if (fd >= 0) {
    long r = read(fd, b, sizeof b - 1);
    close(fd);
    n = r > 0 ? (u32)r : 0;
  }
  b[n] = 0;
  const char *run = "";  // the second line: the run's number (usb.sh show)
  for (u32 i = 0; i < n; i++)
    if (b[i] == '\n' || b[i] == '\r') {
      b[i] = 0;
      if (!run[0] && i + 1 < n && b[i + 1] >= '0')
        run = b + i + 1;
    }
  u32 now = nowMs() | 1u;
  bool again = !sameS(run, lastRun);
  bool changed = !sameS(b, last) || again;
  if (again)
    runFrom = 0;  // its seconds from 0
  if (changed) {
    copyS(last, sizeof last, b);
    copyS(lastRun, sizeof lastRun, run);
    changedAt = now;
  }
  char kind = (b[0] == 'R' || b[0] == 'D') && b[1] == ' ' ? b[0] : 0;
  const char *txt = kind ? b + 2 : "";
  if (!started) {  // this process's first look: a done line is an old one
    started = true;
    if (kind == 'D')
      return;
  }
  bool show = false;
  char want[40];
  want[0] = 0;
  if (kind == 'R' && now - changedAt < kUsbStaleMs) {
    if (!runFrom)
      runFrom = now;
    doneFrom = 0;
    u32 sec = (now - runFrom) / 1000u;
    snprintf(want, sizeof want, "%s %us", txt, sec);
    show = true;
  } else if (kind == 'D' && (changed || doneFrom)) {
    if (changed || !doneFrom)
      doneFrom = now;
    runFrom = 0;
    if (now - doneFrom < kUsbDoneMs) {
      copyS(want, sizeof want, txt);
      show = true;
    }
  } else
    runFrom = 0;
  if (show) {
    if (!g_usbOn) {
      g_usbOn = true;
      framed = !g_shown && !g_addrShown && !g_songPanel;  // nothing on the panel: shown for this, hidden again after it
      if (framed) {
        callHB(kSetVisibility, hFrame, 1);
        callHB(kSetVisibility, hStreet, 1);
      }
      logT("CarPlayMenu: HUD: v2.1 USB progress on the street line");
    }
    if (!sameS(want, g_usbText) || (again && kind == 'D')) {
      copyS(g_usbText, sizeof g_usbText, want);
      setText(hStreet, g_usbText);
      if (verbose() || kind == 'D') {
        char m[80];
        snprintf(m, sizeof m, "CarPlayMenu: HUD: v2.1 USB: %s", want);
        logT(m);
      }
    }
    return;
  }
  if (!g_usbOn)
    return;
  g_usbOn = false;
  g_usbText[0] = 0;
  doneFrom = 0;
  framed = framed && !g_shown && !g_addrShown && !g_songPanel;  // something of ours came meanwhile: its street line back
  setText(hStreet, framed ? "" : g_streetReal);
  if (framed) {
    callHB(kSetVisibility, hStreet, 0);
    callHB(kSetVisibility, hFrame, 0);
  }
  framed = false;
  logT("CarPlayMenu: HUD: v2.1 USB progress over: the street line as it was");
}
#include "hudpad.h"  // v2.9: the controller's touchpad in CarPlay (the turn-by-turn-only install's Setup > Touchpad)
// v2.9: whether this car has the HUD's terminal (82/02 in the MOST registry), for the menu (cpm.cpp showRows): hud_terminals "1" as soon
// as it is seen, "0" when it was not a minute after the cluster's. Written when it changes
void termsKeep() {
  static u32 since;
  static int kept = -1;
  if (g_listenOnly || !g_host)
    return;
  u32 now = nowMs();
  if (!since)
    since = now ? now : 1;
  int is = g_hostOf[1] ? 1 : now - since > 60000 ? 0 : -1;
  if (is < 0 || kept == 1 || is == kept)
    return;
  if (kept < 0 && optNum("hud_terminals", -1) == is) {
    kept = is;
    return;
  }
  kept = is;
  int fd = open(HUD_SWITCHES "hud_terminals", 0x301 /* O_WRONLY | O_CREAT | O_TRUNC */, 0644);
  if (fd < 0)
    return;
  long w = write(fd, is ? "1" : "0", 1);
  (void)w;
  close(fd);
  logT(is ? "CarPlayMenu: HUD: v2.9 this car has the HUD's terminal" : "CarPlayMenu: HUD: v2.9 this car has no terminal of a HUD");
}
// v3.0: what a CarPlay session that ended left on the terminals. anyUp: something of ours is on show (rghud.cpp keeps its marker while it
// is); leftClear: every cell we draw in emptied and hidden, whatever was on show. Used by probe.cpp after mm-ipod's end, and by the next
// session if it comes first (g_leftOver, before its own first picture).
volatile bool g_leftOver;
bool anyUp() {
  return g_shown || g_onScreen || g_addrShown || g_songPanel || g_dayShown || g_usbOn || g_bgShown;
}
void leftClear() {
  if (g_6wb) {
    if (g_hostOf[1]) {  // the HUD bitmap's cells, its number's and the gear's
      const u16 h[4] = {kBgA, kBgB, kXNum, kGearCell};
      for (int k = 0; k < 4; k++) {
        tHB(2, kSetVisibility, h[k], 0);
        tHB(2, kRemoveAll, h[k], 0);
      }
    }
    for (int sl = 0; sl < 2; sl++)
      if (g_hostOf[sl])
        g_laneShown[sl] = kLaneA;  // laneCellHide (drawClear) does both of the pair
    g_rbShown = true;
  } else if (miniHud())
    g_mbShown = true;
  g_visible = hBufA;  // drawClear leaves buffer B shown, as the BMW navigation does
  drawClear();
  waLeft();  // a 6WA's colour bitmap, its lanes and the stock bar
}
// true: the worker waits (1.5 s at most, for the BMW navigation's own drawing to be seen; it has priority, then nothing is cleared)
bool leftStep() {
  static u32 from;
  if (!g_leftOver)
    return false;
  u32 now = nowMs() | 1u;
  if (!from)
    from = now;
  bool nav = g_navMs && now - g_navMs < 5000;
  if (!nav && now - from < 1500)
    return true;
  if (!nav)
    leftClear();
  logT(nav ? "CarPlayMenu: HUD: v3.0 left over from the last CarPlay session: the BMW navigation draws, nothing cleared"
           : "CarPlayMenu: HUD: v3.0 left over from the last CarPlay session: cleared before our first picture");
  g_leftOver = false;
  return false;
}
void *worker(void *) {
  u32 lastLog = 0;
  bool probed = false;
  u32 dbgTick = 0;
  int lastNight = -1;
  u32 nightTick = 0;
  bool kombi = kombiOnly();
  u32 since = nowMs();
  bool waitLogged = false, navLogged = false;
  u32 navLogs = 0, lastLive = 0;
  const u32 kGuideGapMs = 8000;
  const u32 kArriveNearM = 200, kArriveFlagMs = 5000;  // v1.7.10: the route's end (below)
  if (kombi && g_log)
    logT("CarPlayMenu: HUD: cluster 'kombi': the directions go to the KOMBI from librghook-kombi.so, nothing drawn on MOST");
  optRead();  // v1.8.03
  for (;;) {
    // without a route every 1 s (the file only exists in a session with guidance); 300 ms while an effect runs (the blink's 600 ms phase)
    napFor(g_noFile && !g_shown ? 1000000 : g_shown && (g_fillOn || g_blinkOn) ? 300000 : 500000, kombi);  // v1.9.05
    if (g_registered)
      padStep();  // v2.9
    if (!g_registered || !g_host) {  // said once (1.3.2): nothing can be drawn before both
      if (!waitLogged && nowMs() - since > 20000 && g_log) {
        waitLogged = true;
        char m[200];
        snprintf(m, sizeof m, "CarPlayMenu: HUD: after 20 s still %s: nothing can be drawn yet",
                 !g_attached     ? "not attached to the MOST service"
                 : !g_registered ? "not registered with the MOST service"
                                 : "no HUDTerminal 82/00 (or 82/02) in the MOST registry");
        logT(m);
      }
      continue;
    }
    runCmds();
    pxTestStep();  // v1.6
    barTestStep();  // v1.6.03
    barRangeStep();  // v1.6.07
    alignTestStep();  // v1.7.04
    clusterTestStep();  // v1.7.02, v1.7.03
    lanerowTestStep();  // v1.7.08
    probeTestStep();  // v1.7.09
    if (kombi)
      continue;
    if (!probed) {
      probed = true;
      initTerminal();
    }
    if (leftStep())  // v3.0
      continue;
    takeLearnt();  // the navigation's set-up, if it came since
    if (g_mirror && g_6wb && !g_mirrorAsked && g_box2Mode != 1 && g_box2Mode != 2) {  // 1.3.9: the copies' box from 82/02's size
      g_mirrorAsked = true;
      askMirrorSize();
    }
    // 1.5.2 (issue #41): the transmission type first (a terminal refusing it with code 41 refuses everything, on any handles)
    if (txRule() || txSilence() || layoutRetry(nowMs()) || refusedSwitch() || planeRefused())
      redrawSoon();
    txKeep();
    if (g_textRedo) {  // a wide text refused (1.3.9): the texts again in the next coding
      g_textRedo = 0;
      redrawSoon();
    }
    if (g_firstMs && nowMs() - g_firstMs > 3000) {  // the first picture's answers (1.3.2): whether the cluster takes our calls
      g_firstMs = 0;
      g_firstDone = true;
      char m[260];
      snprintf(
          m, sizeof m,
          "CarPlayMenu: HUD: first picture on 82/%02x, transmission type %u, layout %s, handles frame %u picture %u/%u: %u calls "
          "sent, %u answered, picture calls taken %u, refused %u (code 41: %u), seen going out %u, copies %d",
          g_inst, g_tx, g_6wb ? "6WB" : "6WA", hFrame, hBufA, hBufB, g_sent, g_answers, g_picTaken, g_picRefused, g_tx41, g_echoes,
          g_mirror && mirrorHost() ? 1 : 0);
      if (g_log)
        logT(m);
    }
    if (g_measureDue && !g_shown && !(g_navMs && nowMs() - g_navMs < 5000))
      measureBox();
    if (g_boxRetryAt && (int)(nowMs() - g_boxRetryAt) >= 0 && !held() && !(g_navMs && nowMs() - g_navMs < 5000)) {  // v3.0
      g_boxRetryAt = 0;
      measureBox();
      if (g_boxAnswered)
        redrawSoon();
    }
    if (!g_nightOwn && !g_listenOnly && ++nightTick % 4 == 1) {  // v1.9: the menu listener's day / night until one of our own
      int fn = nightRead();
      if (fn >= 0 && fn != g_night && !g_nightOwn) {
        g_night = fn;
        if (g_log)
          logT(fn ? "CarPlayMenu: HUD: v1.9 night (CarPlay night mode, as the menu's listener saw it from the boot)"
                  : "CarPlayMenu: HUD: v1.9 day (CarPlay night mode, as the menu's listener saw it from the boot)");
      }
    }
    if (g_night != lastNight) {  // day / night: an effect on show is drawn again in its colour
      lastNight = g_night;
      g_level = ~0u;
      g_blinking = false;
    }
    if (++dbgTick % 10 == 1) {  // about every 5 s: the menu's "HUD debug log"
      optRead();  // v1.8.03: Setup's options too
      termsKeep();  // v2.9
      int f = open("/var/opt/hmi/data/rw/carplaymenu/hud_debug", 0);
      int on = f >= 0;
      if (f >= 0)
        close(f);
      if (on && !g_hudDebug) {
        g_dbg = 0;  // the next 600 HUDTerminal lines go to the log
        g_hudDebug = on;
        char m[280];
        snprintf(
            m, sizeof m,
            "CarPlayMenu: HUD: debug log on: layout %s, box %d, drawing on 82/%02x at %04x (82/00 %04x, 82/02 %04x, copies %d), "
            "transmission type %u%s, %u calls sent, %u answered, size 0x1f %u / 5 %u, night %d",
            g_6wb ? "6WB" : "6WA", g_boxMode, g_inst, g_host, g_hostOf[0], g_hostOf[1], g_mirror, g_tx,
            g_txFixed ? " (hud_tx)" : "", g_sent, g_answers, g_size1f, g_size5, g_night);
        if (g_log)
          logT(m);
        hudh::Map cur = { hFrame, hStreet, hDist, hUnit, hBufA, hBufB, hBar };
        logMap("handles", cur, g_mapKnown ? "from a set-up" : "the profile's");
        if (g_mmapKnown)
          logMap("copies' handles", g_mmap, "from a set-up");
      } else if (!on && g_hudDebug && g_log)
        logT("CarPlayMenu: HUD: debug log off");
      g_hudDebug = on;
    }
    if (g_seen6wb && !g_6wb && !g_shown && !g_mapKnown && !g_fell6wa)  // the BMW navigation drew on 6WB handles: a 6WB (1.4.9: not
                                                                         // after the plane was found missing)
      use6wb("the BMW navigation draws on 0x18..0x35");
    if (scriptStep())  // v1.7.10: a test of the owner's Tests folder runs: nothing else is drawn meanwhile
      continue;
    posAskStep();  // v1.8.02
    bootFixStep();  // v1.8.04
    hudBackStep();  // v1.9.15
    bgCheck();      // v1.9.16
    gearStart();    // v3.0
    gearCellStep();  // v3.0
    hudBarStep();   // v2.5
    bool nav = g_navMs && nowMs() - g_navMs < 5000;  // the BMW navigation uses the terminal: it has priority
    if (nav) {
      if (!navLogged && navLogs < 20 && g_log) {  // each wait said once, without debug_log too (1.3.2)
        navLogs++;
        logT(g_shown ? "CarPlayMenu: HUD: BMW navigation is guiding, CarPlay guidance yields"
                      : "CarPlayMenu: HUD: BMW navigation is drawing: CarPlay guidance waits");
      }
      navLogged = true;
      if (g_bgOn) {  // v1.9.16: our HUD bitmap out of its way, drawn again after it
        bgHide(false);
        g_bgDirty = true;
      }
      g_onScreen = false;  // v1.7.10: the BMW navigation's picture now, not ours to clear
      if (g_addrShown) {  // v1.8.01: the position drawn again when the BMW navigation is done
        g_addrShown = false;
        g_addrRedo = true;
      }
      if (g_shown) {
        g_shown = false;
        g_fresh = true;
        g_lastType = g_lastIndex = ~0u;
        g_blinking = false;
        g_level = ~0u;
      }
      continue;
    }
    if (navLogged && g_log && navLogs <= 20)
      logT("CarPlayMenu: HUD: BMW navigation stopped drawing: CarPlay guidance draws again");
    navLogged = false;
    usbStep();  // v2.1
    if (rebuildStep(nowMs()))  // v1.6: the BMW navigation builds its HUD layout again: ours waits, then draws everything
      continue;
    if (!held() && coverStep(nowMs()))  // another client's drawing over our picture (a speed camera warning): ours waits (1.4.5)
      continue;                         // v1.1: not during the camera warning: the cluster goes on, the HUD yields (mirrorHost)
    // v0.3: during the camera warning (distance bar answers) nothing of ours is drawn, the picture included (the navigation's
    // camera picture stays); when it is over the whole CarPlay picture is drawn again
    // v0.4: a new CarPlay maneuver (another index or type than the one on show) ends the hold at once: leaving the road with the
    // camera (a turn, a new route) would otherwise keep it waiting up to the hold time. A later bar answer starts a hold again.
    static bool barHeld;
    bool heldNow = false;  // v1.1: held, but the cluster is drawn below (no copies to the HUD)
    if (barHold()) {
      barHeld = true;
      Guide hg;
      bool gotH = g_shown && g_enabled && readGuide(hg);
      if (gotH && (hg.active || hg.hold))
        lastLive = nowMs();
      static u32 since, tIdx, tType;
      if (since != g_barSince) {  // a new warning: the maneuver on show is the one it began with
        since = g_barSince;
        tIdx = g_lastIndex;
        tType = g_lastType;
      }
      u32 nowT = nowMs() ? nowMs() : 1;
      if (gotH && hg.active && (hg.index != tIdx || hg.type != tType)) {  // v0.6: a new maneuver: wait for the bar, do not end
        tIdx = hg.index;
        tType = hg.type;
        g_barTurnAt = nowT;
        if (g_log) {
          char m[160];
          snprintf(m, sizeof m, "CarPlayMenu: HUD: new CarPlay maneuver %u during the speed camera warning: waiting up to %u s for the bar", hg.index,
                   g_barTurnMs / 1000);
          logT(m);
        }
      }
      static u32 mvBar, mvDist = ~0u, mvIdx, mvAcc;  // v1.0: metres gone by CarPlay's distance since the bar's last answer
      u32 bm = g_barMs;
      bool newBar = bm != mvBar;
      if (newBar) {
        mvBar = bm;
        mvAcc = 0;
        mvDist = ~0u;
      }
      int ge = barGps(newBar);  // v1.8.02: -1 no GPS, 0 none, 4 gone on, 5 turned off
      if (gotH && hg.active) {
        if (mvDist != ~0u && hg.index == mvIdx && hg.dist < mvDist && mvDist - hg.dist <= 300)
          mvAcc += mvDist - hg.dist;
        mvDist = hg.dist;
        mvIdx = hg.index;
      }
      u32 ta = g_barTurnAt;
      bool gps = ge >= 0;
      if (ge > 0) {  // v1.8.02
        g_barEnd = (u32)ge;
        g_barMs = 0;
        g_barTurnAt = 0;
        mvAcc = 0;
      } else if (!gps && g_barMoveM && mvAcc >= g_barMoveM) {
        g_barEnd = 4;
        g_barMs = 0;
        g_barTurnAt = 0;
        mvAcc = 0;
      } else if (!gps && ta && nowT - ta >= g_barTurnMs) {
        g_barEnd = 2;
        g_barMs = 0;
        g_barTurnAt = 0;
      } else if (!gps && gotH && !hg.active && (hg.arrived || (!hg.hold && nowMs() - lastLive >= kGuideGapMs))) {
        g_barEnd = 3;  // v0.5: the route is over: the picture is cleared as without a warning
        g_barMs = 0;  // v1.8.03: not with the GPS (c17): the warning goes on (below the cluster is cleared, the HUD after it)
      } else
        heldNow = true;
    } else if (tailHold()) {  // v1.0: the bar said 0, the navigation's texts are still going
      barHeld = true;
      heldNow = true;
      static u32 tlFrom, tlDist = ~0u, tlIdx, tlAcc;  // v1.1: metres gone by CarPlay's distance since the 0
      static u32 tlOdo;  // v1.8.02: by the GPS (c17) when it comes, CarPlay's distance otherwise
      static bool tlGps;
      if (tlFrom != g_tailFrom) {
        tlFrom = g_tailFrom;
        tlAcc = 0;
        tlDist = ~0u;
        tlGps = distLive();  // v2.2: the car's speed counts without a GPS
        tlOdo = g_odoCm;
      }
      Guide tg;
      if (g_tailMoveM && tlGps && distLive()) {
        if (g_odoCm - tlOdo >= g_tailMoveM * 100) {
          g_tailBy = g_tailFrom;
          g_tailFrom = 0;
          heldNow = barHold();
        }
      } else if (g_tailMoveM && g_enabled && readGuide(tg) && tg.active) {
        if (tlDist != ~0u && tg.index == tlIdx && tg.dist < tlDist && tlDist - tg.dist <= 300)
          tlAcc += tlDist - tg.dist;
        tlDist = tg.dist;
        tlIdx = tg.index;
        if (tlAcc >= g_tailMoveM) {  // the navigation's texts may still go on: drawn now, and again when they are quiet
          g_tailBy = g_tailFrom;
          g_tailFrom = 0;
          heldNow = barHold();
        }
      }
    }
    if (barHeld && !heldNow && !held()) {
      barHeld = false;
      u32 la = nowMs();
      la = la ? la : 1;
      u32 tf = g_tailFrom, lt = g_navTextMs, tby = g_tailBy;
      g_tailFrom = 0;
      g_tailBy = 0;
      g_logAfterAt = la;  // v0.7: the camera window goes on for kLogAfterMs
      if (g_againMs)
        g_againAt = la;  // v1.1: once more after g_againMs
      memset(g_lastNum, 0xff, sizeof g_lastNum);  // v1.1: the HUD's texts were the navigation's: ours on both again
      memset(g_lastUnit, 0xff, sizeof g_lastUnit);
      if (tf) {  // v1.0: the texts are quiet already: one drawing, then the panel
        g_quietFrom = 0;
        g_panelFixAt = la;
      } else
        g_quietFrom = la;  // v0.8: and once more when the navigation's texts are quiet
      redrawSoon();
      if (g_log && tby) {
        char m[160];
        snprintf(m, sizeof m, "CarPlayMenu: HUD: v1.1: the car went %u m by CarPlay's distance %u ms after the bar's 0: drawn now, again when the BMW texts are quiet",
                 g_tailMoveM, la - tby);
        logT(m);
      }
      if (g_log) {
        char m[320];
        u32 end = g_barEnd;
        snprintf(m, sizeof m,
                 "CarPlayMenu: HUD: speed camera warning over (%s): last bar %u m, %u answers, longest gap %u ms, %u ms in all; waited %u ms after the 0 (last BMW text %d ms after it); CarPlay picture drawn again; detailed log %u s more",
                 end == 1 ? (tby ? "the bar said 0, then the car went on" : "the bar said 0") : end == 2 ? "no bar answer after a new CarPlay maneuver" : end == 3 ? "the route is over" : end == 4 ? "the car went on without a bar answer" : end == 5 ? "the car turned off the camera's road" : "no bar answer for the hold time", g_barLast, g_barCnt,
                 g_barGap, nowMs() - g_barSince, tf ? la - tf : tby ? la - tby : 0, tf && lt && lt - tf < 0x80000000u ? (int)(lt - tf) : tby && lt && lt - tby < 0x80000000u ? (int)(lt - tby) : -1, kLogAfterMs / 1000);
        logT(m);
      }
    }
    u32 ag = g_againAt;
    if (ag && !heldNow && nowMs() - ag >= g_againMs && !g_onScreen) {  // v1.8.03: without a route the texts only, no redraw
      g_againAt = 0;
      g_addrTexts = g_addrShown;
      logf1("CarPlayMenu: HUD: v1.8.03 %u s after the camera warning, no route: the texts once more (no redraw)", g_againMs / 1000);
    } else if (ag && !heldNow && nowMs() - ag >= g_againMs) {  // v1.1: the safety net: everything once more
      g_againAt = 0;
      redrawSoon();
      memset(g_lastNum, 0xff, sizeof g_lastNum);
      memset(g_lastUnit, 0xff, sizeof g_lastUnit);
      u32 pa = nowMs();
      g_panelFixAt = pa ? pa : 1;
      logf1("CarPlayMenu: HUD: v1.1: %u s after the camera warning: whole CarPlay picture and texts drawn once more, HUD panel shown again", g_againMs / 1000);
    }
    u32 pf = heldNow ? 0 : g_panelFixAt;
    if (pf) {  // v0.9: after that drawing, the HUD's panel shown again
      if (nowMs() - pf >= 800) {
        g_panelFixAt = 0;
        if (g_onScreen)
          panelFix();
        else  // v1.8.03: without a route the position's redraw sent its own c07 (addrStep): no panel off and on again
          logT("CarPlayMenu: HUD: v1.8.03 no route: no panel fix (the position's redraw had its c07)");
      }
    }
    if (u32 qf = heldNow ? 0 : g_quietFrom) {  // v0.8: the second drawing after the warning
      u32 nq = nowMs(), lt = g_navTextMs;
      u32 since = lt && lt - qf < 0x80000000u ? nq - lt : nq - qf;  // quiet since the later of the 0 and the last text
      bool quiet = since >= g_quietMs, late = nq - qf >= g_quietMaxMs;
      if ((quiet || late) && !g_onScreen) {  // v1.8.03 (the owner): without a route one redraw after a warning (its end): the texts
        g_quietFrom = 0;                    // only here (the compass blinked with three)
        g_addrTexts = g_addrShown;
        logT("CarPlayMenu: HUD: v1.8.03 BMW texts quiet after the camera warning, no route: the texts once more (no redraw)");
      } else if (quiet || late) {
        g_quietFrom = 0;
        redrawSoon();
        u32 pa = nowMs();
        g_panelFixAt = pa ? pa : 1;
        if (g_log) {
          char m[200];
          snprintf(m, sizeof m, "CarPlayMenu: HUD: %s %u ms after the bar's 0 (last BMW text %d ms after the 0): whole CarPlay picture drawn once more",
                   quiet ? "BMW texts quiet" : "BMW texts still going, the longest wait over", nq - qf,
                   lt && lt - qf < 0x80000000u ? (int)(lt - qf) : -1);
          logT(m);
        }
      }
    }
    // v1.3: one terminal only (a 6WA, a MINI, a 6WB without copies to a HUD): the HUD shows what it shows, so the whole drawing
    // yields to the camera warning, as up to v1.0 (camera first); the warning's end draws it again (redrawSoon above). Untried on a
    // 6WA: it applies only if that car's navigation answers the distance bar (227) as the 6WB's does (the F54 has no bar).
    if (waitAll(heldNow)) {
      static Guide hg;
      if (waPoly() && g_enabled && g_onScreen && readGuide(hg) && hg.active)  // v2.7
        waLanesHeld(hg);
      continue;
    }
    Guide g;
    bool got = g_enabled && readGuide(g);
    if (got && g.active && g.road[0])
      langSeen(g.road);  // v2.0
    if (got && g.active)
      unitsSeen(g);  // v3.0
    if (got)
      composeStreet(g);  // 1.5.4: hud_next, hud_street_max, hud_street_ruler (issue #44)
    bool have = got && g.active;
    have = routeScreen(g, got, have);  // v1.8.02
    const char *song = songStep();      // v1.8.03
    if (const char *day = calText())    // v2.0: in the street line as a song's title
      song = day;
    if (have && song) {
      copyS(g.road, sizeof g.road, song);
      g.roadFrom = 0;
    }
    if (have)
      g_songPanel = false;  // the route draws the panel and texts itself
    // v1.7.10: the route's end (the owner, 2026-12-07: the last picture stayed on both terminals after the route). Naver goes from
    // route state 1 to 0 at the end (no 2). Within kArriveNearM of the destination (its last distance_remaining while guiding, or
    // state 2) the destination flag (maneuver type 10's picture, no lanes, no distance, the street line "목적지 도착") shows for kArriveFlagMs and then both
    // terminals are cleared; anywhere else they are cleared kGuideGapMs after the guidance's last tick, as before. It goes by
    // g_onScreen, not g_shown (redrawSoon clears that one: a route ending as a camera warning ended was never cleared).
    static Guide lastG;
    static bool lastOk;
    static u32 lastRem = ~0u, flagAt;
    if (have) {
      lastG = g;
      lastOk = true;
      if (g.rem)
        lastRem = g.rem;  // the last one sent (0 only where the app sends none)
      flagAt = 0;
    }
    // 1.4.6 (ghackt issue #5, G30 rghook.log: route state 1, 0, 3, 0, 3, 0, ... all through a route): No Route Set less than
    // kGuideGapMs after guidance or Loading keeps the picture, as the KOMBI has since 1.3.1 (NBT-AAD's grace_s). Until 1.4.6 every 0
    // cleared it at once, and it came back only with the next maneuver. Loading / Locating keeps it as long as they last.
    if ((have || (got && g.hold)) && g_onScreen)
      lastLive = nowMs();
    // v1.8.03 (the owner): guiding (1, 5, 6), then No Route Set (0): the route was stopped (or ended): cleared kCancelMs later, unless
    // another state comes meanwhile. Naver sends no 0 while guiding, rerouting included (2026-12-08/09 logs: 1 to 0 only at a
    // route's end); its loading goes 3 0 3 0 3 1, and a 0 after a 3 keeps kGuideGapMs as before.
    const u32 kCancelMs = 1000;
    static u32 zeroAt;
    static bool wasRoute;
    if (got) {
      if (g.rs == 0 && wasRoute && g_onScreen && !zeroAt) {
        u32 z = nowMs();
        zeroAt = z ? z : 1;
      } else if (g.rs != 0)
        zeroAt = 0;
      wasRoute = g.routeOn;
    }
    if (!have && got && g_onScreen && !g.arrived && g.hold)
      continue;
    if (!have) {
      if (!g_onScreen || !g_enabled) {
        lastOk = false;
        lastRem = ~0u;
        flagAt = 0;
        if (g_enabled && !g_onScreen && addrOn() && (g_optAddr || g_optCompass)) {  // v1.8.01; v1.8.04: either option
          g_songPanel = false;
          bgOffRoute(g_optAddr, g_optCompass);  // v1.9.16; v2.2: the HUD first, then the cluster
          addrStep(song);
        } else {
          bgOffRoute(false, false);
          if (g_addrShown)
            addrHide();
          if (g_enabled && !g_onScreen && addrOn())  // v1.8.03: the song alone
            songPanelStep(song);
        }
        continue;
      }
      u32 t = nowMs();
      bool near = (got && g.arrived) || lastRem <= kArriveNearM;
      if (near && lastOk && !flagAt) {  // the flag, drawn below as a maneuver
        flagAt = t ? t : 1;
        g = lastG;
        g.active = true;
        g.arrived = false;
        g.type = 10;
        g.index = 0xfffeu;
        g.angle = 0;
        g.nl = g.nang = g.jtype = 0;
        g.dist = g.step = 0;
        g.units = 5;  // no unit
        copyS(g.distS, sizeof g.distS, " ");
        copyS(g.road, sizeof g.road, langArrived());  // v1.7.11: "목적지 도착" (the owner); v2.0: in the street names' language
        g.roadFrom = 0;
        g.hasNext = false;
        have = true;
        if (g_log)
          logf1("CarPlayMenu: HUD: v1.7.10: route over %u m from the destination: the destination flag for %u s, then cleared",
                lastRem == ~0u ? 0 : lastRem, kArriveFlagMs / 1000);
      } else if (flagAt ? t - flagAt < kArriveFlagMs : zeroAt ? t - zeroAt < kCancelMs : t - lastLive < kGuideGapMs)
        continue;
      else {
        if (!flagAt)
          bgTripEnd();  // v1.9.18: stopped away from the destination: no arrival screen, the next route's trip starts anew
        drawClear();
        if (g_log)
          logT(flagAt ? "CarPlayMenu: HUD: cleared (v1.7.10: after the destination flag)"
                      : zeroAt ? "CarPlayMenu: HUD: cleared (v1.8.03: the route stopped, 1 s after its 0)" : "CarPlayMenu: HUD: cleared");
        zeroAt = 0;
        lastOk = false;
        lastRem = ~0u;
        flagAt = 0;
        continue;
      }
    }
    char dn[9], du[8];
    splitDist(g, dn, du);
    bgRoute(g);  // v1.9.16: the HUD's bitmap (only when what it shows changed)
    if (g_barWas && !held()) {  // the camera warning is over: distance and unit are written again
      g_barWas = false;
      memset(g_lastNum, 0xff, sizeof g_lastNum);
      memset(g_lastUnit, 0xff, sizeof g_lastUnit);
      memset(g_lastRoad, 0xff, sizeof g_lastRoad);  // v1.6: a street written to the cluster only meanwhile goes to both again
    }
    int jsum = guideJ(g);
    bool same = g.type == g_lastType && g.index == g_lastIndex && g.angle == g_lastAngle && jsum == g_lastJ;
    bool roadSame = true;
    for (u32 i = 0; i < sizeof g_lastRoad; i++) {
      if (g.road[i] != g_lastRoad[i]) {
        roadSame = false;
        break;
      }
      if (!g.road[i])
        break;
    }
    // test switches hud_fill / hud_blink: the range is the step length, at most the cap (mib2q-carplay-rgi's bargraph denominator)
    u32 level = 0;
    bool blinkZone = false;
    // the start marker (type 11, "start route") neither fills nor blinks: it is not a turn to count down to
    if ((g_fillOn || g_blinkOn) && g.type != 11) {
      u32 zone = g.step && g.step < g_fxCap ? g.step : g_fxCap, d = g.dist < zone ? g.dist : zone;
      if (g_fillOn)
        level = (u32)udiv((int)(zone - d) * 8, (int)zone);
      blinkZone = g_blinkOn && g.dist <= (u32)udiv((int)zone, 5);
    }
    // v1.6 (bugfinderx 1.5.9, st1ng issue #46): another street alone no longer draws the picture again, only the street line (some
    // apps switch a junction's names every few seconds: the whole picture each time, up to 60 polygon calls for the same arrow)
    bool newMan = !same || !g_shown, first = !g_shown;  // first: a route's first picture, logged without debug_log too
    if (newMan || blinkZone != g_blinking || (!blinkZone && g_fillOn && level != g_level)) {
      u32 pt0 = nowMs(), pa0 = g_pAns[0], pa1 = g_pAns[1];  // v1.6: the picture line
      g_picCalls[0] = g_picCalls[1] = g_picBytes = g_picPolys = 0;
      if (blinkZone) {  // low phase on show (route colour), high phase in the other buffer
        drawManeuver(g, dn, du, 0);
        drawPicture(otherBuf(g_visible), g, 0, true);
        g_blinking = true;
        g_blinkTick = 0;
      } else {
        drawManeuver(g, dn, du, level);
        g_blinking = false;
      }
      g_level = level;
      if (newMan && (first || verbose()) && g.roadFrom == 3 && g_log)
        logT(g_streetDesc ? "CarPlayMenu: HUD: no street from the iPhone (maneuver_road, current_road and maneuver_description empty)"
                           : "CarPlayMenu: HUD: no street from the iPhone (maneuver_road and current_road empty)");
      if (newMan && (first || verbose()) && g.roadFrom == 2 && g_log)
        logT("CarPlayMenu: HUD: no road name from the iPhone: the street line shows the maneuver's description");
      if (newMan && (first || verbose()))
        logf1("CarPlayMenu: HUD: maneuver %u type %u, %u m", g.index, g.type, g.dist);
      else if (!newMan && verbose())
        logf1("CarPlayMenu: HUD: fill level %u, blink %u, %u m", level, blinkZone, g.dist);
      if (verbose()) {  // v1.6 (bugfinderx 1.5.9's picture line): what a picture cost on the bus, and the answers so far per terminal
        u32 took = nowMs() - pt0;
        char m[220];
        snprintf(m, sizeof m,
                 "CarPlayMenu: HUD: picture %u polygons, %u bytes, %u ms; 82/00 %u calls %u answered, 82/02 %u calls %u answered "
                 "(maneuver %u type %u, %u lanes)",
                 g_picPolys, g_picBytes, took, g_picCalls[0], g_pAns[0] - pa0, g_picCalls[1], g_pAns[1] - pa1, g.index, g.type,
                 g.nl);
        if (g_log)
          logT(m);
      }
    } else {
      if (g_blinking && ++g_blinkTick % 2 == 0) {
        u16 o = otherBuf(g_visible);
        showBuf(g_visible, o);
        g_visible = o;
      }  // 600 ms
      bool dSame = true, uSame = true;
      for (u32 i = 0; i < 9; i++) {
        if (dn[i] != g_lastNum[i]) {
          dSame = false;
          break;
        }
        if (!dn[i])
          break;
      }
      for (u32 i = 0; i < 8; i++) {
        if (du[i] != g_lastUnit[i]) {
          uSame = false;
          break;
        }
        if (!du[i])
          break;
      }
      if (!dSame)
        setText(hDist, dn);
      if (!uSame)
        setText(hUnit, du);
      if (!roadSame)
        setText(hStreet, g.road);  // v1.6 (bugfinderx 1.5.9): another street, the same picture
    }
    routeBar(g);  // v1.6.05
    miniBar(g);   // v1.9.10
    g_lastType = g.type;
    g_lastIndex = g.index;
    g_lastAngle = g.angle;
    g_lastJ = jsum;
    memcpy(g_lastRoad, g.road, sizeof g_lastRoad);
    memcpy(g_lastNum, dn, sizeof g_lastNum);
    memcpy(g_lastUnit, du, sizeof g_lastUnit);
    if (nowMs() - lastLog > 30000 && verbose()) {
      lastLog = nowMs();
      logf1("CarPlayMenu: HUD: %u calls sent, %u answered by the cluster", g_sent, g_answers);
    }
  }
  return 0;
}

bool g_started;
// Opens the MOST client and the drawing thread (once): for the HUD and for the "Media gestures" volume.
void start() {
  if (g_started)
    return;
  g_started = true;
  chooseBox();
  if (!dsiOpen()) {
    if (g_log)
      logT("CarPlayMenu: HUD: MOST client not started");
    return;
  }
  int t;
  if (pthread_create(&t, 0, worker, 0) != 0 && g_log)
    logT("CarPlayMenu: HUD: worker thread failed");
  if (pthread_create(&t, 0, cpHomeWatch, 0) != 0 && g_log)  // the media list's row "CarPlay Home" (cphome.h)
    logT("CarPlayMenu: HUD: CarPlay Home thread failed");
}
// ---- 1.4.9 (ghackt issue #13: 2018 F30 320i, 6WB with a windscreen HUD, HUD-only 1.4.7, "BMW 6WB cluster + HUD": nothing on the
// cluster or the HUD with either map app, guidance fine on the centre screen) ----------------------------------------------------------
// The handles are the cluster's choice when the BMW navigation creates its instances, which it does once, when the HMI starts. A HUD-only
// install draws from mm-ipod, which starts with each CarPlay connection, long after that: it never saw the set-up, and drew on the
// profile's handles (6WB: area 0x17, plane 0x1f/0x20), right for some 6WB clusters (issue #2) but not for others (an F30 6WB drew on a
// 126 x 77 picture with its own bar on 21/22, PR #13). The full plugin learns the set-up in the HMI and keeps it (hud_handles,
// hud_handles_2), which mm-ipod reads; the HUD-only menu runs in the HMI too, from its start, but did not listen. Now it does:
// learnSetup opens a MOST client of its own ("CarPlayHudSetup") that only listens (no call, no size question, no drawing: mm-ipod is the
// one sender), keeps every complete set-up it sees and logs it. mm-ipod uses the kept map at its next start (loadKept). The test switch
// hud_learn "0" leaves it off; a cluster 'kombi' install has nothing to learn.
u32 g_setupSince, g_setupGot;
bool g_setupSaid;
void setupStep(u32 now) {  // once a second: what the DSI thread learnt is kept (and said); 2 min without any set-up said once
  for (int sl = 0; sl < 2; sl++) {
    int v = g_learnt[sl];
    if (!v)
      continue;
    g_learnt[sl] = 0;
    hudh::Map m = g_learntMap[sl];
    g_setupGot++;
    if (fixedHandles()) {  // v1.6.03: not kept on a 6WB (fixed handles)
      logMap("HUD-only: the navigation's set-up seen, not kept (fixed 6WB handles)", m, "v1.6.03");
      continue;
    }
    saveMap(sl, m);
    char head[64];
    snprintf(head, sizeof head, "HUD-only: handles on 82/%02x kept for mm-ipod", instOf(sl));
    logMap(head, m, v == 2 ? "from the navigation's set-up, frames 11-13, untried" : "from the navigation's set-up");
  }
  if (!g_setupSaid && !g_setupGot && now - g_setupSince > 120000) {
    g_setupSaid = true;
    if (g_log)
      logT(g_registered ? "CarPlayMenu: HUD-only: no set-up of the BMW navigation seen in 2 min: mm-ipod keeps the handles it has "
                           "(hud_handles, or the profile)"
                         : "CarPlayMenu: HUD-only: not registered with the MOST service after 2 min: no set-up learnt");
  }
}
void *setupThread(void *) {
  g_setupSince = nowMs();
  for (;;) {
    usleep(1000000);
    setupStep(nowMs());
  }
  return 0;
}
void learnSetup() {
  if (g_started)
    return;
  u32 off = 1;
  if (readNums("hud_learn", &off, 1) == 1 && off == 0) {
    if (g_log)
      logT("CarPlayMenu: HUD-only: hud_learn 0: the navigation's set-up is not learnt");
    return;
  }
  if (kombiOnly()) {
    if (g_log)
      logT("CarPlayMenu: HUD-only: cluster 'kombi': no MOST set-up to learn");
    return;
  }
  g_started = true;
  g_listenOnly = true;
  readCar();  // v1.6.03: a 6WB car type keeps nothing (fixedHandles)
  if (!dsiOpen()) {
    if (g_log)
      logT("CarPlayMenu: HUD-only: MOST client not started: the navigation's set-up is not learnt");
    return;
  }
  int t;
  if (pthread_create(&t, 0, setupThread, 0) != 0) {
    if (g_log)
      logT("CarPlayMenu: HUD-only: set-up thread failed");
    return;
  }
  if (g_log)
    logT("CarPlayMenu: HUD-only: listening for the BMW navigation's HUD set-up (handles for mm-ipod; nothing is sent)");
}
// Switches the drawing on/off; off only makes the thread clear the HUD.
// v1.6: the owner's Tests folder: the pixel test picture on both terminals. Asked through the test channel (kCmd), not a flag
// here: with the HUD-only menu (6WB + HUD, librghook) the drawing runs in mm-ipod, and this process only listens (car log
// 2026-12-04: three presses, nothing drawn). Whichever process runs the worker reads the file at its next step.
void testAsk(const char *ask, u32 n) {  // v1.6.02/03: a test for the worker in mm-ipod, through the test channel
  // v1.6.02 car log (2026-12-04): written to a temporary name and renamed, it never got there: /dev/shmem takes no rename on the
  // car. Written in place, in one write (the worker reads it whole, or not yet)
#if defined(O_CREAT)
  int fd = open(kCmd, O_WRONLY | O_CREAT | O_TRUNC, 0666);
#elif defined(__arm__)
  int fd = open(kCmd, 0x301 /* QNX: O_WRONLY | O_CREAT | O_TRUNC */, 0666);
#else
  int fd = open(kCmd, 0x241 /* the tests' host (Linux): O_WRONLY | O_CREAT | O_TRUNC */, 0666);
#endif
  bool ok = fd >= 0 && write(fd, ask, n) == (long)n;
  if (fd >= 0)
    close(fd);
  if (!ok)
    logT("CarPlayMenu: HUD: test channel cannot be written: test not asked");
  else
    logT("CarPlayMenu: HUD: test asked through the test channel (the worker in mm-ipod runs it)");
}
void pixelTest() {
  static const char kAsk[] = "pxtest\n";
  testAsk(kAsk, sizeof kAsk - 1);
}
void barRange() {  // v1.6.07
  static const char kAsk[] = "barrange\n";
  testAsk(kAsk, sizeof kAsk - 1);
}
void barTest() {  // v1.6.03
  static const char kAsk[] = "bartest\n";
  testAsk(kAsk, sizeof kAsk - 1);
}
void enable(bool on) {
  g_enabled = on ? 1 : 0;
  if (on)
    start();
}

}  // namespace hud
