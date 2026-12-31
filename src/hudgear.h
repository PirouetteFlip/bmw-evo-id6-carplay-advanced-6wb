// ---- v3.0: the gear and the driving mode on the HUD (Setup > 6WB cluster + HUD > Gear on the HUD) ----
// The gear: MOST Vehicle 05/00 fkt 228, asked (Get) every second while the option is on; its first byte 1 N, 2 R, 3 P, 4..14 a
// forward gear (the gear = the value - 4). The idea and the values from 서울ll뮈헴's Wide View (shinjy0720, used with his
// permission; no code taken: written here).
// The driving mode: 05/00 fkt C73's first byte (03 COMFORT, 04 SPORT, 05 SPORT+, 07 ECO PRO), asked with 228; shown in the gear's
// place for 5 s after it changed.
// S and M (only with "Gear, S/M and driving mode"): read, never written, through the head unit's MOST diagnosis tunnel: a Set of
// 06/f0 fkt 050 [63 f0 31 01 0f 0b <ecu> <len 2 bytes> <UDS>], the answer its status [f0 63 71 01 0f 0b <ecu> <len 2 bytes> <UDS
// answer>] ([f0 63 7f 31 78]: still working), on the node that has 06/f0 in the registry, else 05/00's. The UDS questions are
// ReadDataByIdentifier (22) alone: the gear lever's D5AD (ECU 0x5E), the paddles DA24 (0x40), the gearbox's DA20 and 430A (0x18).
// Where the tunnel does not answer, D shows. Another program that asks the car through the same tunnel may not get its values.
// Nothing is shown once 228 has not come for 3 s.

volatile u16 g_vehDev, g_tunReg;  // 05/00's node; 06/f0's (the diagnosis tunnel) (the registry)
volatile u32 g_gearSm, g_gearSmMs;  // 1 S, 2 M, 0 D (the lever not in the S / M gate); when read
volatile bool g_gearThread;
volatile u32 g_tunSeq, g_tunN;
u8 g_tunAns[96];
volatile u32 g_gearLines;
volatile u32 g_modeRaw, g_modeShowAt;  // C73's first byte (0: none yet); when it changed (0: not shown)
// a new gear (228) counted (gearEvent); the gear before it, shown till S / M is known for the new one (at most kGearHoldMs)
volatile u32 g_gearChg, g_gearPrev, g_gearPendMs;
const u32 kGearHoldMs = 400;
u16 g_tunNode;
volatile u32 g_da20, g_da20Ms;  // the gearbox's DA20 second byte (the M gear the cluster shows; 0 in D), when read

void gearLog(const char *s) {
  char m[400];
  snprintf(m, sizeof m, "CarPlayMenu: HUD: v3.0 gear: %s", s);
  logT(m);
}
// the registry (hud.h onData): 05/00's node and 06/f0's
void gearRegistry(u16 key, u16 dev) {
  if (key == 0x0500 && !g_vehDev)
    g_vehDev = dev;
  if (key == 0x06f0 && !g_tunReg)
    g_tunReg = dev;
}
const char *gearName(u32 v) {
  return v == 1 ? "N" : v == 2 ? "R" : v == 3 ? "P" : v >= 4 && v <= 14 ? "forward" : "not known";
}
const char *smName(u32 sm) {
  return sm == 1 ? "S" : sm == 2 ? "M" : "D";
}
// every MOST message of 05/00 and 06/f0 (hud.h onData)
void gearMsg(u16 src, u8 fb, u8 inst, u16 fkt, u8 op, const u8 *d, u32 n) {
  if (fb == 0x06 && inst == 0xf0 && fkt == 0x050) {
    u32 k = n < sizeof g_tunAns ? n : sizeof g_tunAns;
    memcpy(g_tunAns, d, k);
    g_tunN = k;
    g_tunSeq++;
    return;
  }
  if (fb != 0x05 || src == g_self)
    return;
  if (fkt == 0xC73 && op == 0xC && n >= 1) {  // the driving mode
    u32 v = d[0], o = g_modeRaw;
    if (o && v != o) {
      u32 t = nowMs();
      g_modeShowAt = t ? t : 1;
    }
    if (v != o && g_gearLines < 400) {
      g_gearLines++;
      char m[120];
      snprintf(m, sizeof m, "05/00 C73 = %02x: %s%s", v, v == 3 ? "COMFORT" : v == 4 ? "SPORT" : v == 5 ? "SPORT+" : v == 7 ? "ECO PRO" : "not known",
               o ? ", shown 5 s" : " (the first: not shown)");
      gearLog(m);
    }
    g_modeRaw = v;
  }
  if (fkt == 0x228 && op == 0xC && n >= 1) {
    u32 v = d[0];
    if ((v != g_gearRaw || !g_gearMs) && g_gearLines < 400) {
      g_gearLines++;
      char m[120];
      if (v >= 4 && v <= 14)
        snprintf(m, sizeof m, "05/00 228 = %u: forward, gear %u", v, v - 4);
      else
        snprintf(m, sizeof m, "05/00 228 = %u: %s", v, gearName(v));
      gearLog(m);
    }
    u32 t = nowMs();
    u32 o = g_gearRaw;
    // a new forward gear while the tunnel is known: the old number stays up to kGearHoldMs, till the thread has looked at
    // S / M for it (gearEvent), so the number and the letter change in one picture
    if (v != o && g_gearMs && o >= 4 && o <= 14 && v >= 4 && v <= 14 && g_tunNode && g_bgOn && g_optGear == 2) {
      g_gearPrev = o;
      g_gearPendMs = t ? t : 1;
    }
    if (v != o)
      g_gearChg++;
    g_gearRaw = v;
    g_gearMs = t ? t : 1;
  }
}
// the gear to show: letter 0..5 = P R N D S M, num 0 none; false: nothing known (228 not seen for 3 s)
bool gearNow(int &letter, u32 &num) {
  u32 t = g_gearMs, now = nowMs();
  num = 0;
  if (!t || now - t > 3000)
    return false;
  u32 pm = g_gearPendMs;
  u32 v = pm && now - pm < kGearHoldMs ? g_gearPrev : g_gearRaw;
  if (v == 1)
    letter = 2;
  else if (v == 2)
    letter = 1;
  else if (v == 3)
    letter = 0;
  else if (v >= 4 && v <= 14) {
    u32 st = g_gearSmMs, sm = st && now - st < 3000 ? g_gearSm : 0;
    letter = sm == 1 ? 4 : sm == 2 ? 5 : 3;
    num = v - 4 <= 9 ? v - 4 : 0;
    // in M the gear the cluster shows: the one chosen by the paddles, which goes back to the real one when the gearbox does not
    // take it. D and S: the real one
    u32 da = g_da20, dt = g_da20Ms;
    if (letter == 5 && da >= 1 && da <= 9 && dt && now - dt < 2000)
      num = da;
  } else
    return false;
  return true;
}
// the driving mode to show: 0 SPT, 1 SPT+, 2 ECO, 3 CMF (bg::kMode); -1 none (5 s after its change, or not known)
int modeNow() {
  u32 a = g_modeShowAt;
  if (!a || nowMs() - a >= 5000)
    return -1;
  u32 v = g_modeRaw;
  return v == 4 ? 0 : v == 5 ? 1 : v == 7 ? 2 : v == 3 ? 3 : -1;
}
u32 gearKey() {  // what shows now, for the redraws; 0: nothing (the option off, or the car's gear not seen)
  if (!g_optGear)
    return 0;
  int l;
  u32 n;
  u32 k = gearNow(l, n) ? 1u + (u32)l * 16u + n : 0;
  return k | (u32)(modeNow() + 1) << 8;
}
// ---- asking the ECUs ----
// the tunnel: 1 answered (val), -1 the ECU refused (nrc), -2 the tunnel refused (nrc), 0 no answer, -3 not sent
int tunAsk0(u16 node, u8 ecu, u16 did, u8 *val, u32 cap, u32 *vn, u8 *nrc, u32 waitMs) {
  if (!node)
    return -3;
  u8 q[12] = { 0x63, 0xf0, 0x31, 0x01, 0x0f, 0x0b, ecu, 0x00, 0x03, 0x22, (u8)(did >> 8), (u8)did };
  u32 s0 = g_tunSeq;
  if (!send(node, 0x06, 0xf0, 0x050, 0 /* Set */, q, 12, g_tx))
    return -3;
  u32 t0 = nowMs();
  while (nowMs() - t0 < waitMs) {
    if (g_tunSeq == s0) {
      usleep(10000);
      continue;
    }
    s0 = g_tunSeq;
    u8 a[96];
    u32 an = g_tunN;
    memcpy(a, g_tunAns, an);
    if (an >= 5 && a[2] == 0x7f && a[3] == 0x31) {
      if (a[4] == 0x78) {  // still working
        t0 = nowMs();
        continue;
      }
      *nrc = a[4];
      return -2;
    }
    if (an < 9 || a[2] != 0x71 || a[6] != ecu)
      continue;
    const u8 *u = a + 9;
    u32 un = (u32)a[7] << 8 | a[8];
    if (un > an - 9)
      un = an - 9;
    if (un >= 3 && u[0] == 0x7f && u[1] == 0x22) {
      if (u[2] == 0x78) {
        t0 = nowMs();
        continue;
      }
      *nrc = u[2];
      return -1;
    }
    if (un >= 3 && u[0] == 0x62 && u[1] == (u8)(did >> 8) && u[2] == (u8)did) {
      u32 k = un - 3 < cap ? un - 3 : cap;
      memcpy(val, u + 3, k);
      *vn = k;
      return 1;
    }
  }
  return 0;
}
// what we ask now and how long the answer took
volatile u32 g_askAt, g_askMs;
volatile u8 g_askEcu;
volatile u16 g_askDid;
int tunAsk(u16 node, u8 ecu, u16 did, u8 *val, u32 cap, u32 *vn, u8 *nrc, u32 waitMs) {
  g_askEcu = ecu;
  g_askDid = did;
  u32 t0 = nowMs();
  g_askAt = t0 ? t0 : 1;
  int r = tunAsk0(node, ecu, did, val, cap, vn, nrc, waitMs);
  g_askMs = nowMs() - t0;
  g_askAt = 0;
  return r;
}
// ---- S: the gear lever's D5AD ----
// the node that answers (1 found; none: again 30 s later): 06/f0's in the registry, else 05/00's
volatile u32 g_smWayMs;
bool smFind() {
  u32 now = nowMs();
  if (g_tunNode)
    return true;
  if (g_smWayMs && now - g_smWayMs < 30000)
    return false;
  g_smWayMs = now ? now : 1;
  u8 v[8], nrc = 0;
  u32 vn = 0;
  u16 nodes[2] = { g_tunReg, g_vehDev };
  for (int i = 0; i < 2; i++) {
    if (!nodes[i] || (i && nodes[1] == nodes[0]))
      continue;
    int r = tunAsk(nodes[i], 0x5E, 0xD5AD, v, sizeof v, &vn, &nrc, 800);
    if (r == 1 || r == -1) {
      g_tunNode = nodes[i];
      char m[120];
      snprintf(m, sizeof m, "S: the gear lever answers through the MOST tunnel (06/f0 at %04x)", nodes[i]);
      gearLog(m);
      return true;
    }
  }
  gearLog("S: the MOST tunnel does not reach the gear lever: shown as D; tried again in 30 s");
  return false;
}
// S and M:
// - the lever in D (D5AD not 02 / 07 / 08): DA20's second byte not 0 = M for a while (a paddle in D), else D.
// - in the S / M gate: S from going in; M from the first tap (D5AD 07 / 08, DA24 05 / 06 a paddle) until it leaves the gate. 430A
//   (the time in M, seconds) counting = M (a missed tap); standing 3.5 s with no tap for 4 s = S.
// Asked when the gear changes, not all the time, so the tunnel is mostly free:
// - every 0.5 s in a forward gear: the lever alone.
// - a new gear: in D, DA20 at once; in the gate (still S) the lever and the paddles at once, else 430A now and 1.2 s later.
// - backups: DA20 every 2 s in D, 430A every 3 s in the gate, paused kBusyMs while the tunnel answers slowly (over kSlowMs), not at
//   all, or busy (NRC 21): something else is using it.
volatile u32 g_gateIn, g_gateM, g_tapMs, g_m430a, g_m430aMs, g_m430aOk;
volatile u32 g_busyUntil, g_busyN, g_chk430At, g_chk430From;
const u32 kSlowMs = 300, kBusyMs = 3000;
void smPut(u32 sm, const char *why) {
  if (sm != g_gearSm && g_gearLines < 2000) {
    g_gearLines++;
    char m[160];
    snprintf(m, sizeof m, "S / M: %s -> %s (%s)", smName(g_gearSm), smName(sm), why);
    gearLog(m);
  }
  g_gearSm = sm;
  u32 t = nowMs();
  g_gearSmMs = t ? t : 1;
}
bool tunBusy() {
  u32 b = g_busyUntil;
  return b && nowMs() - b > 0x80000000u ? true : false;  // now before b
}
bool tunRead(u8 ecu, u16 did, u8 *v, u32 cap, u32 *vn) {
  u8 nrc = 0;
  int r = tunAsk(g_tunNode, ecu, did, v, cap, vn, &nrc, 800);
  if (r == 0 || g_askMs > kSlowMs || (r < 0 && nrc == 0x21)) {
    u32 t = nowMs() + kBusyMs;
    g_busyUntil = t ? t : 1;
    if (g_busyN++ < 100) {
      char m[160];
      snprintf(m, sizeof m, "S / M: the tunnel %s (%02x %04x, %u ms): the backup questions paused %u s",
               r == 0 ? "did not answer" : r < 0 && nrc == 0x21 ? "is busy (NRC 21)" : "answered slowly", ecu, did, g_askMs, kBusyMs / 1000);
      gearLog(m);
    }
  }
  return r == 1;
}
u32 be32of(const u8 *a) {
  return ((u32)a[0] << 24) | ((u32)a[1] << 16) | ((u32)a[2] << 8) | a[3];
}
bool read430(u32 &c) {
  u8 a[8];
  u32 an = 0;
  if (!tunRead(0x18, 0x430A, a, sizeof a, &an) || an < 4)
    return false;
  c = be32of(a);
  return true;
}
// the lever (D5AD), every 0.5 s and at a new gear in the gate; false: no answer
bool smLever(bool &gate, bool &tap) {
  u8 v[8];
  u32 vn = 0;
  static u32 misses;
  if (!tunRead(0x5E, 0xD5AD, v, sizeof v, &vn) || vn < 2) {
    if (++misses >= 6) {  // 6 times without an answer: the node again from the start
      misses = 0;
      g_tunNode = 0;
      gearLog("S: no answer 6 times: looking for the tunnel again");
    }
    return false;
  }
  misses = 0;
  gate = v[1] == 0x02 || v[1] == 0x07 || v[1] == 0x08;
  tap = v[1] == 0x07 || v[1] == 0x08;
  return true;
}
bool daRead(u32 &da) {
  u8 a[8];
  u32 an = 0;
  if (!tunRead(0x18, 0xDA20, a, sizeof a, &an) || an < 2)
    return false;
  da = a[1];
  u32 t = nowMs();
  g_da20Ms = t ? t : 1;
  if (da != g_da20 && g_gearLines < 2000) {
    g_gearLines++;
    char m[100];
    snprintf(m, sizeof m, "M: the gear shown (EGS DA20) %u -> %u, the real one %u", g_da20, da, g_gearRaw >= 4 && g_gearRaw <= 14 ? g_gearRaw - 4 : 0);
    gearLog(m);
  }
  g_da20 = da;
  return true;
}
void smD(const char *why0) {  // in D: DA20
  u32 da;
  if (!daRead(da))
    return;
  smPut(da ? 2 : 0, da ? "D, a paddle: EGS DA20 not 0" : why0);
}
// the lever's answer: in or out of the gate, a tap
void smGate(bool gate, bool tap, const char *how) {
  u32 now = nowMs();
  if (!gate) {
    if (g_gateIn) {
      g_gateIn = 0;
      smD("the lever in D");
    } else
      smPut(g_gearSm == 2 && g_da20 ? 2 : 0, "the lever in D");
    return;
  }
  const char *why = 0;
  if (!g_gateIn) {
    g_gateIn = 1;
    g_gateM = 0;
    g_m430aOk = 0;
    g_chk430At = 0;
    why = "the lever in the S / M gate";
    u32 c;
    if (read430(c)) {
      g_m430a = c;
      g_m430aMs = now;
      g_m430aOk = 1;
    }
  }
  if (tap) {
    g_gateM = 1;
    g_tapMs = now;
    why = how;
  }
  smPut(g_gateM ? 2 : 1, why ? why : g_gateM ? "M" : "S");
}
// a new gear (228): what S / M is for it
void gearEvent() {
  bool gate = g_gateIn != 0, tap = false;
  if (!gate) {
    smD("the lever in D");
  } else if (!g_gateM) {
    if (smLever(gate, tap) && (!gate || tap)) {
      smGate(gate, tap, "the lever tapped (GWS D5AD 07 / 08) as the gear changed");
    } else if (gate) {
      u8 a[8];
      u32 an = 0;
      if (tunRead(0x40, 0xDA24, a, sizeof a, &an) && an >= 1 && (a[0] == 0x05 || a[0] == 0x06)) {
        g_gateM = 1;
        g_tapMs = nowMs();
        smPut(2, "a paddle (BDC DA24) as the gear changed");
      } else {
        u32 c;
        if (read430(c)) {  // S changes gears by itself too: the time in M tells, now and 1.2 s later
          g_chk430From = c;
          u32 t = nowMs() + 1200;
          g_chk430At = t ? t : 1;
        }
        smPut(1, "S");
      }
    }
  }
  g_gearPendMs = 0;  // the number with the letter
}
// 430A: the check 1.2 s after a new gear in S, and the backup every 3 s in the gate
void sm430(bool check) {
  u32 c, now = nowMs();
  if (!read430(c))
    return;
  if (check) {
    g_chk430At = 0;
    if (c != g_chk430From && !g_gateM) {
      g_gateM = 1;
      smPut(2, "the time in M counts (EGS 430A, 1.2 s after the gear)");
    }
  } else if (!g_m430aOk || c != g_m430a) {
    if (g_m430aOk && !g_gateM) {
      g_gateM = 1;
      smPut(2, "the time in M counts (EGS 430A)");
    }
  } else if (g_gateM && now - g_m430aMs >= 3500 && now - g_tapMs > 4000) {
    g_gateM = 0;
    smPut(1, "the time in M stands (EGS 430A)");
  }
  if (!g_m430aOk || c != g_m430a) {
    g_m430a = c;
    g_m430aMs = now;
    g_m430aOk = 1;
  }
}
// ---- the thread: 228 and C73 every second while the option is on; S / M in a forward gear ----
void *gearThread(void *) {
  u32 lastGet = 0, lastLever = 0, lastBack = 0, lastDa = 0, chg = g_gearChg;
  for (;;) {
    u32 now = nowMs();
    if (!g_bgOn || !g_optGear) {
      g_gateIn = g_gateM = g_gearPendMs = 0;
      g_chk430At = 0;
      usleep(250000);
      continue;
    }
    if (!lastGet || now - lastGet >= 1000) {
      lastGet = now ? now : 1;
      u16 v = g_vehDev;
      if (v) {
        send(v, 0x05, 0x00, 0x228, 1 /* Get */, 0, 0, g_tx);
        send(v, 0x05, 0x00, 0xC73, 1, 0, 0, g_tx);
      }
    }
    u32 gr = g_gearRaw;
    bool fwd = g_gearMs && now - g_gearMs < 3000 && gr >= 4 && gr <= 14;
    if (g_optGear != 2 || !fwd || !smFind()) {
      if (g_optGear != 2)
        g_gateIn = g_gateM = 0, g_chk430At = 0;
      g_gearPendMs = 0;
      chg = g_gearChg;
      usleep(50000);
      continue;
    }
    if (g_gearChg != chg) {  // a new gear: at once
      chg = g_gearChg;
      gearEvent();
      continue;
    }
    if (g_chk430At && now - g_chk430At < 0x80000000u) {  // 1.2 s after a new gear in S
      sm430(true);
      continue;
    }
    if (g_gearSm == 2 && !tunBusy() && now - lastDa >= 400) {  // in M: the paddles change the gear shown without a new real one
      lastDa = now;
      if (g_gateIn) {
        u32 da;
        daRead(da);
      } else
        smD("the lever in D");
      continue;
    }
    if (now - lastLever >= 500) {
      lastLever = now;
      bool gate, tap;
      if (smLever(gate, tap))
        smGate(gate, tap, "the lever tapped (GWS D5AD 07 / 08)");
      continue;
    }
    if (!tunBusy() && now - lastBack >= (g_gateIn ? 3000u : 2000u)) {
      lastBack = now;
      if (g_gateIn)
        sm430(false);
      else
        smD("the lever in D");
      continue;
    }
    usleep(20000);
  }
  return 0;
}
void gearStart() {  // the worker, every tick
  if (g_gearThread || !g_bgOn || !g_optGear)
    return;
  g_gearThread = true;
  int t;
  if (pthread_create(&t, 0, gearThread, 0) != 0)
    gearLog("no thread");
}
