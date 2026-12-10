#!/usr/bin/env python3
"""Search the Tablemate shop catalog (TCGplayer English One Piece list).
Usage: find_card.py CATALOG.json "query words" [--limit N]
Each record: tcgplayer product id, name, number, rarity, set code, set name, picture slot.
A slot of 0 means the shop has no picture for that card."""
import json, sys, re
def load(p):
    c = json.load(open(p)); G = c["groups"]
    out = []
    for a in c["cards"]:
        out.append(dict(id=a[0], name=a[1], num=a[2], rar=a[3], abbr=a[4],
                        grp=G[a[5]] if a[5] < len(G) else "", slot=a[6] or 0))
    return out, c.get("chunk", 16)
def search(cards, q, limit=12):
    toks = [t for t in re.split(r"\s+", q.lower()) if t]
    res = []
    for c in cards:
        k = f"{c['name']} {c['num']} {c['num'].replace('-','')} {c['abbr']} {c['grp']} {c['rar']}".lower()
        if all(t in k for t in toks):
            res.append(c)
    return res[:limit]
if __name__ == "__main__":
    a = sys.argv[1:]
    lim = 12
    if "--limit" in a:
        i = a.index("--limit"); lim = int(a[i+1]); del a[i:i+2]
    cards, _ = load(a[0])
    for c in search(cards, " ".join(a[1:]), lim):
        print(f"{c['id']:>7} | {c['num']:<9} | {c['rar']:<4} | slot {c['slot']:<5} | {c['name']} | {c['grp']}")
