#!/usr/bin/env python3
"""Pull one card picture out of the shop's packed image files.
Shop file img/N.webp packs CHUNK pictures (the "chunk" value in data/catalog.json, 64 since Dec 10, 2026):
uint32 count, count uint32 lengths, then the webp bytes back to back.
Slot s lives in file img/((s-1)//CHUNK).webp at position (s-1)%CHUNK.
Usage: slot_image.py CHUNK_DIR SLOT OUT.webp [CHUNK]   (CHUNK_DIR holds the files named N.webp; CHUNK defaults to 64)"""
import struct, sys, os
def extract(chunk_dir, slot, out, chunk=64):
    i = slot - 1; n, pos = divmod(i, chunk)
    buf = open(os.path.join(chunk_dir, f"{n}.webp"), "rb").read()
    k = struct.unpack_from("<I", buf, 0)[0]
    lens = struct.unpack_from(f"<{k}I", buf, 4)
    off = 4 + 4 * k + sum(lens[:pos])
    open(out, "wb").write(buf[off:off + lens[pos]])
def chunk_for(slot, chunk=64): return (slot - 1) // chunk
if __name__ == "__main__":
    extract(sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 64)
