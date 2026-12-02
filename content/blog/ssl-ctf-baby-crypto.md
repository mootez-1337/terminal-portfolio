---
title: "SSL CTF 2026 — baby-crypto"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "crypto", "rsa", "factordb", "oaep"]
excerpt: "An 829-bit RSA modulus already factored on factordb; the catch is the ciphertext is RSA-OAEP (SHA-256), not textbook RSA."
---

> **SSL CTF 2026 · Crypto · easy · 100 pts**

## Summary

RSA with an undersized 829-bit modulus that is already factored on [factordb](https://factordb.com). The one twist: the ciphertext is RSA-OAEP with SHA-256, so plain decryption returns garbage.

## Solution

### Step 1: Factor via factordb, rebuild the key, OAEP-decrypt

`openssl rsa -pubin -in public.pem -text -noout` shows an 829-bit modulus — far too small. factordb returns both primes, the private exponent follows, and OAEP/SHA-256 recovers the flag.

```python
#!/usr/bin/env python3
# pip install pycryptodome ; p,q from factordb.com
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Hash import SHA256

pub = RSA.import_key(open("public.pem", "rb").read())
n, e = pub.n, pub.e
p = 0  # <-- factordb factor 1
q = 0  # <-- factordb factor 2
assert p and q and p * q == n

d = pow(e, -1, (p - 1) * (q - 1))
key = RSA.construct((n, e, d, p, q))
ct = open("flag.enc", "rb").read()
print(PKCS1_OAEP.new(key, hashAlgo=SHA256).decrypt(ct).decode())
```

![Terminal: the solver rebuilds the key from the factordb primes and OAEP-decrypts to SSL_CTF{kn0wnf4ct0r5}.](/ctf/ssl-ctf/baby-crypto/solve.png)

## Flag

```
SSL_CTF{kn0wnf4ct0r5}
```

## Files

- [flag.enc](/ctf/ssl-ctf/baby-crypto/flag.enc)
- [private.pem](/ctf/ssl-ctf/baby-crypto/private.pem)
- [public.pem](/ctf/ssl-ctf/baby-crypto/public.pem)
