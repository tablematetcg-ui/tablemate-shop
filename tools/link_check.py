#!/usr/bin/env python3
"""Checks that every card popup links to the right place. audit.py runs this; it also runs alone.

Usage: link_check.py DIR [--list]     DIR is a copy of the shop (index.html, trade.js, data/catalog.json).

For each single and sealed listing it looks up what TCGplayer calls the linked product (data/catalog.json, or
data/link-titles.json for products the catalog does not have, read from the live product page) and compares:
  1. the card number
  2. the character or product name
  3. the version: alternate art, SP, manga, treasure rare, super leader, winner, anniversary, event pack and so on
  4. the set, where the same version exists in more than one set
For slabs it checks that the eBay search words hold the card number (or the name, for DON!! cards) and the version.

Issue types: wrong_link (the link and the listing disagree), unknown_link (nobody has read the product page yet),
no_link (no exact link, so the popup shows a search)."""
import json, re, os, sys

NUM = re.compile(r'\b([A-Z]{1,4}\d{0,2}-\d{3})\b')
# version words: name -> pattern. Both sides must agree on every one of these.
VERSION = {
    'manga': r'\bmanga\b(?! panel)',
    'SP': r'\bsp\b|special alternate art',
    'treasure rare': r'\btr\b|treasure rare',
    'super leader': r'super leader',
    'super alternate art': r'super alternate art',
    'online': r'\bonline\b',
    'champion set': r'champion card set|textured chase',
    'championship pack': r'\bcs \d\d-\d\d event pack',
    'wanted poster': r'\bwanted\b',
    'alternate art': r'alternate art|parallel|\balt art\b',
    'gold': r'\bgold\b',
    'winner': r'\bwinner\b(?! pack)',
    'finalist': r'\bfinalist\b',
    'participant': r'\bparticipant\b',
    'release event': r'release event|op\d+ 4th anniversary',
    'pre release': r'pre-?release',
    '1st anniversary': r'1st anniversary',
    '2nd anniversary': r'2nd anniversary',
    '3rd anniversary': r'3rd anniversary',
    'event pack': r'event pack',
    'winner pack': r'winner pack',
    'illustration box': r'illustration box',
    'gift collection': r'gift collection',
    'card collection': r'premium card collection',
    'celebration pack': r'celebration pack',
    'binder set': r'binder set',
    'playmat': r'playmat',
    'box topper': r'box topper',
    'reprint': r'\breprint\b',
    'pirate foil': r'pirate foil',
    'regional': r'\bregionals?\b',
}
# a detail the listing may leave out or add without being a different card: only a conflict when the LINK has it and the listing does not
LINK_ONLY = {'reprint', 'pirate foil', 'box topper', 'finalist', 'participant', 'pre release', 'playmat', 'super leader'}

def norm(s): return re.sub(r'[^a-z0-9]+', ' ', str(s or '').lower()).strip()
def flags(s):
    s = re.sub(r'\bnot (an? |the )?(alternate art|leader)', '', str(s or '').lower())
    return {k for k, p in VERSION.items() if re.search(p, s)}
def jsmap(src, name):
    m = re.search(r'const ' + name + r'=\{(.*?)\};', src, re.S)
    if not m: return {}
    return {a.strip('"'): (b[1:-1] if b[0] == '"' else int(b)) for a, b in re.findall(r'("?[\w-]+"?):("[^"]*"|\d+)', m.group(1))}
def vol(s):
    m = re.search(r'vol\.?\s*(\d+)', str(s).lower()); return m.group(1) if m else None

def load(d):
    tj = open(os.path.join(d, 'trade.js'), encoding='utf-8').read()
    cat = json.load(open(os.path.join(d, 'data', 'catalog.json')))
    prod = {int(a[0]): dict(name=a[1], num=a[2], set=cat['groups'][a[5]], slot=a[6] or 0, src='catalog') for a in cat['cards']}
    p = os.path.join(d, 'data', 'link-titles.json')
    if not os.path.exists(p): p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'link-titles.json')
    if os.path.exists(p):
        for k, v in json.load(open(p)).items():
            prod.setdefault(int(k), dict(name=v['name'], num=v.get('num', ''), set=v.get('set', ''), slot=0, src='page read ' + v['read']))
    return dict(ids=jsmap(tj, 'TCG_ID'), en=jsmap(tj, 'TCG_EN'), label=jsmap(tj, 'TCG_LABEL'), ebay=jsmap(tj, 'EBAY_Q'), prod=prod)

def check_one(c, L):
    """returns (status, detail, product or None). status: ok, wrong_link, unknown_link, no_link"""
    i, text = c['id'], f"{c.get('ver','')} {c.get('set','')}"
    m = NUM.search(str(c.get('num', '')).upper()); num = m.group(1) if m else ''
    if c.get('kind') == 'slab' or i in L['ebay']:
        q = L['ebay'].get(i)
        if not q: return 'no_link', 'no eBay search words saved, the popup builds its own search', None
        bad = []
        qn = norm(q)
        if num and num.split('-')[1] not in qn.split(): bad.append(f'search words "{q}" do not hold card number {num}')
        if not num and not (set(norm(c.get('ver', '') + ' ' + c['name']).split()) & set(qn.split()) - {'don', 'one', 'piece'}): bad.append(f'search words "{q}" do not name the card')
        for k in ('manga', 'SP', 'wanted poster', 'winner'):
            a, b = k in flags(c.get('ver')), k in flags(q)
            if k == 'SP' and 'wanted poster' in flags(q): continue
            if a != b: bad.append(f'{k} is {"missing from" if a else "only in"} the search words "{q}"')
        return ('wrong_link' if bad else 'ok'), '; '.join(bad), None
    pid = L['ids'].get(i)
    if not pid: return 'no_link', 'no exact TCGplayer product saved, the popup shows a search', None
    p = L['prod'].get(pid)
    if not p: return 'unknown_link', f'product {pid} is not in the catalog; read https://www.tcgplayer.com/product/{pid}?Language=English and save its name in data/link-titles.json', None
    bad, full = [], p['name'] + ' ' + p['set']
    pm = NUM.search((p['num'] or p['name']).upper())
    if num and pm and pm.group(1) != num: bad.append(f'card number is {pm.group(1)}, listing is {num}')
    skip = {'the', 'and', 'pokemon', 'card', 'cards', 'one', 'piece', 'don', 'x'}
    mine, theirs = set(norm(c['name']).split()) - skip, set(norm(full).split())
    if mine and len(mine & theirs) < (len(mine) + 1) // 2: bad.append('name does not match')
    if c.get('kind') != 'sealed':
        a, b = flags(text), flags(full)
        # TCGplayer calls the starter deck 37 and 38 alternate arts "Full Art"; elsewhere a Full Art can be its own printing
        if re.search(r'starter deck 3[78]\b', full.lower()) and 'full art' in full.lower(): b = b | {'alternate art'}
        if 'super leader' in a | b and 'alternate art' in a | b: a, b = a - {'alternate art'}, b - {'alternate art'}
        if a & {'manga', 'SP'} and b & {'manga', 'SP', 'alternate art'}: a, b = a - {'alternate art'}, b - {'alternate art'}
        if i in L['en']: a, b = a - {'alternate art'}, b - {'alternate art'}
        for k in sorted(b - a): bad.append(f'link is the {k} version, listing does not say so')
        for k in sorted(a - b - LINK_ONLY): bad.append(f'listing is the {k} version, link is not')
        if vol(text) and vol(full) and vol(text) != vol(full): bad.append(f'volume {vol(full)} on the link, volume {vol(text)} on the listing')
        ls, ps = norm(c.get('set')), norm(p['set'])
        if 'one piece promotion' in ls and 'promotion' not in ps: bad.append(f'listing is a promo, link is the {p["set"]} printing')
        generic = not ls or 'promo' in ls or 'release event' in ls
        if i not in L['en'] and not generic and not (set(ls.split()) & set(ps.split()) - {'the', 'of', 's', 'booster', 'extra', 'premium', 'collection', 'vol'}):
            bad.append(f'set is {p["set"]}, listing is {c.get("set")}')
    return ('wrong_link' if bad else 'ok'), '; '.join(bad), dict(p, id=pid)

def check_all(d, visible):
    L = load(d); return [(c,) + check_one(c, L) for c in visible]

if __name__ == '__main__':
    d = sys.argv[1]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import audit
    st, _, _ = audit.audit_site('github', d, None, None)
    vis = set(st['_visible']); res = check_all(d, [c for c in st['items'] if c['id'] in vis])
    n = {}
    for c, s, det, p in res:
        n[s] = n.get(s, 0) + 1
        if s != 'ok' or '--list' in sys.argv:
            print(f"{s:<12} {c['id']:<14} {c['name']} {c['num']} | {c.get('ver','')} -> {(p or {}).get('name','')} | {det}")
    print(n)
