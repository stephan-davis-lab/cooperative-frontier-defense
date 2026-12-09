#!/usr/bin/env python3
"""Verify SHA-256 checksum manifest. Only checks bytes in the current directory tree."""
from pathlib import Path
import hashlib, sys
root = Path(__file__).resolve().parents[1]
manifest = root / 'checksums' / 'SHA256SUMS.txt'
errors = []
n = 0
for line in manifest.read_text(encoding='utf8').splitlines():
    if not line.strip() or line.lstrip().startswith('#'):
        continue
    expect, sep, rel = line.partition('  ')
    if not sep or len(expect) != 64 or not all(x in '0123456789abcdef' for x in expect):
        errors.append('invalid manifest entry')
        continue
    f = root / rel
    if not f.is_file(): errors.append('missing: '+rel)
    elif hashlib.sha256(f.read_bytes()).hexdigest() != expect: errors.append('mismatch: '+rel)
    n += 1
print(f'Checksum verification: {n-len(errors)}/{n} OK')
for e in errors: print('ERROR:',e,file=sys.stderr)
sys.exit(bool(errors))
