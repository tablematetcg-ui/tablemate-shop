#!/usr/bin/env python3
"""Builds Alec's "Link check" page: each listing's shop picture beside the TCGplayer picture of the product it links to.
Usage: link_page.py DIR OUT     writes OUT/index.html, OUT/shop.webp, OUT/tcg.webp. Needs Pillow."""
import sys, os, json, re, html, subprocess, datetime, tempfile
from urllib.parse import quote
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import link_check as l, audit
d, out = sys.argv[1], sys.argv[2]
st, _, _ = audit.audit_site('github', d, None, None)
vis = set(st['_visible']); res = l.check_all(d, [c for c in st['items'] if c['id'] in vis])
tj = open(os.path.join(d, 'trade.js'), encoding='utf-8').read()
EX, HS, L = audit.js_map(tj, 'EXTRA_ART', 'str'), audit.js_map(tj, 'HAND_SLOT', 'int'), l.load(d)
W, H, N = 180, 252, 10
tmp = tempfile.mkdtemp()
def slot(n):
    o = f'{tmp}/{n}.webp'
    if not os.path.exists(o): subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slot_image.py'), os.path.join(d, 'img'), str(n), o, '64'], check=True, capture_output=True)
    return Image.open(o)
def shop_pic(c):
    i = c['id']; p = ((st.get('photos') or {}).get(i) or [None])[0] or (st.get('art') or {}).get(i) or EX.get(i)
    if p: return Image.open(os.path.join(d, p))
    return slot(HS[i]) if i in HS else None
def fit(im):
    im = im.convert('RGB'); im.thumbnail((W, H)); t = Image.new('RGB', (W, H), 'white'); t.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); return t
rows, a, b = [], [], []
lead = {g[0]['id'] for g in audit.merge_copies([r[0] for r in res])}   # identical copies are one listing on the shop
for c, s, det, p in res:
    if c['id'] not in lead: continue
    sl = c.get('kind') == 'slab' or c['id'] in L['ebay']
    r = dict(id=c['id'], n=c['name'], u=c['num'], v=re.sub(r'\s*\(TCGplayer lists it as Parallel\)', '', c.get('ver', '')), k='slab' if sl else c['kind'], g=c.get('grade', ''), s=s, d=det)
    im = shop_pic(c)
    if im: r['a'] = len(a); a.append(fit(im))
    if sl:
        m = re.match(r'[A-Za-z]+ \d+(\.\d)?', c.get('grade') or ''); q = L['ebay'].get(c['id'], c['name']) + ' ' + (m.group(0) if m else '-PSA -BGS -CGC')
        r['q'] = q; r['l'] = 'https://www.ebay.com/sch/i.html?_nkw=' + quote(q) + '&LH_Sold=1&LH_Complete=1&_sop=13'
    elif p:
        r['t'] = p['name']; r['e'] = p['set']; r['l'] = f"https://www.tcgplayer.com/product/{p['id']}?Language=English"
        if c['id'] in L['en']: r['d'] = 'Your copy is Japanese. The button says it opens the English version.'
        if c['id'] in L['label']: r['d'] = f"The button says \"{L['label'][c['id']]}\"."
        if p['slot']: r['b'] = len(b); b.append(fit(slot(p['slot'])))
    else:
        r['l'] = 'https://www.tcgplayer.com/search/one-piece-card-game/product?productLineName=one-piece-card-game&view=grid&q=' + quote(c['num'])
        r['d'] = 'No exact link yet, so the button opens a search. Tell Claude which version this is.'
    rows.append(r)
rows.sort(key=lambda r: (r['s'] == 'ok', {'raw': 0, 'sealed': 1, 'slab': 2}[r['k']]))
def sheet(ims, name):
    S = Image.new('RGB', (W * N, H * -(-len(ims) // N)), 'white')
    for i, im in enumerate(ims): S.paste(im, (i % N * W, i // N * H))
    S.save(os.path.join(out, name), quality=78); return -(-len(ims) // N)
ra, rb = sheet(a, 'shop.webp'), sheet(b, 'tcg.webp')
bad = sum(r['s'] != 'ok' for r in rows)
day = datetime.date.today().strftime('%B %-d, %Y')
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'link_page.html'), encoding='utf-8').read()
for k, v in dict(DAY=day, OK=str(len(rows) - bad), ALL=str(len(rows)), BAD=f'{bad} {"needs" if bad == 1 else "need"} your answer' if bad else 'nothing is waiting on you', RA=str(ra), RB=str(rb), ROWS=json.dumps(rows, ensure_ascii=False).replace('<', '\\u003c')).items(): T = T.replace('{{' + k + '}}', v)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(T)
print(len(rows), 'rows', bad, 'need a look', len(a), 'shop pictures', len(b), 'TCGplayer pictures')
