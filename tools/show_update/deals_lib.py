"""Show day deal helpers for the One Piece Inventory Tracker.
Usage: copy examples/<date>/apply.py, edit the deal list, run:
  python3 -I apply.py tracker_state.json YYYY-MM-DD "Show name"
It writes state_new.json and today.json next to it. Rules: see AGENT.md."""
import json, copy, sys
import sys
S = json.load(open(sys.argv[1]))  # tracker state JSON pulled from the Inventory Tracker artifact
C = {c['id']: c for c in S['cards']}
D = sys.argv[2]        # show day, YYYY-MM-DD
SHOW = sys.argv[3]     # show name, from SHOWS in the website index.html
maxorder = max(c['order'] for c in S['cards'])
deals, txns = [], []
ordbase = [max([d.get('order',0) for d in S['deals']]+[0]) + 100000]
def nxt():
    ordbase[0] += 10; return ordbase[0]

def label(c):
    return f"{c['name']} {c['num']} ({c['ver']})" if c.get('num') and c['kind']!='sealed' else f"{c['name']} ({c['ver']})"

def newcard(id, name, num, ver, set_, kind, grade, value, cost, ask=None, tcgid=None, low=None, note='', status='sale'):
    global maxorder
    maxorder += 1
    c = dict(id=id, name=name, num=num, ver=ver, set=set_, kind=kind, grade=grade, qty=0, value=value, market=value,
             low=low if low is not None else value, lowShip=0, status=status, note=note, order=maxorder,
             added=D, cost=cost)
    if ask is not None:
        c['ask'] = ask
        c['askRule'] = 'TCGplayer Near Mint market price, Dec 12'
    if tcgid: c['tcg'] = {'id': tcgid, 'checked': D}
    S['cards'].append(c); C[id] = c
    return c

def addqty(cid, n):
    C[cid]['qty'] = round(C[cid]['qty'] + n, 4)
    assert C[cid]['qty'] >= 0, (cid, C[cid]['qty'])

def deal(key, out, inn, cash, note, tx):
    o = nxt()
    did = f"d{D.replace('-','')}_{key}"
    for i, t in enumerate(tx):
        t.update(id=f"t{D.replace('-','')}_{key}{i}", date=D, show=SHOW, order=o + i, dealId=did, fromDeal=True)
        txns.append(t)
    deals.append(dict(id=did, date=D, out=out, inn=inn, cash=cash, order=o, note=note, tx=[t['id'] for t in tx]))

def sale(key, items, price, note):
    """items: list of (cardId or None, qty, value, labelIfUntracked)"""
    tot = sum(v * q for _, q, v, _ in items)
    tx, labels = [], []
    for cid, q, v, lab in items:
        share = round(price * v * q / tot, 2) if len(items) > 1 else price
        if cid:
            c = C[cid]; addqty(cid, -q)
            cb = c.get('cost')
            cb = round(cb * q, 2) if cb is not None else None
            lab = label(c)
            t = dict(type='sell', cardId=cid, cardLabel=lab, qty=q, price=share, costBasis=cb,
                     note='' if len(items) == 1 else f'Part of ${price:g} lot, split by value')
        else:
            t = dict(type='sell', cardLabel=lab, qty=q, price=share, costBasis=0,
                     note=(f'Part of ${price:g} lot, split by value. ' if len(items) > 1 else '') + 'Not tracked before; logged at $0 cost basis')
        tx.append(t); labels.append(lab + (f' x{q}' if q > 1 else ''))
    # fix rounding on last item
    diff = round(price - sum(t['price'] for t in tx), 2)
    tx[-1]['price'] = round(tx[-1]['price'] + diff, 2)
    deal(key, ', '.join(labels), '', price, note, tx)

def buy(key, items, price, note):
    tot = sum(v for _, v in items)
    tx, labels = [], []
    for cid, v in items:
        share = round(price * v / tot, 2)
        c = C[cid]; addqty(cid, 1); c['cost'] = share
        tx.append(dict(type='buy', cardId=cid, cardLabel=label(c), qty=1, price=share,
                       note=f'Part of ${price:g} pair, split by value' if len(items) > 1 else ''))
        labels.append(label(c))
    diff = round(price - sum(t['price'] for t in tx), 2)
    tx[-1]['price'] = round(tx[-1]['price'] + diff, 2); C[items[-1][0]]['cost'] = tx[-1]['price']
    deal(key, '', ', '.join(labels), -price, note, tx)

def trade(key, outs, untracked_out, ins, cash, note):
    for cid in outs: addqty(cid, -1)
    for cid in ins: addqty(cid, 1)
    ol = [label(C[c]) for c in outs] + untracked_out
    il = [label(C[c]) for c in ins]
    ov = ', '.join(f"{C[c]['name']} ${C[c]['value']:.2f}" for c in outs)
    iv = ', '.join(f"{C[c]['name']} ${C[c]['value']:.2f}" for c in ins)
    cs = f'plus ${-cash:g} paid' if cash < 0 else f'plus ${cash:g} cash received'
    t = dict(type='trade', out=', '.join(ol), inn=', '.join(il), cash=cash,
             note=f'Out at tracker value: {ov}. In at TCGplayer Near Mint market (Dec 12): {iv}, {cs}')
    deal(key, ', '.join(ol), ', '.join(il), cash, note, [t])


V = lambda cid: C[cid]['value']
