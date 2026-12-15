#!/usr/bin/env python3
"""Tablemate shop picture and health audit.

Usage:
  audit.py --site NAME DIR [--site NAME DIR ...] [--assets ASSETS.json] [--files FILES.json] [--tracker STATE.json] [--out report.json]

Each DIR holds one copy of the shop: index.html, trade.js, data/catalog.json, extra/, img/, assets/ (whatever exists).
NAME is "github" (tablematecards.com) or "claude" (the Claude shop page).
--assets: list_assets JSON for the Claude shop (to confirm /_blob/<id> pictures exist).
--files: list_files JSON for the Claude shop (file count and which files exist there).
--tracker: the Inventory Tracker's state JSON (to tell if the shop is behind the tracker).

How a listing gets its picture (same order as the shop): photos, then STATE.art, then EXTRA_ART, then HAND_SLOT,
then an automatic guess by name from the catalog. Anything that reaches the automatic guess is flagged, because a guess
can show the wrong card (or nothing). The fix is to pin a checked picture with EXTRA_ART or HAND_SLOT."""
import json, re, os, sys, struct, argparse

def state_of(html):
    m = re.search(r'<script[^>]*type="application/json"[^>]*id="state"[^>]*>(.*?)</script>', html, re.S)
    return json.loads(m.group(1)) if m else None

def js_map(src, name, val):
    m = re.search(r'const ' + name + r'=\{(.*?)\};', src, re.S)
    if not m: return {}
    if val == 'str': return dict(re.findall(r'(\w+):"([^"]*)"', m.group(1)))
    return {k: int(v) for k, v in re.findall(r'(\w+):(\d+)', m.group(1))}

NUM = re.compile(r'\b([A-Z]{1,4}\d{0,2}-\d{3}|P-\d{3})\b')
def card_num(s):
    m = NUM.search(str(s or '').upper()); return m.group(1) if m else None

def merge_copies(visible):
    """The shop shows identical copies as one listing (items() in index.html). Returns lists of rows, one list per listing."""
    n = lambda t: re.sub(r'[^a-z0-9]+', ' ', re.sub(r'^20\d\d one piece\s*(op|eb|st|prb)?-?\d*\s*', '', str(t or '').lower())).strip()
    by = {}
    for c in visible:
        ver = re.sub(r',?\s*card only$', '', re.sub(r'\s*\(TCGplayer lists it as Parallel\)', '', str(c.get('ver') or ''), flags=re.I), flags=re.I)
        by.setdefault((c.get('kind'), n(c.get('name')), n(c.get('num')), n(ver), n(c.get('set')), n(c.get('grade'))), []).append(c)
    return list(by.values())

def audit_site(name, d, assets, files):
    issues, info = [], {}
    def P(*a): return os.path.join(d, *a)
    html = open(P('index.html'), encoding='utf-8').read()
    st = state_of(html)
    tj = open(P('trade.js'), encoding='utf-8').read() if os.path.exists(P('trade.js')) else ''
    cat = json.load(open(P('data', 'catalog.json'))) if os.path.exists(P('data', 'catalog.json')) else None
    EX, HS = js_map(tj, 'EXTRA_ART', 'str'), js_map(tj, 'HAND_SLOT', 'int')
    chunk = (cat or {}).get('chunk', 16)
    slots = {}
    if cat:
        for a in cat['cards']:
            if a[6]: slots[a[6]] = a
    nslots = max(slots) if slots else 0
    file_set = set(files) if files is not None else None
    asset_ids = set(assets) if assets is not None else None

    def exists(path):
        if not path: return False
        if path.startswith('/_blob/'):
            return asset_ids is None or path[7:] in asset_ids
        if path.startswith('data:') or path.startswith('http'): return True
        p = path.split('?')[0].lstrip('/')
        if file_set is not None: return p in file_set
        return os.path.exists(P(p)) and os.path.getsize(P(p)) > 500

    def check(c, where):
        cid = c.get('id'); label = f"{c.get('name','')} {c.get('num','')}".strip()
        base = dict(site=name, where=where, id=cid, card=label, ver=c.get('ver', ''), kind=c.get('kind', ''))
        ph = (st.get('photos') or {}).get(cid) or []
        if ph:
            bad = [p for p in ph if not exists(p)]
            if bad: issues.append(dict(base, type='missing_picture_file', detail=f'photo file not found: {bad[0]}', fix='picture'))
            return 'photo'
        art = (st.get('art') or {}).get(cid) or (c.get('art') if where == 'sold' else None)
        if art:
            if not exists(art): issues.append(dict(base, type='missing_picture_file', detail=f'picture file not found: {art}', fix='picture'))
            return 'art'
        if cid in EX:
            if not exists(EX[cid]): issues.append(dict(base, type='missing_picture_file', detail=f'EXTRA_ART file not found: {EX[cid]}', fix='picture'))
            return 'extra'
        if cid in HS:
            s = HS[cid]
            if s < 1 or s > nslots or s not in slots:
                issues.append(dict(base, type='bad_slot', detail=f'HAND_SLOT {s} is not in the catalog', fix='picture'))
            else:
                a = slots[s]; want, got = card_num(c.get('num')), card_num(a[2])
                if want and got and want != got:
                    issues.append(dict(base, type='wrong_picture', detail=f'HAND_SLOT {s} is {a[1]} {a[2]}, not {c.get("num")}', fix='picture'))
            return 'slot'
        issues.append(dict(base, type='guessed_picture', detail='no picture pinned; the shop guesses one by name, which can be wrong or blank', fix='picture'))
        return 'guess'

    # same visibility rule as the shop's items(): HIDDEN, MAXQTY, PERSONAL, then qty and status
    def obj_map(name):
        m = re.search(r'const ' + name + r'=\{(.*?)\};', html, re.S)
        return {k.strip('"'): int(v) for k, v in re.findall(r'("?[\w-]+"?):(\d+)', m.group(1))} if m else {}
    HID, MAXQ, PERS = obj_map('HIDDEN'), obj_map('MAXQTY'), obj_map('PERSONAL')
    def shown(c):
        if HID.get(c.get('id')): return False
        q = c.get('qty') or 0
        if MAXQ.get(c['id']) and q > MAXQ[c['id']]: q = MAXQ[c['id']]
        q -= PERS.get(c['id'], 0)
        return q > 0 and c.get('status') not in ('hold', 'grading', 'incoming', 'sold')
    visible = [c for c in st.get('items', []) if shown(c)]
    info['hidden_or_not_for_sale'] = len(st.get('items', [])) - len(visible)
    info['listings_shown'] = len(merge_copies(visible))
    counts = {}
    for c in visible:
        k = check(c, 'listing'); counts[k] = counts.get(k, 0) + 1
    for c in st.get('sold', []):
        k = check(c, 'sold'); counts[k] = counts.get(k, 0) + 1

    # picture bundles: every file the catalog points at must exist and hold the right count
    if cat and slots:
        need = (nslots - 1) // chunk + 1
        missing = []
        for n in range(need):
            p = f'img/{n}.webp'
            if file_set is not None:
                if p not in file_set: missing.append(p)
            elif not os.path.exists(P(p)): missing.append(p)
            else:
                b = open(P(p), 'rb').read(8)
                k = struct.unpack_from('<I', b, 0)[0]
                if k != chunk and n != need - 1: missing.append(p + f' (holds {k}, expected {chunk})')
        if missing:
            issues.append(dict(site=name, type='bundle_problem', detail=f'{len(missing)} picture bundle files missing or wrong: {missing[:5]}', fix='flag'))
        info['bundles_expected'] = need
    info['links'] = {}
    if 'TCG_ID' in tj:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import link_check
        for c, status, detail, p in link_check.check_all(d, visible):
            info['links'][status] = info['links'].get(status, 0) + 1
            if status != 'ok':
                issues.append(dict(site=name, where='popup link', id=c['id'], card=f"{c.get('name','')} {c.get('num','')}".strip(), ver=c.get('ver', ''),
                                   kind=c.get('kind', ''), type=status, detail=detail, fix='link'))
    m = re.search(r'trade\.js\?v=([\w-]+)', html)
    info.update(updated=st.get('updated'), items=len(visible),
                sold=len(st.get('sold', [])), sources=counts, trade_js_tag=m.group(1) if m else None,
                chunk=chunk, file_count=len(file_set) if file_set is not None else None)
    if file_set is not None and len(file_set) >= 460:
        issues.append(dict(site=name, type='near_file_limit', detail=f'{len(file_set)} of 512 files used', fix='flag'))
    st['_visible'] = [c['id'] for c in visible]
    return st, issues, info

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site', nargs=2, action='append', metavar=('NAME', 'DIR'), required=True)
    ap.add_argument('--assets'); ap.add_argument('--files'); ap.add_argument('--tracker'); ap.add_argument('--out')
    a = ap.parse_args()
    assets = files = None
    if a.assets:
        j = json.load(open(a.assets)); lst = j.get('assets', j) if isinstance(j, dict) else j
        assets = [x.get('opaque_id') or x.get('url', '').split('/')[-1] for x in lst]
    if a.files:
        j = json.load(open(a.files)); lst = j.get('files', j) if isinstance(j, dict) else j
        files = [x['path'] for x in lst]
    report = {'sites': {}, 'issues': []}
    states = {}
    for name, d in a.site:
        st, iss, info = audit_site(name, d, assets if name == 'claude' else None, files if name == 'claude' else None)
        states[name] = st; report['sites'][name] = info; report['issues'] += iss
    if 'github' in states and 'claude' in states:
        src = {n: open(os.path.join(d, 'trade.js'), encoding='utf-8').read() for n, d in a.site}
        for nm in ('TCG_ID', 'TCG_EN', 'TCG_LABEL', 'EBAY_Q'):
            x, y = [re.search(r'const ' + nm + r'=\{.*?\};', src[n], re.S) for n in ('github', 'claude')]
            if (x and x.group(0)) != (y and y.group(0)):
                report['issues'].append(dict(site='both', type='links_differ', detail=f'{nm} in trade.js is not the same on both shops', fix='link'))
        g, c = states['github'], states['claude']
        gi = {x['id']: x.get('qty') for x in g.get('items', []) if x['id'] in set(g.get('_visible', []))}
        ci = {x['id']: x.get('qty') for x in c.get('items', []) if x['id'] in set(c.get('_visible', []))}
        diff = sorted(set(gi) ^ set(ci)) + sorted(k for k in set(gi) & set(ci) if gi[k] != ci[k])
        if diff or (g.get('updated') != c.get('updated')):
            report['issues'].append(dict(site='both', type='shops_out_of_sync',
                detail=f"website updated {g.get('updated')}, Claude shop updated {c.get('updated')}; {len(diff)} listings differ: {diff[:8]}", fix='flag'))
    tags = {n: report['sites'][n].get('trade_js_tag') for n in report['sites']}
    if len(set(tags.values())) > 1:
        report['issues'].append(dict(site='both', type='script_tag_mismatch', fix='picture',
            detail=f'trade.js version tags differ {tags}; bump the older one so visitors load the current picture code'))
    if a.tracker:
        t = json.load(open(a.tracker))
        for name, st in states.items():
            if t.get('updated') and st.get('updated') and t['updated'][:10] > st['updated'][:10]:
                report['issues'].append(dict(site=name, type='shop_behind_tracker',
                    detail=f"inventory tracker updated {t['updated'][:10]}, shop shows {st['updated'][:10]}", fix='flag'))
    # one picture issue per card id per site
    seen, out = set(), []
    for i in report['issues']:
        k = (i.get('site'), i.get('id'), i['type'])
        if k in seen: continue
        seen.add(k); out.append(i)
    report['issues'] = out
    s = json.dumps(report, indent=1, ensure_ascii=False)
    if a.out: open(a.out, 'w').write(s)
    print(s)

if __name__ == '__main__':
    main()
