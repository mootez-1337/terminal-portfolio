---
title: "SSL CTF 2026 — baby-rev"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "reverse", "crackme", "xor"]
excerpt: "A static x86-64 crackme that permutes the input, XORs it with an 8-byte key, adds a 5-byte table, and compares against a stored target. Every table sits in .rodata, so the check inverts directly."
---

> **SSL CTF 2026 · Reverse · easy · 100 pts**

## Summary

A static x86-64 crackme validates a 20-character input with a reversible transform: permute the input, XOR with an 8-byte key, add a 5-byte table, compare against a stored target. All four tables live in `.rodata`, so the check inverts directly.

## Solution

### Step 1: Read the check out of the disassembly

`objdump -d -Mintel baby-rev` shows the per-character loop (`i = 0..19`):

```
movzx eax,[rbp+rax-0xc0]   ; c = input[perm[i]]
movzx eax,[rax+0x402070]   ; k = key[i % 8]
xor   [rbp-0x11],al        ; c ^= k
movzx eax,[rax+0x402078]   ; a = addv[i % 5]
add   [rbp-0x11],al        ; c += a
cmp   [rbp-0x11],al        ; c == target[i] ?
```

So `target[i] == ((input[perm[i]] ^ key[i%8]) + addv[i%5]) & 0xff`, with the four tables at `perm@0x402020`, `key@0x402070`, `addv@0x402078`, `target@0x402080`.

### Step 2: Invert it

`input[perm[i]] = ((target[i] - addv[i%5]) & 0xff) ^ key[i%8]`.

```python
#!/usr/bin/env python3
perm   = [3,10,17,4,11,18,5,12,19,6,13,0,7,14,1,8,15,2,9,16]
key    = [0x5a,0x13,0xc7,0x2e,0x91,0x44,0x0b,0xf2]
addv   = [0x1d,0x53,0x07,0x6b,0x2f]
target = [0x22,0xb4,0xfe,0xd8,0x2b,0x53,0xb2,0x8e,0x92,0x84,
          0xd0,0xd0,0xf1,0xe2,0x87,0x9f,0x91,0x66,0x5f,0x85]

flag = [0]*20
for i in range(20):
    flag[perm[i]] = ((target[i] - addv[i % 5]) & 0xff) ^ key[i % 8]
print(bytes(flag).decode())
```

Running the binary with the recovered string prints `access granted`:

![Terminal: the solver prints SSL_CTF{p3rmut3dx0r}, and piping it into ./baby-rev prints "access granted".](/ctf/ssl-ctf/baby-rev/solve.png)

## Flag

```
SSL_CTF{p3rmut3dx0r}
```

## Files

- [baby-rev](/ctf/ssl-ctf/baby-rev/baby-rev)
- [flag.txt](/ctf/ssl-ctf/baby-rev/flag.txt)
