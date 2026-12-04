# Garage sale pages

`index.html` and `hu/index.html` (one folder up) are edited by hand, as before.
The item pages, the LEGO group page and `sitemap.xml` are written by `build.py` from `items.json`:

    python3 garage-sale/_src/build.py

Commit what it writes. There is nothing else to install or deploy.

- Changed a price or a text: edit `items.json` and the card on both listing pages, set `UPDATED` in `build.py`, run it.
- Sold something: remove it from `items.json` and from both listing pages (card and `ItemList`), delete its two folders, run it.
- New item: add it to `items.json`, add its photos to `img/` (`key.jpg`, `key-600.webp`, `key-1200.webp`), add its card and
  `ItemList` entry to both listing pages, run it.
