---
title: "SSL CTF 2026 — baby-forensics"
date: "2026-11-28"
tags: ["ssl-ctf-2026", "forensics", "pcap", "xor", "crc32", "png"]
excerpt: "A pcap of ten uploads over a custom TCP protocol; each file is repeating-XOR encrypted with a header-declared key length and a trailing CRC32. One decrypts to a PNG whose text comment is the flag."
---

> **SSL CTF 2026 · Forensics · medium · 150 pts**

## Summary

Ten file uploads over a custom protocol on port 4444. Each file is XORed with a repeating key whose length is in the header and validated by a trailing CRC32. Known-plaintext seeds the key; the CRC confirms it; one recovered file is a PNG whose `tEXt` comment holds the flag.

## Solution

### Step 1: Reassemble the streams and understand the protocol

Each TCP stream is one upload:

```
[ header: filename, file_size, key_len ]
[ body: file in 700-byte chunks, each XORed with key[0..key_len] ]
[ trailer: CRC32 of the ORIGINAL (plaintext) file ]
```

### Step 2: Recover keys via known-plaintext + CRC, read the PNG comment

Guess a file prefix (PNG magic) to seed the repeating key, keep the key whose decryption matches the stored CRC32. Stream 9 (`capture.dat`, 24,565 B) decrypts to a 96×96 PNG; its comment is the flag.

```python
#!/usr/bin/env python3
import glob, struct, binascii
PNG = bytes.fromhex("89504e470d0a1a0a")
for path in sorted(glob.glob("streams/stream_*.bin")):
    body, key_len, stored_crc = parse(open(path,"rb").read())   # from the custom framing
    key = bytes(body[i] ^ PNG[i] for i in range(min(key_len, len(PNG))))
    key = (key * (key_len // len(key) + 1))[:key_len]
    dec = bytes(body[i] ^ key[i % key_len] for i in range(len(body)))
    if binascii.crc32(dec) & 0xffffffff != stored_crc or not dec.startswith(PNG):
        continue
    i = 8
    while i < len(dec):
        ln = struct.unpack(">I", dec[i:i+4])[0]
        if dec[i+4:i+8] == b"tEXt":
            print(dec[i+8:i+8+ln].split(b"\x00",1)[1].decode())
        i += 12 + ln
```

The recovered PNG's `Comment` field is the flag.

![The decrypted stream 9: a 96×96 colour-gradient PNG that carries the flag in its tEXt "Comment" chunk.](/ctf/ssl-ctf/baby-forensics/9_capture.png)

![Terminal: reassembling the XOR/CRC streams and reading the PNG tEXt comment yields SSL_CTF{str34mr34ss3mbly}.](/ctf/ssl-ctf/baby-forensics/solve.png)

## Flag

```
SSL_CTF{str34mr34ss3mbly}
```

## Files

- [9_capture.png](/ctf/ssl-ctf/baby-forensics/9_capture.png)
- [capture.pcap](/ctf/ssl-ctf/baby-forensics/capture.pcap)
