---
title: "SSL CTF 2026 — beer (attempt)"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "pwn", "heap", "tcache-poisoning", "glibc-2.39", "unsolved"]
excerpt: "A glibc 2.39 heap menu with an overflow in the admin create path. Full leak → tcache-poison → GOT→system exploit, verified 3/3 locally — the remote instance was simply offline during the window."
---

> **SSL CTF 2026 · Pwn · hard · unsolved — instance was offline**

## Summary

A heap menu binary (glibc 2.39, partial RELRO, no PIE). The admin "create beer" path overflows the heap. A full leak → tcache-poison → GOT-overwrite exploit was written and verified **3/3 locally**; the remote container never accepted connections in our window, so the live flag was never pulled.

## The bug

`new_beer` reads up to 256 bytes into a stack buffer, but `create_beer` always `malloc(0x88)` (a `0x90` chunk) and `memcpy`s the full input — a **~120-byte heap overflow**.

## Exploit chain (verified locally)

1. **Leaks via empty-name beer:** an empty name makes the `memcpy` a no-op, so the `name` field keeps the freed chunk's bytes. Grooming which `0x90` chunks are freed first lands one empty-name beer on a tcache chunk (heap leak, safe-linked `fd`) and one on an unsorted-bin chunk (libc leak via `main_arena`); both read back through "Inventory":

   ```python
   libc = int.from_bytes(l1.ljust(8,b'\0'),'little') - 0x204c30
   heap = (int.from_bytes(l2.ljust(8,b'\0'),'little') << 12) - 0x1000
   ```

2. **Tcache poisoning:** groom three `0x90` chunks, free two, overflow from the first into the second's `fd` (safe-link encoded) to point the freelist at the **GOT** (`0x406000`).
3. **GOT → system:** allocate onto the GOT, overwrite a resolved entry with `libc + 0x58750` (`system`), trigger with a controlled argument for a shell.

Driver: `exp_remote.py` (+ `lib.py`), deterministic across local runs (`~15–20s`).

## Where it stalled

Ports `15941` / `11827` refused connections the whole session — the per-team container was never up. **Not a technical blocker, an availability one.** Flag not recovered.

## Files

- [beer_patched](/ctf/ssl-ctf/beer/beer_patched)
- [exp_remote.py](/ctf/ssl-ctf/beer/exp_remote.py)
- [lib.py](/ctf/ssl-ctf/beer/lib.py)
