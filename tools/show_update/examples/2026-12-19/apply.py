# Dec 19, 2026 SoCal Card Con (one day show). Run: python3 apply.py tracker_state.json 2026-12-19 "SoCal Card Con"
# Two of the fourteen deals (5 and 6) were already in the tracker; they are kept and only given the show name and their place in the order.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
from deals_lib import *
PRICED = 'TCGplayer market price, Dec 20 (read through Limitless)'
BASE = 1797700001000
def step(n): ordbase[0] = BASE + n*100 - 10
def nc(id, name, num, ver, set_, value, tcgid, cost=None, ask=None, note=''):
    c = newcard(id, name, num, ver, set_, 'raw', '', value, cost, tcgid=tcgid, note=note)
    c['low'] = c['lowShip'] = None
    c['order'] = BASE + len(NEW); NEW.append(id)
    c['link'] = f'https://www.tcgplayer.com/product/{tcgid}'
    if ask is not None: c['ask'] = ask; c['askRule'] = PRICED
    return c
def tag(cid, p): C[cid].setdefault('showTags', []).append({'date': D, 'price': float(p)})
NEW = []
W, A, P1 = "The World's Strongest Warriors", "The Azure Sea's Seven", 'Premium Booster The Best'
L717 = 'Bought Dec 19 at SoCal Card Con in a six card lot for $717; cost split by TCGplayer market.'
T4 = 'Came in by trade Dec 19 at SoCal Card Con for the Luffy P-110 Winner and the Yasopp SP. Cost is the TCGplayer market.'
L29 = 'Bought Dec 19 at SoCal Card Con in a nine card lot for $29; cost split by the values Alec gave.'
H2 = 'Extra Booster: One Piece Heroines Edition Vol. 2'
nc('utaM03','Uta','EB03-061','Manga Rare (Manga Alt Art SEC)','One Piece Heroines Edition',880.26,672817,ask=880,note=L717)
nc('kidSP14','Eustass"Captain"Kid','EB04-039','SP (Special Alternate Art)',A,61.91,671450,ask=62,note=L717)
nc('sanjiTR12','Vinsmoke Sanji','OP10-063','Treasure Rare (TR) from Legacy of the Master','Legacy of the Master',26.31,644882,ask=26,note=L717)
nc('yasoppSP09','Yasopp','OP09-013','SP (Special Alternate Art) from Legacy of the Master','Legacy of the Master',33.25,646563,note=L717+' Traded out the same day.')
nc('baby5A05','Baby 5','EB05-004','Alternate Art',H2,8.88,726585,ask=9,note=L717)
nc('nojikoEB05b','Nojiko','EB05-057','Alternate Art',H2,14.48,723150,note=L717+' Sold the same day.')
nc('pilafA',"Sanji's Pilaf",'OP03-056','Alternate Art, Premium Booster printing',P1,6.72,593307,6.72,7,T4)
nc('amaTF','Ama no Murakumo Sword','OP06-056','Textured Foil, Premium Booster printing',P1,3.94,593899,3.94,4,T4)
nc('stussySP11','Stussy','OP07-085','SP (Special Alternate Art) from A Fist of Divine Speed','A Fist of Divine Speed',92.40,632506,92.40,92,T4)
nc('zehaA16b','Zehahahahaha!','OP16-116','Alternate Art','The Time of Battle',41.26,696100,41.26,41,T4)
nc('mr2PRB2','Mr.2.Bon.Kurei(Bentham)','EB01-061','Secret Rare (Premium Booster Vol. 2 reprint)','Premium Booster The Best Vol. 2',12.97,655996,12.97,note=T4+' Both copies traded out the same day.')
nc('elThorTF','El Thor','OP05-114','Textured Foil, Premium Booster printing',P1,1.76,593895,1.76,2,T4)
nc('cavA10','Cavendish','OP10-045','Alternate Art (TCGplayer lists it as Parallel)','Royal Blood',8.35,617086,8.35,8,T4)
nc('lokiSEC17b','Loki','OP17-119','Secret Rare',W,6.27,710585,6.27,6,T4)
nc('robinA17','Nico Robin','OP17-087','Alternate Art',W,14.67,712115,14.67,note=T4+' Sold the same day.')
nc('chopperFA37','Tony Tony.Chopper','ST37-004','Full Art (Alternate Art)','Starter Deck 37 The Desert Princess and the Pirates',10,739359,10,note='Came in by trade Dec 19 at SoCal Card Con with $35 for four Mr.2 EB01-061. No market price found, so the cost is Alec\'s $10 tag. Sold the same day.')
nc('luffyA18','Monkey.D.Luffy','OP18-118','Secret Rare Alternate Art','The Dominance of God',17.76,734011,0,note='Not tracked before it sold on Dec 19 for $18; logged at $0 cost.')
nc('peterA13b','St. Shepherd Ju Peter','OP13-084','Alternate Art','Carrying On His Will',11.17,657356,8.29,11,L29)
nc('lokiSEC17c','Loki','OP17-119','Secret Rare',W,6.27,710585,3.45,6,L29)
nc('shanksA12','Shanks','OP12-008','Alternate Art','Legacy of the Master',5.11,643733,3.45,5,L29)
nc('donRocks12','DON!! Card','DON!!','Rocks D. Xebec, Double Pack Set Vol. 12',W,4,715682,2.76,4,L29+' Value is the $4 Alec gave.')
C['luffyA18']['qty'] = 1

def trade2(key, outs, ins, cash, note):
    """outs and ins: list of (cardId, qty)."""
    for c, q in outs: addqty(c, -q)
    for c, q in ins: addqty(c, q)
    lab = lambda L: ', '.join(label(C[c]) + (f' x{q}' if q > 1 else '') for c, q in L)
    val = lambda L: ', '.join(f"{C[c]['name']} ${C[c]['value']:.2f}" + (f' x{q}' if q > 1 else '') for c, q in L)
    tot = lambda L: sum(C[c]['value']*q for c, q in L)
    cs = f', plus ${cash:g} cash received' if cash > 0 else ', no cash'
    deal(key, lab(outs), lab(ins), cash, note, [dict(type='trade', out=lab(outs), inn=lab(ins), cash=cash,
        note=f'Out at tracker value: {val(outs)} (${tot(outs):.2f} total). In at market (Dec 20): {val(ins)} (${tot(ins):.2f} total){cs}')])

V = lambda cid: C[cid]['value']
def s1(n, key, cid, price, note): step(n); sale(key, [(cid,1,V(cid),None)], price, note)
def existing(n, did):
    d = next(x for x in S['deals'] if x['id'] == did); d['order'] = BASE + n*100
    for i, t in enumerate(t for t in S['txns'] if t.get('dealId') == did): t['show'] = SHOW; t['order'] = BASE + n*100 + i

s1(1,'op18box','op18box',160,'Sealed OP18 booster box sold for $160')
s1(2,'brook','brook',60,'Brook OP15 alt leader sold for $60')
step(3); buy('lot717',[(c,V(c)) for c in ('utaM03','kidSP14','sanjiTR12','yasoppSP09','baby5A05','nojikoEB05b')],717,'Six card lot bought for $717, split by TCGplayer market')
for t in txns[-6:]: t['note'] = 'Part of $717 lot, split by market'
step(4); trade2('p110',[('luffyW110',1),('yasoppSP09',1)],[('pilafA',1),('amaTF',1),('stussySP11',1),('zehaA16b',1),('mr2PRB2',2),('elThorTF',1),('cavA10',1),('lokiSEC17b',1),('robinA17',1)],0,'Luffy P-110 Winner and Yasopp SP for ten cards, no cash')
existing(5,'d20261219_shiraenel'); existing(6,'d20261219_croc')
step(7); sale('nojglo',[('nojikoEB05b',1,12,None),('gloriosaEB05b',1,16,None)],27,'Nojiko and Gloriosa EB05 alts sold for $27, split by tag')
step(8); trade2('mr2chop',[('mr2PRB2',2),('mr2SEC',2)],[('chopperFA37',1)],35,'Four Mr.2 EB01-061 for the ST37 Chopper full art plus $35 cash received')
s1(9,'luffyA18','luffyA18',18,'Luffy OP18 SEC alt sold for $18')
step(10); sale('sweet3',[('sweet3A',1,1,None),('sweet3Ab',1,1,None)],33,'Two Sweet 3 Generals alts sold for $33')
step(11); sale('robchop',[('robinA17',1,12,None),('chopperFA37',1,10,None)],20,'Nico Robin alt and ST37 Chopper full art sold for $20, split by tag')
s1(12,'allsunday','allsunSR38',3,'Ms. All Sunday ST38 SR sold for $3')
step(13)
lot = [('peterA13b',8.29),('lokiSEC17c',3.45),('shanksA12',3.45),('donRocks12',2.76)]
play = [('Charlotte Katakuri SR, 8 cost (playable, not tracked)',1,1.38),('Shanks OP17 SR (playable, not tracked)',2,2.76),('Charlotte Linlin SR, starter deck (playable, not tracked)',2,6.91)]
for c, _ in lot: addqty(c, 1)
deal('lot29','', ', '.join([label(C[c]) for c,_ in lot]+[l+(f' x{q}' if q>1 else '') for l,q,_ in play]), -29, 'Nine card lot bought for $29, split by the values Alec gave; five playables logged only',
     [dict(type='buy',cardId=c,cardLabel=label(C[c]),qty=1,price=p,note='Part of $29 lot, split by value') for c,p in lot]+
     [dict(type='buy',cardLabel=l,qty=q,price=p,note='Part of $29 lot, split by value. Playable, log only') for l,q,p in play])

s1(14,'illusbox9','illusBox9',32,'Sealed Illustration Box Vol. 9 sold for $32')  # Alec added this one on Dec 20

for cid, p in (('luffyW110',105),('yasoppSP09',33),('nojikoEB05b',12),('gloriosaEB05b',16),('luffyA18',18),('robinA17',12),('chopperFA37',10)): tag(cid, p)

# Alec confirmed both deal 5 cards are for sale
C['shiraM05'].update(status='sale', ask=397, askRule='Average of the last five TCGplayer Near Mint sales (Dec 5 to 16)')
C['shiraM05']['tcg'] = {'id': 718677, 'checked': D}
C['shiraM05']['note'] = C['shiraM05']['note'].replace(' Lowest TCGplayer listing, asking price and shop picture still to do.', ' Lowest TCGplayer listing still to check.')
C['enelM15'].update(status='sale', ask=825, askRule='Average of five recent PSA 10 eBay sales (Dec 3 to 14), rounded to $5')
C['enelM15']['note'] = C['enelM15']['note'].replace('Cert number, Card Ladder sales, lowest Buy It Now, asking price and shop picture still to do.', 'Cert number, Card Ladder sales and lowest Buy It Now still to do.')
# Alec, Dec 20: this Brook should have stayed in inventory
b = C['brookA15']; b.update(qty=1, value=24.88, market=24.88, ask=25, askRule=PRICED)
b['note'] = b['note'].replace("Removed from inventory on Dec 17 at Alec's request (he does not have it); no sale recorded.", 'Taken out of inventory on Dec 17 and put back on Dec 20; Alec still has it.')

S['deals'] += deals; S['txns'] += txns
key = lambda x: (x['date'], x.get('order', 0))
S['deals'].sort(key=key); S['txns'].sort(key=key); S['cards'].sort(key=lambda c: c.get('order', 0))
S['lastShow'] = SHOW
import datetime; S['updated'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
day = [d for d in S['deals'] if d['date'] == D]; dt = [t for t in S['txns'] if t['date'] == D]
json.dump(S, open('state_new.json', 'w')); json.dump({'deals': day, 'txns': dt, 'new': NEW}, open('today.json', 'w'), indent=1)
ci = sum(d['cash'] for d in day if d['cash'] > 0); co = -sum(d['cash'] for d in day if d['cash'] < 0)
print('deals', len(day), 'in', ci, 'out', co, 'net', ci - co)
for d in day:
    tx = [t for t in dt if t['dealId'] == d['id']]
    if tx[0]['type'] != 'trade': assert abs(sum(t['price'] for t in tx) - abs(d['cash'])) < .005, d['id']
