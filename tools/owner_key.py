#!/usr/bin/env python3
"""CPA_own v1.6: make a new owner key (src/cpdiag.c).

  python3 tools/owner_key.py <VIN> <key file out> [src/owner_hash.inc]

Writes the key file (CPA_OWNER 1, a random 64-hex-digit secret, the VIN) and the secret's SHA-256 as the C bytes cpdiag.c includes.
The key file holds the car's VIN: write it outside the repository (git ignores *.key). A new key replaces the old one (rebuild).
"""
import hashlib, secrets, sys

vin, out = sys.argv[1].strip().upper(), sys.argv[2]
inc = sys.argv[3] if len(sys.argv) > 3 else 'src/owner_hash.inc'
if len(vin) != 17 or not vin.isalnum():
    sys.exit('the VIN must be 17 letters and digits')
secret = secrets.token_hex(32)
with open(out, 'w') as f:
    f.write(f'CPA_OWNER 1\nsecret {secret}\nvin {vin}\n')
h = hashlib.sha256(secret.encode()).digest()
with open(inc, 'w') as f:
    f.write('/* SHA-256 of the owner key\'s secret (tools/owner_key.py); the secret and the VIN are not in the repository */\n')
    for i in range(0, 32, 8):
        f.write('  ' + ', '.join(f'0x{b:02x}' for b in h[i:i + 8]) + ',\n')
print('key written; hash into', inc)
