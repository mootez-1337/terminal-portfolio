---
title: "SSL CTF 2026 — pdnsw_crypto"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "crypto", "rsa", "franklin-reiter", "polynomial-gcd"]
excerpt: "Two e=3 ciphertexts of two linearly-related messages under the same modulus — a textbook Franklin–Reiter related-message attack via polynomial GCD, no factoring needed."
---

> **SSL CTF 2026 · Crypto · medium · 200 pts**

## Summary

Two RSA ciphertexts (`e = 3`, same `n`) of linearly-related messages: `c1 = m^3` and `c2 = (m·256^padlen + pad)^3`. That is exactly **Franklin–Reiter**: a polynomial GCD over `Z_n` recovers `m` without factoring `n`.

## Solution

### Step 1: Franklin–Reiter via polynomial GCD over Z_n

Both `f1(x) = x^3 − c1` and `f2(x) = (a·x + pad)^3 − c2` (with `a = 256^padlen`) have `x = m` as a root mod `n`; their GCD is linear, `x − m`.

```python
#!/usr/bin/env python3
import json
d = json.load(open("chal.json"))
n, e = int(d["n"],16), d["e"]
c1, c2 = int(d["c1"],16), int(d["c2"],16)
pad, padlen = int(d["pad_hex"],16), len(d["pad_hex"])//2
assert e == 3
a = pow(256, padlen, n)

def polymod(x, m):
    x = x[:]
    while len(x) >= len(m):
        if x[0] == 0: x.pop(0); continue
        f = (x[0]*pow(m[0],-1,n)) % n
        for i in range(len(m)): x[i] = (x[i]-f*m[i]) % n
        x.pop(0)
    while x and x[0] == 0: x.pop(0)
    return x or [0]

def polygcd(x, y):
    while not (len(y)==1 and y[0]==0): x, y = y, polymod(x, y)
    return x

f1 = [1,0,0,(-c1)%n]
f2 = [pow(a,3,n),(3*a*a*pad)%n,(3*a*pad*pad)%n,(pow(pad,3,n)-c2)%n]
g = polygcd(f1, f2)
m = (-g[1]*pow(g[0],-1,n)) % n
msg = m.to_bytes((m.bit_length()+7)//8,"big")
print(msg[:msg.index(b'}')+1].decode())
```

![Terminal: the polynomial-GCD solver returns a linear gcd and recovers SSL_CTF{tw0_b4ckups_1_p0ly_gcd_0_s3cr3ts_l3ft}.](/ctf/ssl-ctf/pdnsw_crypto/solve.png)

## Flag

```
SSL_CTF{tw0_b4ckups_1_p0ly_gcd_0_s3cr3ts_l3ft}
```

## Files

- [chal.json](/ctf/ssl-ctf/pdnsw_crypto/chal.json)
- [solve.py](/ctf/ssl-ctf/pdnsw_crypto/solve.py)
