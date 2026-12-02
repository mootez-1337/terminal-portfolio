---
title: "SSL CTF 2026 — whocall (attempt)"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "forensics", "dtmf", "audio", "sha256", "unsolved"]
excerpt: "Two digitizations of one reel of DTMF tones encode four phone calls; the flag is a SHA-256 digest over them plus a directory login. The format was cracked; the calibrated full-tone decode wasn't finished."
---

> **SSL CTF 2026 · Forensics · medium · unsolved — attempt notes**

## Summary

`transfer_A.wav` / `transfer_B.wav` are two digitizations of the same reel of **DTMF** tones, plus a 6,829-row `directory.csv`. The tones encode four calls; the flag is a SHA-256 digest over the calls in original order, plus the directory `login` of the last number. The DTMF semantics were fully worked out; a classifier robust across both reels' pitch drift wasn't finished.

## The format

- Control `1590#` precedes each call; fields are `number(8) # code(24) #`.
- `A`/`B` are overlapping fragments of one reel (slightly different pitch); merge for 4 full calls.
- Flag `SSL_CTF{login_digest}`: `digest` = first 24 hex of `SHA256("num1:code1|…|num4:code4")` in order; `login` = directory login for the last number.

## Approach

Segment on silence, FFT at each tone's **dead center** (edge windows corrupted a naive sliding FFT — `1590#` decodes perfectly from centers), cluster each file's own 4+4 DTMF frequencies (don't assume the textbook grid), then merge A+B and hash.

```python
# skeleton — needs the per-file frequency clustering to be reliable
import hashlib, csv
# 1) segment on silence  2) FFT tone centers  3) nearest (low,high) per-file cluster
# 4) split on '1590#', parse number(8)#code(24)#  5) merge A,B -> 4 ordered calls
# digest = hashlib.sha256("|".join(f"{n}:{c}" for n,c in calls).encode()).hexdigest()[:24]
# login  = {r['extension']: r['login'] for r in csv.DictReader(open('directory.csv'))}[last]
# print(f"SSL_CTF{{{login}_{digest}}}")
```

## Where it stalled

Segmentation is solid and `1590#` decodes cleanly, but reading *all* ~150 tones per file across the two reels' pitch drift wasn't finalized, so the four calls weren't reliably recovered. No conceptual blocker. Flag not recovered.

## Files

- [README.md](/ctf/ssl-ctf/whocall/README.md)
- [directory.csv](/ctf/ssl-ctf/whocall/directory.csv)
- [transfer_A.wav](/ctf/ssl-ctf/whocall/transfer_A.wav)
- [transfer_B.wav](/ctf/ssl-ctf/whocall/transfer_B.wav)
