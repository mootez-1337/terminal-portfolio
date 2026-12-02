---
title: "SSL CTF 2026 — shadow (attempt)"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "crypto", "coding-theory", "syndrome-decoding", "isd", "unsolved"]
excerpt: "Syndrome decoding: find a weight-15 error for a 256×512 parity-check matrix, hash the positions into a keystream. Method understood end-to-end; the Prange/ISD search just didn't converge in time."
---

> **SSL CTF 2026 · Crypto · medium · unsolved — attempt notes**

## Summary

Given a `256 × 512` binary parity-check matrix `H` and syndrome `s`, find a weight-15 error vector `e` with `H·e = s`. The positions of the ones feed a SHA-256 keystream that XOR-decrypts the ciphertext. Method fully understood; the probabilistic decoding search didn't land in the time/CPU available.

## The task (`instance.txt`)

```
n 512   k 256   w 15
answer = positions of ones (0-based, ascending)
key    = sha256("p0,p1,...,p14")
stream = sha256(key || b'|' || counter_le32) blocks
plaintext = ct XOR stream
```

## Approach: Prange information-set decoding

Weight 15 of 512 is far too large to brute directly, so use ISD: permute columns, Gaussian-eliminate `H`, check whether the residual syndrome already has weight ≤ 15 on the free columns; re-permute on failure. Each try succeeds with probability ≈ `1/32768`, so thousands of iterations are expected — `solve.py` bit-packs `H` into `uint64[256][8]` and runs the loop. On success:

```python
import hashlib
positions = sorted(found)
key = hashlib.sha256(",".join(map(str,positions)).encode()).digest()
stream = b"".join(hashlib.sha256(key+b"|"+i.to_bytes(4,"little")).digest()
                  for i in range((len(ct)+31)//32))
print(bytes(a^b for a,b in zip(ct, stream)))   # -> SSL_CTF{...}
```

## Where it stalled

Plain Prange is probabilistic and was sharing CPU with other jobs, so it hadn't hit a weight-15 solution before the window closed. The fix is a smarter/faster ISD (Stern's algorithm) or a C rewrite — no conceptual blocker. Flag not recovered.

## Files

- [instance.txt](/ctf/ssl-ctf/shadow/instance.txt)
- [solve.py](/ctf/ssl-ctf/shadow/solve.py)
