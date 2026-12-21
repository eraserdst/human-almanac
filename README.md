# Human Almanac

Source for [humanalmanac.org](https://humanalmanac.org), served by GitHub Pages.

## Editing the text (Alex)

All entry and Common Claims prose lives in **[content.md](content.md)** — one
manuscript file, plain Markdown. To change the site's writing:

1. Open `content.md` in this repo and click the pencil (Edit) icon.
   Or press `.` on the repo page for a full editor (github.dev).
2. Find the entry (Ctrl/Cmd+F), rewrite whatever you like under its
   `##` headings.
3. Commit. A GitHub Action rebuilds the site text and it goes live in
   a minute or two.

Don't change the `[id: ...]` tags or `##` heading names. If something is
malformed the build refuses to publish and the old text stays live — check
the repo's **Actions** tab, or ask Bart. Full rules are at the top of
content.md.

Numbers, figures, estimate records, and sources are not in content.md;
they live in `index.html` and change through Bart / the Human Almanac Space.

## How it works

- `index.html` — the whole site (design, figures, data, instruments),
  exported from the Human Almanac Space. It loads `text-overrides.js`
  before its main script; after the built-in ENTRIES/CLAIMS data, a small
  applier overwrites every prose field with the content.md version.
  So **content.md wins** over whatever prose an export contains.
- `content.md` — the manuscript; source of truth for all entry/claim text.
- `build_text.py` — turns content.md into `text-overrides.js`, validates it
  (every entry/claim present, ids known, sections complete), and re-patches
  index.html if an export dropped the loader/applier. Writes nothing and
  exits nonzero on malformed input.
- `.github/workflows/build-text.yml` — runs the build on every content.md
  commit and commits the regenerated files.

## Deploying a new index.html (Bart)

After exporting from the Space into this folder, run `python3 build_text.py`
before uploading, then upload `index.html` (and `text-overrides.js` if it
changed). Never overwrite content.md from an export: if prose changed in the
Space, port that change into content.md instead, or Alex's text will
silently override it.

The site's micro-animations (page-entry stagger, hover/press states, search
dropdown, theme crossfade, figures drawing/growing in) live in the HA_MOTION
layer. Its source of truth is `MOTION_CSS` in `build_text.py`, which
re-injects it (and the figure-animation hooks) into index.html on every run,
so a Space export cannot silently drop the motion. Edit motion there, then
run `python3 build_text.py` and upload both files.

## Clean per-page URLs

Every entry, claim, and tool has its own address — `/entries/height-sex/`,
`/claims/same-height/`, `/daily/`, `/measure/big-five/`, … — as a generated
static page with its own title, description, canonical, share card, and a
plain-text summary of the answer. `build_pages.py` stamps them out (plus
`404.html`, `sitemap.xml`, `robots.txt`) on every `build_text.py` run,
including in GitHub Actions when content.md changes, so they cannot drift
from the manuscript. The generated folders (`entries/`, `claims/`,
`measure/`, …) are build output: never edit them by hand. Old `#/entry/…`
hash links still work; the router redirects them to the clean address.
