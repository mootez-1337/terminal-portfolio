---
title: "SSL CTF 2026 — The Last Export (attempt)"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "web", "aes-gcm", "nonce", "crypto", "unsolved"]
excerpt: "A backup service encrypts the flag job with AES-256-GCM over a counter nonce. I mapped the whole scheme and API, but every reachable path leaves job 1's counter unreachable — the solve needs the source."
---

> **SSL CTF 2026 · Web · hard · 1000 pts · unsolved — attempt notes**

## Summary

A Flask/gunicorn/SQLite "backup service" (`CPBKv1` = AES-256-GCM). The flag is the plaintext of **job 1** `retention-export`. The crypto and API were fully mapped black-box, but every reachable path leaves job 1's nonce counter unreachable, so its keystream can't be reproduced — the solve needs the server source.

## The crypto (CPBKv1)

AES-256-GCM, nonce = 4-byte per-instance prefix ‖ 8-byte worker **counter**, 24-byte header as AAD; plaintext is a padded USTAR holding `document.txt`. Job 1's nonce counter is readable straight from its archive header.

## Proven black-box dead-ends

- **Counter floor is above job 1.** `/api/restore` sets the next counter = `checkpoint.sequence` only if it's *lower* than current (else 409); injected values are ignored, and the lowest reachable checkpoint sequence is `job1_counter + 3`. So counters at/below job 1 are unreachable by anyone → job 1 can never be re-encrypted at its own nonce, and AES is a PRP.
- **Key is not derived from `key_epoch`** (~45 KDF variants tested vs job 1's GCM tag — no hit).
- **`recovery_token`** is a variable-length `secrets.token_urlsafe` CSPRNG value — not forgeable/derivable; pre-rotation tokens are never exposed.
- **SQLi in `/api/analytics?sort=`** is an ORDER-BY AST allowlist (`main.jobs` / `main.checkpoints`, only `count()`) — no `sqlite_master`, no `readfile`.
- **archive-import** is a plaintext-TAR preview only — never decrypts CPBKv1, never touches the counter/epoch.

## Forbidden-but-working PoC (doesn't reach the flag)

Repeated restore-to-own-checkpoint mints unlimited jobs at **one reused counter**, so a known-plaintext job recovers the full keystream there (and the GHASH key `H`, consistent across block pairs). But the forgery has no consumer, and every reachable counter is strictly above job 1.

## Where it stalled

The only bridge to job 1's counter/key is the restore/epoch/rotation semantics in `app.py` (does restore swap `key_epoch`? does re-rotation re-derive the same key at a low counter?). That source can't be pulled from the platform — a structural blocker, not missing effort. Flag not recovered.

## Files

- [KISS-Last_Chance.mp3](/ctf/ssl-ctf/last_chance/KISS-Last_Chance.mp3)
