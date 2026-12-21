#!/usr/bin/env python3
"""Build the four Monday show recap slides (1080x1350 JPG) for @tablemate.tcg.

Usage: build_slides.py SPEC.json REPO_DIR OUT_DIR

REPO_DIR is a clone of tablematetcg-ui/tablemate-shop (its index.html state, trade.js picture maps,
data/catalog.json, img/ bundles, extra/ and assets/ give every card's picture, the same way the shop does).

SPEC.json:
{
 "show": {"name": "AKI Collectibles Show", "venue": "Haven City Market", "city": "West Covina",
          "day_line": "Saturday, Dec 5", "weekend_line": "AKI Collectibles Show weekend, Dec 5 and 6"},
 "sold":    [{"id": "kalifaA18", "name": "Kalifa", "sub": "SR Alt Art, OP18"}, ...],   up to 9, best first (9 switches to a 3 by 3 grid)
 "sold_more": [...],  optional, up to 9 more sold cards (9 switches to a 3 by 3 grid); adds a second sold slide ("More off the table") right after slide 2
 "pickups": [{"id": "namiTRst01", "name": "Nami", "sub": "Treasure Rare, ST01"}, ...], up to 9, best first
 "hero":    ["kalifaA18", "op18box", "lawEB02A"],   3 sold ids for the slide 1 fan (middle one gets the SOLD tag)
 "next": {"label": "Catch us next weekend", "name": "SoCal Card Con", "venue": "STC Rowland Legacy",
          "address": "18993 Colima Rd, Rowland Heights", "mon": "DEC", "days": "12 13", "wd": "Sat and Sun",
          "hours": "Hours to be announced"}   or null for the no next show version
 "no_next_label": "See you in 2027"   optional, replaces "Next show coming soon" when next is null
}
An entry may give "pic": "<path to an image file>" to override the shop picture.
Prints a JSON summary; any card without a picture is listed under "missing_pictures" and the slide is not built.
"""
import base64, html, io, json, os, re, struct, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "node_modules", "@fontsource", "poppins", "files")
LOGO_SMALL = "assets/d33fc1ce2723b707d978aaa1853d08d6.webp"   # mascot, 240x135, navy background
LOGO_BIG = "assets/fea52ca7112adc24ad0998d719c2c137.webp"     # mascot with Tablemate TCG wordmark, 640x585

def state_of(repo):
    s = open(os.path.join(repo, "index.html"), encoding="utf-8").read()
    return json.loads(re.search(r'id="state"[^>]*>(.*?)</script>', s, re.S).group(1))

def js_map(src, name, val):
    m = re.search(r"const " + name + r"=\{(.*?)\};", src, re.S)
    if not m: return {}
    if val == "str": return dict(re.findall(r'(\w+):"([^"]*)"', m.group(1)))
    return {k: int(v) for k, v in re.findall(r"(\w+):(\d+)", m.group(1))}

class Pics:
    def __init__(self, repo):
        self.repo = repo
        self.st = state_of(repo)
        tj = open(os.path.join(repo, "trade.js"), encoding="utf-8").read()
        self.EX, self.HS = js_map(tj, "EXTRA_ART", "str"), js_map(tj, "HAND_SLOT", "int")
        self.chunk = json.load(open(os.path.join(repo, "data", "catalog.json"))).get("chunk", 64)
        self.sold_art = {x["id"]: x.get("art") for x in self.st.get("sold", []) if x.get("art")}

    def _file(self, p):
        if not p or p.startswith(("/_blob/", "http", "data:")): return None
        f = os.path.join(self.repo, p.split("?")[0].lstrip("/"))
        return open(f, "rb").read() if os.path.exists(f) else None

    def _slot(self, s):
        i = s - 1; n, pos = divmod(i, self.chunk)
        f = os.path.join(self.repo, "img", f"{n}.webp")
        if not os.path.exists(f): return None
        buf = open(f, "rb").read()
        k = struct.unpack_from("<I", buf, 0)[0]
        lens = struct.unpack_from(f"<{k}I", buf, 4)
        off = 4 + 4 * k + sum(lens[:pos])
        return buf[off:off + lens[pos]]

    def get(self, cid, override=None):
        if override and os.path.exists(override): return open(override, "rb").read(), "override"
        for p in (self.st.get("photos") or {}).get(cid) or []:
            b = self._file(p)
            if b: return b, "photo"
        for p, src in (((self.st.get("art") or {}).get(cid), "art"), (self.sold_art.get(cid), "art"), (self.EX.get(cid), "extra")):
            b = self._file(p)
            if b: return b, src
        if cid in self.HS:
            b = self._slot(self.HS[cid])
            if b: return b, "slot"
        return None, None

def data_uri(b, max_w=520):
    im = Image.open(io.BytesIO(b))
    alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
    im = im.convert("RGBA" if alpha else "RGB")
    if im.width > max_w: im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    out = io.BytesIO()
    if alpha:
        im.save(out, "PNG"); return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode()
    im.save(out, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode()

def font_css():
    css = []
    for w in (400, 500, 600, 700, 800):
        f = os.path.join(FONT_DIR, f"poppins-latin-{w}-normal.woff2")
        if os.path.exists(f):
            b64 = base64.b64encode(open(f, "rb").read()).decode()
            css.append(f"@font-face{{font-family:Poppins;font-weight:{w};src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return "\n".join(css)

E = html.escape
BASE = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:Poppins,sans-serif;-webkit-font-smoothing:antialiased}
.slide{width:1080px;height:1350px;position:relative;padding:72px 76px;display:flex;flex-direction:column}
.navy{background:#0D1B36;color:#fff}.light{background:#EEF1F7;color:#0D1B36}.gold{background:#F6B519;color:#0D1B36}
.lock{display:flex;align-items:center;gap:14px;font-weight:700;font-size:34px;font-style:italic}
.lock img{height:54px}.pill{background:#F6B519;color:#0D1B36;border-radius:10px;padding:2px 12px;font-size:20px;font-weight:800;font-style:normal}
.handle{color:#F6B519;font-weight:600;font-size:26px}
.h1{font-weight:800;line-height:1.02;letter-spacing:-2px}
.sub{font-size:28px;opacity:.75;margin-top:10px}
.grid{display:grid;gap:26px 22px;margin-top:40px}
.tile .box{position:relative;border-radius:16px;display:flex;align-items:center;justify-content:center;height:200px}
.tile img{height:178px;max-width:92%;object-fit:contain;border-radius:6px;box-shadow:0 6px 14px rgba(0,0,0,.25)}
.tile .nm{font-weight:700;font-size:23px;margin-top:12px;line-height:1.2}
.tile .vr{font-size:17px;opacity:.7;margin-top:2px;line-height:1.3}
.badge{position:absolute;top:10px;right:-8px;font-weight:800;font-size:19px;color:#fff;padding:3px 12px;border-radius:6px;transform:rotate(-8deg);letter-spacing:1px}
.bar{margin-top:auto;background:#0D1B36;color:#fff;border-radius:18px;padding:26px 30px;display:flex;justify-content:space-between;align-items:center;font-size:25px;gap:20px}
.mark{position:absolute;top:72px;right:76px;height:64px}
"""

def tiles(cards, cols, box_bg, badge, badge_bg, tile_h):
    out = []
    for c in cards:
        out.append(f'<div class="tile"><div class="box" style="background:{box_bg};height:{tile_h}px"><img src="{c["uri"]}" style="height:{tile_h-24}px">'
                   f'<span class="badge" style="background:{badge_bg}">{badge}</span></div>'
                   f'<div class="nm">{E(c["name"])}</div><div class="vr">{E(c.get("sub",""))}</div></div>')
    return f'<div class="grid" style="grid-template-columns:repeat({cols},1fr)">' + "".join(out) + "</div>"

def slide1(spec, hero, logo_small):
    sh = spec["show"]
    fan = ""
    rots, xs, zs = [-12, 0, 12], [-230, 0, 230], [1, 3, 2]
    for i, c in enumerate(hero[:3]):
        j = i if len(hero) == 3 else 1 if len(hero) == 1 else [0, 2][i]
        tag = '<div style="position:absolute;left:50%;bottom:60px;transform:translateX(-50%) rotate(-8deg);background:#D8322A;color:#fff;font-weight:800;font-size:64px;padding:10px 38px;border-radius:14px;box-shadow:0 10px 24px rgba(0,0,0,.35);letter-spacing:2px">SOLD</div>' if j == 1 else ""
        fan += (f'<div style="position:absolute;left:50%;top:0;transform:translateX(calc(-50% + {xs[j]}px)) rotate({rots[j]}deg);z-index:{zs[j]}">'
                f'<img src="{c["uri"]}" style="height:{380 if j==1 else 340}px;border-radius:12px;border:4px solid #fff;background:#fff;box-shadow:0 18px 40px rgba(0,0,0,.45);display:block">{tag}</div>')
    return f"""<div class="slide navy">
 <div style="display:flex;justify-content:space-between;align-items:center"><div class="lock"><img src="{logo_small}">Tablemate <span class="pill">TCG</span></div><div class="handle">@tablemate.tcg</div></div>
 <div style="display:flex;align-items:center;gap:18px;margin-top:46px"><span style="background:#F6B519;color:#0D1B36;font-weight:700;font-size:28px;padding:8px 18px;border-radius:10px">{E(sh['name'])}</span><span style="font-size:26px;color:#B6C2D8">{E(sh['venue'])}{', ' + E(sh['city']) if sh.get('city') else ''}</span></div>
 <div class="h1" style="font-size:118px;margin-top:30px">Thanks for<br>coming out!</div>
 <div style="font-size:30px;color:#D5DDEB;line-height:1.45;margin-top:26px;max-width:860px">Huge thank you to everyone who stopped by our table, traded, bought or just talked cards with us. Here is what went home with you and what we picked up.</div>
 <div style="position:relative;height:430px;margin-top:40px">{fan}</div>
 <div style="margin-top:auto;border-top:2px solid #24407A;padding-top:28px;display:flex;justify-content:space-between;font-size:27px"><span style="color:#B6C2D8">{E(sh.get('day_line',''))}</span><span style="color:#F6B519;font-weight:600">Swipe for sales and new pickups &rarr;</span></div>
</div>"""

def slide2(spec, sold, logo_small, title="Off the table"):
    n = len(sold); cols = 3 if n > 8 else 4 if n > 3 else max(n, 1); h = 200 if n > 8 else 250 if n > 4 else 300
    return f"""<div class="slide light"><img class="mark" src="{logo_small}" style="border-radius:10px">
 <div class="h1" style="font-size:{96 if len(title) < 14 else 80}px">{E(title)}</div><div class="sub">{E(spec['show'].get('weekend_line',''))}</div>
 {tiles(sold, cols, '#DDE3EE', 'SOLD', '#D8322A', h)}
 <div class="bar"><span>Hunting for one of these? DM us and we will keep an eye out.</span><span class="handle">@tablemate.tcg</span></div></div>"""

def slide3(spec, picks, logo_small):
    n = len(picks); cols = 3 if n > 2 else max(n, 1); h = 200 if n > 6 else 240
    return f"""<div class="slide gold"><img class="mark" src="{logo_small}" style="border-radius:10px">
 <div class="h1" style="font-size:96px">New pickups</div><div class="sub" style="opacity:.85">Fresh on the table from this weekend&rsquo;s buys and trades</div>
 {tiles(picks, cols, '#FBD979', 'NEW', '#1F6FE0', h)}
 <div class="bar"><span>All available now. DM for today&rsquo;s price.</span><span class="handle">@tablemate.tcg</span></div></div>"""

def slide4(spec, logo_big):
    nx = spec.get("next")
    pills = '<div style="margin-top:auto;display:flex;gap:18px;justify-content:center"><span style="background:#F6B519;color:#0D1B36;font-weight:700;font-size:28px;padding:16px 30px;border-radius:40px">DM @tablemate.tcg</span><span style="border:2px solid #24407A;font-weight:600;font-size:28px;padding:14px 30px;border-radius:40px">tablematecards.com</span></div>'
    head = f'<img src="{logo_big}" style="height:300px;align-self:center">'
    if not nx:
        return f"""<div class="slide navy" style="text-align:center">{head}
 <div style="color:#F6B519;font-weight:600;font-size:30px;margin-top:30px">{E(spec.get('no_next_label') or 'Next show coming soon')}</div>
 <div class="h1" style="font-size:84px;margin-top:10px">Shop online anytime</div>
 <div style="font-size:31px;line-height:1.45;margin-top:40px;color:#E6ECF5">One Piece and Pokemon singles, PSA slabs and sealed. Buying and trading too.</div>
 <div style="font-size:25px;color:#B6C2D8;margin-top:16px">Prices move fast, so DM us for today&rsquo;s price.</div>{pills}</div>"""
    return f"""<div class="slide navy" style="text-align:center">{head}
 <div style="color:#F6B519;font-weight:600;font-size:30px;margin-top:30px">{E(nx.get('label','Catch us next weekend'))}</div>
 <div class="h1" style="font-size:96px;margin-top:6px">{E(nx['name'])}</div>
 <div style="background:#182E5A;border:2px solid #24407A;border-radius:22px;padding:28px;margin-top:44px;display:flex;gap:30px;align-items:center;text-align:left">
  <div style="background:#F6B519;color:#0D1B36;border-radius:14px;width:180px;height:180px;display:flex;flex-direction:column;align-items:center;justify-content:center;flex:none">
   <div style="font-size:26px;font-weight:600">{E(nx.get('mon',''))}</div><div style="font-size:54px;font-weight:800;line-height:1.05">{E(nx.get('days',''))}</div><div style="font-size:21px;font-weight:600">{E(nx.get('wd',''))}</div></div>
  <div><div style="font-size:36px;font-weight:700">{E(nx.get('venue',''))}</div><div style="font-size:26px;color:#B6C2D8;margin-top:8px">{E(nx.get('address',''))}</div><div style="font-size:23px;color:#8E9BB5;margin-top:8px">{E(nx.get('hours',''))}</div></div></div>
 <div style="font-size:31px;line-height:1.45;margin-top:44px;color:#E6ECF5">One Piece and Pokemon singles, PSA slabs and sealed. Buying and trading too.</div>
 <div style="font-size:25px;color:#B6C2D8;margin-top:16px">Prices move fast, so DM us for today&rsquo;s price.</div>{pills}</div>"""

def main():
    spec_path, repo, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    spec = json.load(open(spec_path))
    pics = Pics(repo)
    missing, sources = [], {}
    def resolve(lst):
        res = []
        for c in lst:
            b, src = pics.get(c["id"], c.get("pic"))
            if not b: missing.append(c["id"]); continue
            sources[c["id"]] = src
            res.append(dict(c, uri=data_uri(b)))
        return res
    sold, picks = resolve(spec.get("sold", [])[:9]), resolve(spec.get("pickups", [])[:9])
    more = resolve(spec.get("sold_more", [])[:9])
    by_id = {c["id"]: c for c in sold}
    hero = [by_id[i] for i in spec.get("hero", []) if i in by_id][:3] or sold[:3]
    small = data_uri(open(os.path.join(repo, LOGO_SMALL), "rb").read())
    big = data_uri(open(os.path.join(repo, LOGO_BIG), "rb").read(), 640)
    if missing:
        print(json.dumps({"ok": False, "missing_pictures": missing}, indent=1)); sys.exit(2)
    slides = [slide1(spec, hero, small), slide2(spec, sold, small)] + ([slide2(spec, more, small, "More off the table")] if more else []) + [slide3(spec, picks, small), slide4(spec, big)]
    from playwright.sync_api import sync_playwright
    files = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, body in enumerate(slides, 1):
            pg.set_content(f"<!doctype html><html><head><meta charset=utf-8><style>{font_css()}{BASE}</style></head><body>{body}</body></html>")
            pg.wait_for_timeout(400)
            f = os.path.join(out, f"slide-{i}.jpg"); pg.screenshot(path=f, type="jpeg", quality=90, full_page=False)
            files.append(f)
        b.close()
    print(json.dumps({"ok": True, "slides": files, "picture_sources": sources}, indent=1))

if __name__ == "__main__":
    main()
