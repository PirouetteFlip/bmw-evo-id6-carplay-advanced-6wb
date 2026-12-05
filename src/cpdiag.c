/* libcpdiag.so — CPA_own v1.6: the owner check for owner-only features (none in v1.6.01: the key is checked and kept for later).
 * Built from src/reboot.c's HSFZ client (included with CPDIAG: no reset, no reboot constructor there). Read only: the one UDS
 * question it ever sends is ReadDataByIdentifier 0xF190 (the VIN) to the head unit (ECU 0x63) on its HSFZ port.
 *
 *   LD_PRELOAD=<plugin>/libcpdiag.so CPDIAG_ACT=<act> /bin/cat < /dev/null   (the installer): the constructor does <act>, says what
 *   it did on stderr and ends the process with its status (the host command never runs).
 *     vin      the head unit's VIN: "vin <17 characters>", status 0, else 1
 *     owner    CPDIAG_KEY=<file>: status 0 the owner's key and this car's VIN, 2 the owner's key and the VIN could not be read,
 *              1 no key, a wrong key, or another car's VIN
 *   From the plugin (dlopen, no CPDIAG_ACT: the constructor does nothing): cpdiag_owner(key file, log fd), same statuses.
 *
 * The owner's key (cpa_owner.key, kept by the owner, never in the repository): text lines "CPA_OWNER 1", "secret <64 hex digits>",
 * "vin <VIN>". Only the SHA-256 of the secret's 64 characters is here (owner_hash.inc, tools/owner_key.py); it cannot be turned
 * back into the secret. Tests: tests/test_cpdiag.py (built for this computer with CPREBOOT_HOST against a fake HSFZ server).
 */
#define CPDIAG
#include "reboot.c"

#ifndef CPREBOOT_HOST
extern long read(int, void *, unsigned long);
#endif

static const u8 kOwnerHash[32] = {
#ifdef CPDIAG_HASH_FILE /* host tests: a test key's hash */
#include CPDIAG_HASH_FILE
#else
#include "owner_hash.inc"
#endif
};

/* ---- SHA-256 (FIPS 180-4), no division ---- */
typedef unsigned int u32;
static const u32 kK[64] = {
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be,
  0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa,
  0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85,
  0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3,
  0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070, 0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f,
  0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2};
static u32 ror(u32 x, int n) { return x >> n | x << (32 - n); }
static void sha_block(u32 *h, const u8 *b) {
  u32 w[64];
  for (int i = 0; i < 16; i++)
    w[i] = (u32)b[4 * i] << 24 | (u32)b[4 * i + 1] << 16 | (u32)b[4 * i + 2] << 8 | b[4 * i + 3];
  for (int i = 16; i < 64; i++) {
    u32 s0 = ror(w[i - 15], 7) ^ ror(w[i - 15], 18) ^ w[i - 15] >> 3, s1 = ror(w[i - 2], 17) ^ ror(w[i - 2], 19) ^ w[i - 2] >> 10;
    w[i] = w[i - 16] + s0 + w[i - 7] + s1;
  }
  u32 a = h[0], bb = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
  for (int i = 0; i < 64; i++) {
    u32 t1 = hh + (ror(e, 6) ^ ror(e, 11) ^ ror(e, 25)) + ((e & f) ^ (~e & g)) + kK[i] + w[i];
    u32 t2 = (ror(a, 2) ^ ror(a, 13) ^ ror(a, 22)) + ((a & bb) ^ (a & c) ^ (bb & c));
    hh = g; g = f; f = e; e = d + t1; d = c; c = bb; bb = a; a = t1 + t2;
  }
  h[0] += a; h[1] += bb; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += hh;
}
static void sha256(const u8 *m, unsigned n, u8 *out) {
  u32 h[8] = {0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19};
  unsigned i = 0;
  for (; i + 64 <= n; i += 64)
    sha_block(h, m + i);
  u8 b[128];
  unsigned r = n - i;
  for (unsigned k = 0; k < r; k++)
    b[k] = m[i + k];
  b[r] = 0x80;
  unsigned tot = r + 1 + 8 <= 64 ? 64 : 128;
  for (unsigned k = r + 1; k < tot; k++)
    b[k] = 0;
  unsigned bits = n << 3;
  b[tot - 4] = (u8)(bits >> 24); b[tot - 3] = (u8)(bits >> 16); b[tot - 2] = (u8)(bits >> 8); b[tot - 1] = (u8)bits;
  sha_block(h, b);
  if (tot == 128)
    sha_block(h, b + 64);
  for (int k = 0; k < 8; k++) {
    out[4 * k] = (u8)(h[k] >> 24); out[4 * k + 1] = (u8)(h[k] >> 16); out[4 * k + 2] = (u8)(h[k] >> 8); out[4 * k + 3] = (u8)h[k];
  }
}

/* the head unit's VIN into vin (18 bytes): 1 read */
static int read_vin(char *vin) {
  vin[0] = 0;
  if (!load_socket()) {
    say("CarPlayMenu: owner: no socket library\n");
    return 0;
  }
  u8 cand[8][4];
  unsigned nc = 1;
  cand[0][0] = 127; cand[0][1] = 0; cand[0][2] = 0; cand[0][3] = 1;
  void *list = 0;
  if (so_getifaddrs && so_getifaddrs(&list) == 0) {
    for (struct ifa *i = (struct ifa *)list; i && nc < 8; i = i->next) {
      if (!i->addr || SA4_FAMILY(i->addr) != kAfInet)
        continue;
      const u8 *a = (const u8 *)i->addr + 4;
      if (a[0] == 127 || a[0] == 0)
        continue;
      for (int k = 0; k < 4; k++)
        cand[nc][k] = a[k];
      nc++;
    }
    if (so_freeifaddrs)
      so_freeifaddrs(list);
  }
  static u8 ans[64];
  for (unsigned c = 0; c < nc; c++) {
    int f = tcp_connect(cand[c], env_num("CPREBOOT_HSFZ_PORT", kPort), 1500);
    if (f < 0)
      continue;
    static const u8 q[3] = {0x22, 0xF1, 0x90};
    unsigned n = 0;
    u8 nrc = 0;
    int r = 0;
    g_outcap = sizeof ans;
    if (hsfz_send(f, q, 3))
      r = hsfz_answer(f, 0x22, ans, &n, 3, &nrc);
    g_outcap = 8;
    close(f);
    if (r == 1 && n >= 3 + 17 && ans[1] == 0xF1 && ans[2] == 0x90) {
      for (int i = 0; i < 17; i++)
        vin[i] = (char)ans[3 + i];
      vin[17] = 0;
      return 1;
    }
    if (r == -1)
      sayhex("CarPlayMenu: owner: VIN refused by the head unit (NRC 0x", nrc, ")\n");
  }
  say("CarPlayMenu: owner: the head unit's VIN could not be read\n");
  return 0;
}
static int ishex(char c) {
  return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F');
}
static int starts(const char *l, const char *p) {
  while (*p)
    if (*l++ != *p++)
      return 0;
  return 1;
}
/* the key file: 1 read (secret: its 64 hex characters, key_vin: the VIN it names) */
static int read_key(const char *path, char *secret, char *key_vin) {
  int fd = path ? open(path, 0) : -1;
  if (fd < 0)
    return 0;
  static char b[512];
  long n = read(fd, b, sizeof b - 1);
  close(fd);
  if (n <= 0)
    return 0;
  b[n] = 0;
  secret[0] = key_vin[0] = 0;
  int magic = 0;
  unsigned sl = 0;
  for (char *l = b; *l;) {
    if (starts(l, "CPA_OWNER 1"))
      magic = 1;
    if (starts(l, "secret ")) {
      sl = 0;
      while (sl < 64 && ishex(l[7 + sl])) {
        secret[sl] = l[7 + sl];
        sl++;
      }
      secret[sl] = 0;
    }
    if (starts(l, "vin ")) {
      unsigned j = 0;
      while (j < 17 && l[4 + j] > ' ') {
        key_vin[j] = l[4 + j];
        j++;
      }
      key_vin[j] = 0;
    }
    while (*l && *l != '\n')
      l++;
    if (*l)
      l++;
  }
  return magic && sl == 64;
}
/* 0 the key and the VIN match, 2 the key matches and the VIN could not be read, 1 not the owner's key or not this car */
static int owner_check(const char *path) {
  char secret[65], key_vin[18], vin[18];
  if (!read_key(path, secret, key_vin)) {
    say("CarPlayMenu: owner: no owner key\n");
    return 1;
  }
  u8 h[32];
  sha256((const u8 *)secret, 64, h);
  unsigned diff = 0;
  for (int i = 0; i < 32; i++)
    diff |= (unsigned)(h[i] ^ kOwnerHash[i]);
  if (diff) {
    say("CarPlayMenu: owner: the key is not the owner's\n");
    return 1;
  }
  if (!read_vin(vin)) {
    say("CarPlayMenu: owner: the key is the owner's; the car's VIN could not be read: allowed on the key alone\n");
    return 2;
  }
  for (int i = 0; i < 17; i++)
    if (vin[i] != key_vin[i]) {
      say("CarPlayMenu: owner: the key is the owner's, but for another car (VIN differs)\n");
      return 1;
    }
  say("CarPlayMenu: owner: the owner's key, and this car's VIN\n");
  return 0;
}

__attribute__((visibility("default"))) int cpdiag_owner(const char *key, int logfd) {
  g_sayfd = logfd;
  int r = owner_check(key);
  g_sayfd = 2;
  return r;
}

__attribute__((constructor)) static void cp_diag(void) {
  const char *a = getenv("CPDIAG_ACT");
  if (!a || !*a)
    return;  /* dlopen from the plugin */
  int st = 1;
  if (a[0] == 'v') {
    char vin[18];
    if (read_vin(vin)) {
      say("vin ");
      say(vin);
      say("\n");
      st = 0;
    }
  } else if (a[0] == 'o') {
    st = owner_check(getenv("CPDIAG_KEY"));
  }
  _exit(st);
}
