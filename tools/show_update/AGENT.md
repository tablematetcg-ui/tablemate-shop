# Show transactions update: the rulebook

Use this every time Alec sends a list of show transactions (sales, buys, trades), in chat or from the Show night trade log task. The Dec 12, 2026 SoCal Card Con Day 1 update is the worked example and the template: `examples/2026-12-12/` (deal script and picture spec) and the recap doc https://claude.ai/artifact/A6wgNzdSYxBaLrwoKzhyM9.

Write everything Alec reads warm and plain, with no hyphens in prose and no contractions (card numbers are fine).

## How it starts (Alec's rule, Dec 13, 2026)

- **Trigger:** Alec sends the day's list (or photos through the day) and says to recap it for the end of the day, on any show day. The show night trade log task also starts this flow by itself at 8:42 PM on any Saturday or Sunday that falls inside a show in `SHOWS`.
- **Gate:** first send Alec the full numbered list (every deal, every card matched to its exact version, cash per deal, day totals) plus the picture panels. Change NOTHING until he confirms the list is correct in his own words. Apply his corrections and show the list again if anything changed.
- **After he confirms:** apply to every place in the table below in one go, Collectr, Card Ladder and the PSA collection included (every show day, not only the last), then build the picture recap doc.
- **Last day of a show:** also add the whole show to the Weekend Recaps page (https://claude.ai/artifact/C3r75MRXCq1UWL7eiHjdG9, `data/recaps.json`), so the Monday recap post can build from it.
- **Deal log (since Dec 20, 2026):** Google Sheet "Tablemate Deal Log", id `12cnIw0-0sNkK1Qla2cE521pY4OrMeLdkc2qkjgoVFAE`, replaces `claude/deal-log.md`. Every update adds one row per deal to the Deals tab and one row per day to the Days tab (copy the formulas down; set Cloud sync and Computer sync). The tab "How it works" explains the columns.

## Places that must stay in sync (all of them, every update)

| Place | Where | How |
|---|---|---|
| One Piece Inventory Tracker | artifact slug `63e216dc-10d7-4357-b596-8c48fe89d8ff` | Read `index.html` with read_file (paths), take the JSON in `<script type="application/json" id="state">` (the one that parses), change it, put it back, `publish_files` with `base_version`. Never rebuild the page by hand. |
| Shop feed | Drive folder `1NOlyHc7LUPkutCNz7b_2NdmO6ECA_u-R`, file `tablemate-shop-feed.json` | Same rules as the tracker's `feedItems` and `feedSold` (qty over 0; not hold, grading, incoming or sold; 16 newest sold, names only). Upload the new file, then trash the older copy. The Claude shop page reads this feed by itself. |
| tablematecards.com | this repo, `index.html` state `items`, `sold`, `updated` | Same items and sold as the feed. Commit and push. |
| Claude shop page | artifact slug `f8b5b90b-a44c-487b-910d-ef08b27ce5d4` (public: `shared_live` "public", `artifact_title` "Tablemate TCG Shop") | Only `trade.js` (publish_files patch) and the `trade.js?v=` tag in `index.html` (edit_version). Never republish its `index.html`. |
| Google Sheet | `1JND5qqOV6Ma323FPtJl3pAqrSi9kBlMOnzOY_v2m0eQ`, tab `Untitled` | Row order = the tracker `sheet.base` keys (check column A first). Update Qty (column G) and any changed cells; append new cards as full rows A to M. |
| Collectr | app.getcollectr.com, Main portfolio and the For Sale or Trade portfolio | Remove what sold or traded out; add what came in with its cost basis. Deck cards go in Main only; personal collection never in For Sale or Trade; preorders only once they arrive. |
| Card Ladder | Alec's collection | PSA 10 slabs only: remove sold slabs, add new ones by cert number with purchase price. |
| PSA website collection | psacard.com, My Collection | Slabs: remove sold, add new by cert number. |

Collectr, Card Ladder and PSA run in Alec's Chrome (Claude in Chrome). Update them every time transactions are logged, not only on the last show day. If Chrome cannot be reached or a site wants a sign in, stop retrying and list exactly what is left on each site.

## Steps

1. **Read first.** Pull the tracker state, the shop `index.html` and `trade.js`, and the sheet column A. Note every version id.
2. **Match every card** to a tracker card (name, number, version, grade, quantity). Use the price tags in any photo Alec sends to tell copies apart (each card's `showTags`). Cards he never tracked are logged with $0 cost basis and said so. A card that comes in and goes out the same day still gets its own card record (qty 0 at the end).
3. **Ask before writing** (AskUserQuestion, up to 4 at a time) whenever a deal has no verb (sold or bought?), a trade has no direction or no side for the cash, a version or printing is unclear, or a card is not in the tracker. Offer the likely choice first, and say what the tracker holds. When he gives a TCGplayer link, use that exact product.
4. **Price new cards on TCGplayer** in Chrome by reading the product page (`/product/<id>?Language=English`): Near Mint market, lowest listing, most recent sale. Do not call TCGplayer APIs. Slabs: raw market as a placeholder value, with a note to check Card Ladder and eBay.
5. **Value rules.** Bundles (sales and buys) split by market value; a photo bundle splits by Alec's tag prices. Cards traded in carry their TCGplayer Near Mint market as cost basis and asking price. Cash in a trade: positive when Alec received it, negative when he paid. Write deals with `deals_lib.py` (copy `examples/2026-12-12/apply.py`, replace the deal list, keep Alec's order). Deal ids are `d<YYYYMMDD>_<key>`, transactions `t<YYYYMMDD>_<key><n>`, `show` = the show name from `SHOWS`.
6. **Apply to every place** in the table above, then pin a checked picture for every new listing and every new Just sold entry (rules in `../FIXER.md`; catalog slot first). Add the price reference link of every new listing in `trade.js` (both shops): the exact TCGplayer product id in `TCG_ID` for singles and sealed, eBay search words in `EBAY_Q` for slabs (see `../FIXER.md`). Run `../audit.py` and fix what it finds.
7. **Build the recap doc** (Claude Docs, a new doc per show day, title `<Show name> Day <n> show update`). Same sections and order as the Dec 12 doc:
   1. **Day at a glance**: one lead sentence with the net cash, then a table: Sales (count, $), Buys (count, $), Cash paid on trades, Net cash, Sale price against market (%), Inventory market value before and after, Profit where cost is known. One line naming the biggest sold items with no cost on file.
   2. **Sales**: table # / What sold / Price, in Alec's order, then the sales picture panel.
   3. **Purchases**: table Bought / Paid / Cost basis by card / Where it went, then the purchases picture panel.
   4. **Trades**: lead with value in against value out plus cash, table Gave / Got / Cash / Value out / Value in, then the trades picture panel.
   5. **Inventory changes and open items**: what came in and stays for sale (table Card / Version / Cost basis / Market), then a checklist of open items (slab pricing, anything unconfirmed, untracked cards).
   Picture panels: write a spec like `examples/2026-12-12/pictures.json` (every card with its name and number under it, slabs marked PSA 10 or BGS grade, quantities as x2), run `python3 -I picture_sheets.py spec.json <pics dir> <out dir>`, look at each panel by eye, upload the JPEGs to the doc (upload_asset, then a blob, then `![alt](blob/<id>)` after each table). Pictures come from the shop: `STATE.art`, `EXTRA_ART`, `HAND_SLOT` (via `../slot_image.py`), or TCGplayer through `data/remote-art.json`.
8. **Check** every number against the deal list (cash in, cash out, net), confirm the website loads with no broken pictures, then tell Alec in a few lines: net cash, what changed, the doc link, and anything still open.

When Alec corrects a card afterwards (version, picture, direction), fix it in every place in the table and in the recap doc, including its picture panel and totals.
