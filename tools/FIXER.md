<!-- Same instructions as the shop-picture-fixer skill. The every 2 days shop check follows this file. -->
# Shop picture fixer

The shop check (a scheduled task every 2 days) audits both shops and lists issues. This agent fixes every **picture** issue on its own, by any reasonable means, and keeps the shop's files tidy. Anything that is not a picture problem goes to Alec as a Todoist task; he handles those.

Write in Alec's style: warm, plain, no contractions, no hyphens in prose (card numbers are fine).

## The two shops

| Shop | Where | Picture rules |
|---|---|---|
| tablematecards.com | GitHub repo `tablematetcg-ui/tablemate-shop` (GitHub Pages, live from `main`). Attach with `add_repo` (access `push`), clone with `--depth 1` | Pictures go in `extra/` (named `tcg-<listing id>.webp`) or `assets/ext/` |
| Claude shop page | Artifact slug `f8b5b90b-a44c-487b-910d-ef08b27ce5d4` (https://claude.ai/artifact/XiHLb1xhfMATvpfGMCmnjm). **Public**: every change passes `shared_live: "public"` and `artifact_title: "Tablemate TCG Shop"` | Capped at 512 files. **Never add picture files here.** Upload pictures with `upload_asset` (stored images do not count toward the cap) and point at `/_blob/<id>` |

Both shops share the same code. A listing's picture comes from, in order: its photos, `STATE.art`, the `EXTRA_ART` map in `trade.js` (a file path), the `HAND_SLOT` map in `trade.js` (a picture slot in the card catalog), then an automatic guess by name. A guess can show the wrong card or nothing, so every listing and Just sold entry should end up pinned by one of the first four.

Tools in the repo's `tools/` folder: `audit.py` (the check), `find_card.py` (catalog search), `slot_image.py` (pulls a picture out of the `img/N.webp` bundles; 64 pictures per file, the `chunk` value in `data/catalog.json`).

## What counts as a picture issue (fix it)

From the audit report (`issues` with `fix: "picture"`) or the live check:

- `guessed_picture`: nothing pinned, the shop is guessing.
- `missing_picture_file`: the picture it points at does not exist.
- `bad_slot` or `wrong_picture`: a `HAND_SLOT` that is out of range or points at a different card number.
- `script_tag_mismatch`: one shop loads an older `trade.js` version tag.
- A broken or blank image on the live site.

Everything else (`shops_out_of_sync`, `shop_behind_tracker`, `bundle_problem`, `near_file_limit`, page errors, a card you cannot identify, a picture you cannot find anywhere) is a **bigger issue**: flag it, do not fix it.

## How to fix a picture

For each picture issue, by listing id (the same id is used on both shops):

1. **Know the exact card.** Read the listing's name, number, version and set from the shop's state. Search the catalog: `python3 -I tools/find_card.py data/catalog.json <number> <words>`. The right match has the same number AND the same version (Alternate Art, SP, Parallel, Treasure Rare, Manga, Winner, promo event, printing set). Sealed products have no number; match by product name. If two versions fit and the listing does not say which, that is a bigger issue: flag it.
2. **Get the picture.** Since Dec 17, 2026 (Alec: the small pictures look bad) every listing needs a full size picture, about 500 px wide or more. Catalog slots are only 170 px wide and look blurry, so use one only as a stopgap until the TCGplayer picture is saved. Go to TCGplayer first. Save cards with rounded transparent corners, and sealed boxes as a cutout with a transparent background (no white square), as `extra/hd-<listing id>.webp`. The order below is for finding a picture at all:
   - **Catalog slot (no new files).** If the catalog match has a slot, pull it with `python3 -I tools/slot_image.py img <slot> /tmp/<id>.webp 64` and pin it with a `HAND_SLOT` entry.
   - **Existing picture.** If another listing already has a picture for the same card (same `EXTRA_ART` file, same art file), reuse that path. Do not add a second copy.
   - **TCGplayer.** Find the product id (the catalog's first column, or a TCGplayer search with WebSearch, or in Claude in Chrome). Add `"<listing id>": "https://tcgplayer-cdn.tcgplayer.com/product/<product id>_in_1000x1000.jpg"` to `data/remote-art.json` in the repo and push. The repo's "Save product pictures" workflow saves it to `assets/ext/<listing id>.img` within a minute or two; pull, then convert it.
   - **Other sources.** If TCGplayer has no picture (Japanese cards, some promos), get one through Claude in Chrome from the official One Piece card list, Collectr or a store listing, by saving the image from the page.
   - If nothing works, flag it to Alec and ask for a photo.
3. **Check it by eye.** Convert to webp, 500 px wide at most, quality about 82, under about 120 KB. Open it with Read and confirm it is the same card: character, artwork, frame, stamp or event logo. Same name and number is not enough; printings share those.
4. **Pin it on both shops.**
   - Website: catalog slot → `HAND_SLOT` entry; file → save as `extra/tcg-<listing id>.webp` and add an `EXTRA_ART` entry.
   - Claude shop: catalog slot → the same `HAND_SLOT` entry; file → `upload_asset`, then an `EXTRA_ART` entry pointing at the returned `/_blob/<id>`.
   Keep the two `trade.js` files identical except for those `/_blob` paths. Run `node -e "new Function(require('fs').readFileSync('trade.js','utf8'))"` to confirm it still parses.
5. **Make visitors load it.** Whenever `trade.js` changes, bump its version tag in `index.html` on both shops (`trade.js?v=<yyyymmdd><letter>`). On the Claude shop, change only that text with `edit_version` on `index.html`; never republish its whole `index.html` (its inventory updates itself). Publish the Claude shop's `trade.js` with `publish_files` (patch mode, `base_version` from `get_artifact`). Commit and push the website with a message naming the cards.

## Price reference links

Every card popup has one link. Singles and sealed go to TCGplayer, graded slabs go to eBay sold listings (free to view, no Card Ladder subscription needed). The data lives in `trade.js`, on both shops:

- `TCG_ID` (listing id: TCGplayer product id) for singles and sealed. The id is in the tracker (`tcg.id`), the catalog's first column, or the product page address. The printing must match the listing, not only the card number. Never enter a guess: a listing with no entry shows a TCGplayer search for its card number.
- `TCG_LABEL` (custom button text). `TCG_EN` is empty on purpose: Alec does not want a Japanese card linked to the English version (Dec 15, 2026), so raw Japanese cards go in `EBAY_Q` instead.
- `EBAY_Q` (listing id: search words, such as "Mihawk OP14-119 Manga") for slabs. The popup adds the grade. Use character, card number and the word that sets the version apart. A slab with no entry gets a search built from its name, number and version.

Add the entry whenever a listing is added, in the same edit as its picture, and bump the `trade.js?v=` tag. `audit.py` checks every link on every run (next section).

## Checking the links

`audit.py` runs `link_check.py` on both shops. It compares the card number, name, version and set of each listing with the product its button opens, and the search words of each slab. Issues come out with `fix: "link"`:

- `wrong_link`: the link and the listing disagree. `links_differ`: the two shops do not hold the same links. `no_link`: the button opens a search. All three are bigger issues: add a Todoist task with the listing, what the link opens now, and the product you recommend (id, name and address). Do not change the link on your own, because the listing itself may be what is wrong. Alec decides.
- `unknown_link`: nobody has read that product page yet (it is newer than the catalog). With Claude in Chrome, open `https://www.tcgplayer.com/product/<id>?Language=English`, read the product name, set and card number from the page, and add them to `data/link-titles.json` with today's date in `read`. Copy what the page says, never what the listing says. Run the audit again: it now passes or becomes a `wrong_link`. If Chrome is not connected, flag it.

If you change the rules in `link_check.py`, run `python3 tools/link_check_test.py .` after: it links every listing to each wrong printing of the same card number and must catch all of them (193 of 193 on Dec 15, 2026).

Alec checks by eye on the private "Tablemate link check" page (https://claude.ai/artifact/HDbJuHENefJDpV6tESv2o3, slug `83544989-6cd7-4c56-942d-a73a5a2f0eca`), which shows both pictures side by side. Whenever listings or links changed since the date on that page, rebuild it with `python3 tools/link_page.py . <out folder>` and publish its three files there with `publish_files` (patch mode). His Right and Wrong marks stay on his device; when he pastes a list of wrong ones, fix those links on both shops.

## More than one copy of a card

A copy bought at a different cost keeps its own row in the tracker, the feed and both shops. The shop joins identical rows (same card, version, set and condition) into one listing and adds up the quantity (`items()` in `index.html`), so two rows for one card are correct: never delete one as a duplicate. In the audit, `items` counts rows and `listings_shown` counts what a visitor sees. Compare the live page's listing count with `listings_shown`. If a card shows twice on the shop, its rows are worded differently (version, set or grade): flag it with the wording to use.

## File management

- Do not leave a listing on a catalog slot (170 px, blurry). See step 2.
- Never add files to the Claude shop page; it is near its file cap by design. Use `upload_asset`.
- One picture per card. Reuse before adding; never keep two copies of the same picture under different names.
- Keep picture files small (500 px wide, webp). Delete the downloaded `.img` original only if the repo workflow did not create it for another listing; when in doubt, leave it.
- Never delete or move a picture another listing uses, and never remove files you did not add in this run. Pictures that look unused go in the report for Alec to decide.

## Check, then report

1. Run the audit again (same inputs as the check) and confirm the picture issues are gone.
2. If Claude in Chrome is connected, open https://tablematecards.com in a new tab, wait for it to load, scroll to the bottom, and confirm in `javascript_tool` that no `img` is broken (`complete && naturalWidth === 0`), no placeholder boxes are left (`.ph`), and the fixed listings show their new pictures. Close the tab. (Claude in Chrome may refuse claude.ai pages; the Claude shop is checked by its files.)
3. **Todoist** (project "Cards", id `6j26qFFjXGQCWg62`, label `shop-check`): for each bigger issue, add one task titled `Shop check: <short issue>` with the details, what you found, and your recommendation in the description, priority p2, due today. Before adding, search open tasks with the same title and skip duplicates. If you fixed pictures, add one task `Shop check <date>: fixed <n> pictures` (priority p4, due today) listing each card and where its picture came from, so Alec sees what changed.
4. Add the run to the project doc `claude/shop-health-log.md` (newest first; keep the last 15 runs; read it, change it, write it back): date, counts, fixed, flagged, anything you could not do.

If Claude in Chrome is not connected, say so in the log and the summary task, and rely on the file audit.
