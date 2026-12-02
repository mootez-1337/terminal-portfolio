---
title: "SSL CTF 2026 — warrior (attempt)"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "reverse", "elbrus-e2k", "emulation", "sha256", "unsolved"]
excerpt: "An ELF with its machine spoofed to x86-64 is really MCST Elbrus (E2K). I reversed the whole licence pipeline and proved the flag starts with SSL_CTF{ — but never reproduced the real decrypt seed under emulation."
---

> **SSL CTF 2026 · Reverse (Elbrus E2K) · hard · unsolved — attempt notes**

*"Who are you, warrior? How did they even launch you?"*

## Summary

`unknown_system` is a static **MCST Elbrus (E2K)** ELF with `e_machine` spoofed to x86-64. It's a licence checker that derives a key internally, SHA-256-compares it, then uses it to decrypt an embedded blob into the flag. The full pipeline was reversed and the flag format was *proven* (`targetB == SHA256("SSL_CTF{")`), but the exact seed that decrypts the blob was never produced under `qemu-e2k`.

## What I established

**Architecture / "how they launched you".** `e_machine = 62` is fake; the real arch is `EM_MCST_ELBRUS (175)`. Patching it makes a valid E2K ELF that runs under `qemu-e2k`. `bitrev.bin` is the bit-reversed twin; `test_host` is a coreutils `ls` decoy. `.rodata` holds a decoy `FLAG{I_h@v3_3G_S0_M@yb3_LTE?}`.

**Program logic** (OpenE2K binutils `objdump`):

1. `0x12c00` derives an 8-byte **preimage** via IP-relative helpers (`rrd %ip`) + constants, and writes `targetA = SHA256(preimage)`.
2. First check `0x13168`: `memcmp(SHA256(user_preimage), targetA, 32)`.
3. On match: `seed = SHA256(preimage)`, `S = SHA256^0x80000(seed)`, then `out[i] = blob[i] ^ SHA256(S ‖ u64le(i))[i & 0x1f]` for 96 bytes (blob @ `0x1a9200`).
4. Final check `0x134b0`: `SHA256(out[0:8]) == targetB`; on match the success path prints `out`.

**The decisive proof** — the flag *is* `out`, and it starts with `SSL_CTF{`:

```python
import hashlib
targetB = bytes.fromhex("7c3ae142f1986bb53936784820ef06b298020a6ac552b15e6cf7e0287813402a")
assert hashlib.sha256(b"SSL_CTF{").digest() == targetB   # True
```

The 96-byte decrypt model was also calibrated exactly against a live `(seed, out)` pair read from `qemu-e2k` via gdbstub.

## Where it stalled

Under `qemu-e2k` the derivation is self-consistent (`internal dr0 = 0x22c1720dd688b8c1`, `targetA = 9ea6…`) and the key `22c1720dd688b8c1` passes the first `memcmp` — but decrypting the blob with that seed fails the `SHA256(out[0:8]) == targetB` check. The embedded blob was produced with a seed the emulator's run doesn't reproduce (the real "launch" environment), consistent with the challenge's taunt. **Flag not recovered; proven to start with `SSL_CTF{`.**

## Files

- [bitrev.bin](/ctf/ssl-ctf/warrior/bitrev.bin)
- [test_host](/ctf/ssl-ctf/warrior/test_host)
- [unknown_system](/ctf/ssl-ctf/warrior/unknown_system)
