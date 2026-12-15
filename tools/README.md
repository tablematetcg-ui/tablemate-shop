# Shop check tools

Used by the every 2 days shop picture check and the shop picture fixer agent. Not part of the shop page.

- `audit.py`: checks every listing and Just sold entry on both shops (this site and the Claude shop page) has a real picture, that hand picked pictures point at the right card, that the picture bundles are complete, and that both shops match.
- `find_card.py`: searches `data/catalog.json` (TCGplayer product id, number, rarity, picture slot, name, set).
- `slot_image.py`: pulls one picture out of the `img/N.webp` bundles (64 pictures per file; the `chunk` value in `data/catalog.json`).
- `link_check.py`: checks that every popup link opens the right TCGplayer product or eBay search (part of `audit.py`). `link_check_test.py` proves it catches wrong printings. `link_page.py` builds the side by side page Alec checks by eye.
