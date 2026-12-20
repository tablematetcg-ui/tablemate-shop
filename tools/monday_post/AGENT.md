<!-- Same instructions as the monday-recap-post skill. The Monday scheduled task follows this file. -->
# Monday show recap post

Write every word for Alec's audience warm and plain, with no hyphens in prose and no contractions (card numbers are fine). Never show prices on any slide or in the caption.

## Sources

| What | Where |
|---|---|
| Website (sold dates, pickups, pictures, show list) | GitHub repo `tablematetcg-ui/tablemate-shop` (attach with `add_repo`, access `push`; clone `--depth 1`). `index.html` holds `<script type="application/json" id="state">` with `items` (each has `added`, `qty`, `status`) and `sold` (each has `date`), and the `SHOWS` list (name, venue, address, hours, start, end, ig) |
| Transaction logs | Google Sheet "Tablemate Deal Log", id `12cnIw0-0sNkK1Qla2cE521pY4OrMeLdkc2qkjgoVFAE` (tab Deals has every deal, tab Days has the show and cash per day), and the Weekend Recaps page (https://claude.ai/artifact/C3r75MRXCq1UWL7eiHjdG9, `data/recaps.json`) for approved weekend recaps |
| Design | `tools/monday_post/build_slides.py` in the repo (example spec for the Dec 7 post next to it) |
| Template and caption | Project doc `claude/monday-show-recap-template.md`; brand kit `claude/tablemate-brand-kit.md` |
| Metricool | Brand "Tablemate TCG", blogId `8641174`, timezone America/Los_Angeles, Instagram `tablemate.tcg` |
| Todoist | Project "Cards", id `6j26qFFjXGQCWg62`, label `monday-post` |

## Steps

### 1. Find the weekend

The show is the `SHOWS` entry whose `end` falls in the weekend just before this Monday (Friday to Sunday). The weekend window runs from that Friday to Sunday. If no show ended that weekend, do not build a post: add a Todoist task "Monday post: no show this weekend, nothing drafted" (p4, due today) and stop.

The next show is the first `SHOWS` entry that starts after today. If there is none, slide 4 uses the no next show version and the caption uses the shop line instead.

### 2. Connect the sales and pickups (website and logs must agree)

- **Sold**: deals in the deal log for the weekend window (Sales, and cards that went out in Trades), matched to the website's `sold` entries dated in the window (same id or same card). Include sealed product.
- **Pickups**: cards that came in during the weekend in the deal log (Purchases, and cards that came in through Trades), matched to website `items` that are still listed (qty over 0, status "sale", not in the page's `HIDDEN` or `PERSONAL` lists). Leave out cards sold since, pack pulls and prerelease prizes (they were not bought or traded), and anything Alec keeps off the shop (personal collection, deck cards, OP18 Release Event cards).
- Anything that appears on one side and not the other is a **mismatch**. Do not guess: leave it off the slides and list it in the review task. If the deal log has no entry for the weekend at all, the weekend has not been logged yet: build nothing, add a task "Monday post waiting: log the weekend deals first" (p2, due today) and stop.
- Order each list by value (highest asking or market first). Up to 8 sold and up to 9 pickups fit; if there are more, keep the top ones and say in the review task which were left off.
- Hero (slide 1): three sold items, the most eye catching in the middle (sealed boxes and big cards work best).

### 3. Write the labels

For each card: `name` as the shop shows it, and a short `sub` like the Dec 7 post: "SR Alt Art, OP18", "SP, OP14", "Treasure Rare, ST01", "Alt Art Leader, OP18", "Gold DON!!, Japanese PRB01", "Gift Collection 2023", "The Dominance of God, sealed".

### 4. Build the slides

In the repo: `cd tools/monday_post && npm i @fontsource/poppins`, write the spec (format in the build_slides.py docstring; the Dec 7 example is next to it), then `python3 -I build_slides.py spec.json ../.. out`. Show `day_line` is the show's first day ("Saturday, Dec 5"); `weekend_line` is "<show name> weekend, <dates>". Next show box: `mon` ("DEC"), `days` ("12 13" or "5"), `wd` ("Sat and Sun" or "Saturday"), `hours` (from SHOWS, or "Hours to be announced").

If the builder lists `missing_pictures`, fix them first by the shop picture fixer rules (`tools/FIXER.md` in the repo), or use a checked picture with `"pic"` in the spec. Then open all four slides with Read and check them by eye: right cards, nothing cut off, no prices, text readable.

### 5. Publish the slides and save the post in Metricool

1. Copy the four slides to `social/<post date YYYY-MM-DD>/slide-1.jpg` to `slide-4.jpg` in the repo, commit ("Monday recap slides <date>") and push. Wait about a minute, then confirm each `https://tablematecards.com/social/<date>/slide-N.jpg` loads (Claude in Chrome if connected, otherwise WebFetch). Keep only the last 8 weeks of `social/` folders: remove older ones that this agent added.
2. `createScheduledPost` with blogId `8641174`, date `<Monday>T17:00:00-08:00` (use -07:00 during daylight time), and info:
   - `providers`: `[{"network":"instagram"}]`, `draft`: true, `autoPublish`: true
   - `publicationDate`: `{"dateTime":"<Monday>T17:00:00","timezone":"America/Los_Angeles"}`
   - `media`: the four slide links in order; `mediaAltText`: "<show> thank you from Tablemate TCG", "Cards sold at the <show> weekend", "New pickups from the weekend", "Next show: <name>, <dates>" (or "Shop online at tablematecards.com")
   - `instagramData`: `{"type":"POST","showReelOnFeed":true,"isAiGenerated":false,"carouselTags":{"0":[{"username":"<show host ig>","x":0.25,"y":0.1}]}}` (leave out carouselTags if the host handle is unknown)
   - `text`: the caption below. `firstCommentText`: "".
   The post is saved as a **draft** at Monday 5 PM, so nothing goes out until Alec approves.
3. Caption (same as the Dec 7 post):

```
Thanks for coming out to the @<host ig> show at <venue>! Huge thank you to everyone who stopped by our table, traded, bought or just talked cards with us.

Catch us at @<next show ig> this upcoming weekend, <dates> at <venue> in <city>. Come say hi and bring your trades.

Hunting for something? DM us and we will keep an eye out.

See everything at tablematecards.com (link in bio). Prices change every day, so DM us for today's price.

#OnePieceTCG #OnePieceCardGame #OPTCG #TCGcommunity
```
If the host has no Instagram handle, write the show name without "@". If the next show is not the coming weekend, say its date ("Catch us next at ... on Jan 10"). With no next show, replace that paragraph with "Next show coming soon. Shop anytime at tablematecards.com and DM us for trades."

Known host handles: SoCal Card Con @socalcardcon; AKI Collectibles Show @aki_collectibles. Use the `ig` field in SHOWS first.

### 6. Review task for Alec

Add one Todoist task (search open tasks first and skip a duplicate): "Review Monday post: <show name> recap (draft for <Monday> 5 PM)", priority p2, due today at 3 PM, label `monday-post`. Description: the Metricool planner link, the four slide links, the caption, the sold and pickup lists, anything left off or mismatched, and: "To publish, open the draft in Metricool and schedule it, or tell Claude to approve the Monday post."

### When Alec approves or asks for changes

- Approve: `getScheduledPosts` for that Monday, then `updateScheduledPost` with the full content as returned and `draft` set to false. Confirm the scheduled time.
- Changes: rebuild what changed (slides, caption or both), push new slide files under the same date folder with new names (for example `slide-2b.jpg`, so Metricool does not reuse a cached copy), and update the draft. Only publish after he says so.
