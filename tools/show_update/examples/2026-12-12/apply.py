# Dec 12, 2026 SoCal Card Con Day 1: the worked example. Run from this folder after copying deals_lib.py beside it.
import sys; sys.path.insert(0,'../..')
from deals_lib import *
# ---- new cards ----
newcard('lawMbgs','Trafalgar Law','OP10-119','Manga Rare (Manga Alt Art SEC) from Royal Blood','Royal Blood','slab','BGS 9.5',607.21,None,tcgid=617173,
        note='Bought Dec 12 with the OP18 Lin Lin SP for $430. Value shown is the raw TCGplayer market ($607.21); slab value to check on Card Ladder and eBay.')
newcard('linlinSP18','Charlotte Linlin','ST34-004','SP (Special Alternate Art) from The Dominance of God','The Dominance of God','raw','',53.34,None,tcgid=735271)
newcard('rayleighSP09','Silvers Rayleigh','OP09-005','SP (Special Alternate Art) from A Fist of Divine Speed','A Fist of Divine Speed','raw','',39.92,None,tcgid=632507)
newcard('katakuriA11','Charlotte Katakuri','OP11-067','Alternate Art','A Fist of Divine Speed','raw','',12.12,None,ask=12.12,tcgid=632437,low=10.99)
newcard('viviW03s','Nefeltari Vivi','ST01-009','OP-03 Pre-Release Tournament Winner','One Piece Promotion Cards','slab','PSA 10',269.5,None,tcgid=497408,
        note='Bought Dec 12 with a Katakuri SP PSA 10 for $330. Value shown is the raw TCGplayer Near Mint market ($269.50); slab value to check on Card Ladder.')
newcard('katakuriSPs','Charlotte Katakuri','OP11-067','SP (Special Alternate Art) from The Time of Battle','The Time of Battle','slab','PSA 10',49.15,None,tcgid=695325)
newcard('yamatoA16','Yamato','OP16-098','Alternate Art','The Time of Battle','raw','',19.95,19.95,ask=19.95,tcgid=694641,low=18.60)
newcard('yamatoEB02A','Yamato','EB02-006','Alternate Art','Extra Booster: Anime 25th Collection','raw','',28.06,28.06,ask=28.06,tcgid=629096,low=24.80)
newcard('kobyW12','Koby','P-092','OP12 Release Event Winner','One Piece Promotion Cards','raw','',9.59,9.59,tcgid=649247)
newcard('zoroRP26','Roronoa Zoro','OP07-113','Regional Participation Pack 2026 Vol.1','One Piece Promotion Cards','raw','',27.15,27.15,ask=27.15,tcgid=686285,low=9.76)
newcard('boaA07','Boa Hancock','OP07-051','Seven Warlords of the Sea Binder Set (Alternate Art)','One Piece Promotion Cards','raw','',106.78,106.78,ask=106.78,tcgid=648101,low=59.99)
newcard('viviW03','Nefeltari Vivi','ST01-009','OP-03 Pre-Release Tournament Winner','One Piece Promotion Cards','raw','',269.5,269.5,ask=269.5,tcgid=497408,low=179.28)
newcard('pudding23','Charlotte Pudding','ST07-008','Offline Regional 2023 Participant','One Piece Promotion Cards','raw','',37.7,37.7,ask=37.7,tcgid=483195)
newcard('koalaCh','Koala','P-069','CS 25-26 Event Pack','One Piece Promotion Cards','raw','',9.38,9.38,tcgid=649621,
        note='Came in Dec 12 for the Regional Chopper plus $20 and sold the same day for $4.')


V = lambda cid: C[cid]['value']
# ---- in the order Alec listed them ----
sale('dodger', [('s_dodger',1,V('s_dodger'),None)], 675, 'Dodgers Luffy DON!! PSA 10 sold for $675')
sale('nami230', [('nami2',1,V('nami2'),None),('hancock3',1,V('hancock3'),None),('eb05box',1,V('eb05box'),None)], 230, 'OP14 Nami alt, EB03 Boa alt and an EB05 box sold for $230')
sale('juurou', [('juurouB',1,V('juurouB'),None)], 170, 'Zoro-Juurou SP (OP12 Legacy of the Master printing) sold for $170')
buy('law430', [('linlinSP18',53.34),('lawMbgs',607.21)], 430, 'Bought OP18 Lin Lin SP (raw) and Manga Law BGS 9.5 for $430, split by raw market')
sale('alts55', [('linlinA',1,V('linlinA'),None),('mr4A18',1,V('mr4A18'),None),('gloriosa',1,V('gloriosa'),None),('nojikoEB05',1,V('nojikoEB05'),None),('gloriosaEB05',1,V('gloriosaEB05'),None)], 55, 'Five alts (OP17 Lin Lin, Mr. 4, two Gloriosas, Nojiko) sold for $55')
sale('eb05law', [('eb05box',2,V('eb05box'),None),('law10',1,V('law10'),None)], 440, 'Two EB05 boxes and OP10 Law SP sold for $440')
sale('teach', [('teachS',1,V('teachS'),None)], 30, 'OP16 Teach SEC sold for $30')
sale('promo10', [('luffy',1,V('luffy'),None),('luffyP161b',1,V('luffyP161b'),None)], 10, 'OP17 promo Luffy and OP18 prerelease Luffy sold for $10')
sale('myera', [('myera',1,V('myera'),None)], 200, 'My Era...Begins!! alt sold for $200')
sale('lot48', [('namiDonWU3',1,V('namiDonWU3'),None),(None,2,5.25,'DON!! Card (World United Nami, prerelease promo)'),(None,2,6.64,'DON!! Card (World United Usopp, prerelease promo)'),
               ('bonney2',1,V('bonney2'),None),('hodyA',1,V('hodyA'),None),('sugarA',1,V('sugarA'),None),('namiEB05S',1,V('namiEB05S'),None),('luffyP161b',2,V('luffyP161b'),None)], 48,
     'DON!! lot with Bonney, Hody and Sugar alts, EB05 Nami SEC and two OP18 prerelease Luffys sold for $48')
sale('div109', [('divine',1,V('divine'),None),('linlinSP18',1,V('linlinSP18'),None),('cavSP16',1,V('cavSP16'),None)], 109, 'Divine Departure alt, OP18 Lin Lin SP and Cavendish SP sold for $109')
sale('zorosp', [('zoroSP',1,V('zoroSP'),None)], 290, 'Zoro SP sold for $290')
sale('namiw', [('namiW102',1,V('namiW102'),None)], 15, 'Nami Winner Pack card sold for $15')
trade('sommers', ['sommersA18'], [], ['yamatoA16'], -2, 'Sommers alt plus $2 for OP16 Yamato alt')
buy('slabs330', [('viviW03s',269.5),('katakuriSPs',49.15)], 330, 'Bought Vivi OP-03 prerelease winner PSA 10 and Katakuri SP PSA 10 for $330, split by raw market')
trade('big100', ['luffySEC18','linlin112A','shamSEC18b','shamSEC18c'], ['Galdino x4 (playables, not tracked)'], ['kobyW12','zoroRP26','boaA07','viviW03'], -100,
      'Luffy SEC, Lin Lin alt, two Shamrock SEC and four Galdinos plus $100 for Koby, Regional Zoro, OP07 Boa alt and Vivi prerelease winner')
buy('ray36', [('rayleighSP09',39.92),('katakuriA11',12.12)], 36, 'Bought Rayleigh SP and Katakuri alt for $36, split by market')
sale('slab25', [('s_nami',1,V('s_nami'),None),('t_p001',1,V('t_p001'),None)], 210, 'Nami and Luffy 25th Anniversary PSA 10s sold for $210')
sale('forfun', [('forFunBS6',1,V('forFunBS6'),None)], 3, 'For Fun Best Selection sold for $3')
sale('lot65', [('rayleighSP09',1,V('rayleighSP09'),None),('luffyEP9',1,V('luffyEP9'),None),('buggyL',1,V('buggyL'),None),('sanjiP64',2,V('sanjiP64'),None)], 65,
     'Rayleigh SP, Event Pack Vol. 9 Luffy (P-108), Buggy alt leader and two Sanji alts sold for $65')
trade('chopper', ['chopperORP2'], [], ['pudding23','koalaCh'], -20, 'Regional Chopper plus $20 for Pudding Offline Regional 2023 and Koala CS 25-26 Event Pack')
sale('baseshop', [('baseShopV1',2,V('baseShopV1'),None)], 92, 'Two Base Shop sets sold for $92')
# photo bundle split by Alec's tag prices
photo = [('luffy12',8),('franky2',6),('namiBS4',43),('otama',7),('okikuFest',3),('satoriWP4',5),(None,5),('odenRP',5),('kobyW12',8),('violaA',7)]
sale('photo78', [(cid,1,p,'Satori OP15-066 (Winner Pack 2026 Vol. 4)') for cid,p in photo], 78, 'Ten tagged cards from the case (photo) sold for $78, split by tag price')
for t in txns[-10:]: t['note'] = 'Part of $78 photo bundle, split by tag price' + ('' if t.get('cardId') else '. Not tracked before; logged at $0 cost basis')
trade('vivi', ['vivi'], [], ['yamatoEB02A'], -1, 'OP04 Vivi alt plus $1 for EB02 Yamato alt')
sale('koala', [('koalaCh',1,V('koalaCh'),None)], 4, 'Koala CS 25-26 Event Pack (P-069) sold for $4')
sale('zorotr', [('zoroTR15',1,V('zoroTR15'),None),('katakuriSPs',1,V('katakuriSPs'),None)], 170, 'Zoro TR and Katakuri SP PSA 10 sold for $170')

# show price tags seen in the photo
for cid, p in photo:
    if cid and cid != 'kobyW12':
        C[cid].setdefault('showTags', []).append({'date': D, 'price': float(p)})

S['deals'] += deals; S['txns'] += txns
S['lastShow'] = SHOW
import datetime; S['updated'] = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.000Z')
json.dump(S, open('state_new.json', 'w'))
json.dump({'deals': deals, 'txns': txns}, open('today.json', 'w'), indent=1)
cashin = sum(d['cash'] for d in deals if d['cash'] > 0)
cashout = sum(-d['cash'] for d in deals if d['cash'] < 0)
print('deals', len(deals), 'txns', len(txns), 'in', cashin, 'out', round(cashout,2), 'net', round(cashin - cashout, 2))
