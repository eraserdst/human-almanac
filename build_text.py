#!/usr/bin/env python3
"""Build text-overrides.js from content.md, and patch index.html to load it.

content.md is the source of truth for all entry and Common Claims prose on
humanalmanac.org. Edit that file, commit, and GitHub Actions runs this script
and commits the regenerated text-overrides.js; GitHub Pages then serves it.

Run locally after exporting a fresh index.html from the Human Almanac Space:
    python3 build_text.py
It re-adds the <script src="text-overrides.js"> tag and the override applier
if the export dropped them, so Alex's text in content.md always wins over
whatever prose the export contains. It also re-injects the HA_MOTION
micro-animation layer (MOTION_CSS below is its source of truth) and the
figure-animation hooks, so an export cannot silently drop the site's motion,
rewrites the router/links to clean per-page URLs (legacy #/ links redirect),
and regenerates the static page for every clean URL via build_pages.py.

Safety: any malformed content.md (missing section, unknown id, bad Key
figures line) makes this script exit nonzero and write nothing, so the live
site keeps the previous text instead of breaking.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content.md"
INDEX = ROOT / "index.html"
OUT = ROOT / "text-overrides.js"

ENTRY_SECTIONS = [
    "Question", "Answer", "Key figures", "In brief",
    "Figure 1 title", "Figure 1 caption", "Figure 1 note", "Figure 1 source line",
    "How it's measured", "Variation vs. uncertainty",
    "What would change this entry", "Common misreadings", "Search keywords",
]
FIG2_SECTIONS = ["Figure 2 title", "Figure 2 caption", "Figure 2 note", "Figure 2 source line"]
CLAIM_SECTIONS = ["Verdict", "Why", "Argument lines", "What would change this verdict"]

BLOCK_RE = re.compile(r"^# (Entry|Claim)\b.*?\·\s*(.+?)\s*\[id:\s*([a-z0-9-]+)\]\s*$")
SECTION_RE = re.compile(r"^## (.+?)\s*$")
SUBHEAD_RE = re.compile(r"^### (.+?)\s*$")


def fail(msg):
    print(f"build_text: ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def rich(text, big=False):
    """Markdown-ish inline markup -> the site's HTML.
    **x** becomes a big number span in Answer sections, bold elsewhere."""
    # Ampersands pass through untouched: titles/labels are escaped at render
    # time (esc()), and prose fields are inserted as HTML where & is fine.
    if big:
        text = re.sub(r"\*\*(.+?)\*\*", r"<span class='big'>\1</span>", text)
    else:
        text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"__(.+?)__", r"<b>\1</b>", text)
    return text


def paragraphs(body, big=False):
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", body.strip())]
    paras = [p for p in paras if p]
    if not paras:
        fail("empty section body")
    return "<br><br>".join(rich(p, big=big) for p in paras)


def bullets(body, big=False):
    items, cur = [], None
    for line in body.splitlines():
        line = line.rstrip()
        if line.startswith("- "):
            if cur is not None:
                items.append(cur)
            cur = line[2:].strip()
        elif line.strip() and cur is not None:
            cur += " " + line.strip()
    if cur is not None:
        items.append(cur)
    if not items:
        fail("expected at least one '- ' bullet")
    return [rich(re.sub(r"\s+", " ", i).strip(), big=big) for i in items]


def key_figures(body):
    rows = []
    for item in bullets(body):
        parts = [p.strip() for p in item.split("|")]
        if len(parts) != 3:
            fail(f"Key figures line must be 'Label | Value | Note', got: {item!r}")
        rows.append(parts)
    return rows


def argument_lines(body):
    lines, cur = [], None
    for chunk in re.split(r"(?m)^(?=### )", body.strip()):
        chunk = chunk.strip()
        if not chunk:
            continue
        head, _, rest = chunk.partition("\n")
        m = SUBHEAD_RE.match(head.strip())
        if not m:
            fail(f"Argument lines must start with '### ', got: {head!r}")
        strong = re.search(r"\*\*Strongest form:\*\*\s*(.+?)(?=\n\s*\n\*\*Reply:\*\*|\Z)", rest, re.S)
        reply = re.search(r"\*\*Reply:\*\*\s*(.+)\Z", rest, re.S)
        if not strong or not reply:
            fail(f"Argument line {m.group(1)!r} needs **Strongest form:** and **Reply:** paragraphs")
        lines.append([
            rich(m.group(1).strip()),
            paragraphs(strong.group(1)),
            paragraphs(reply.group(1)),
        ])
    if not lines:
        fail("Argument lines section is empty")
    return lines


def parse_blocks(text):
    blocks, cur, section = [], None, None
    for line in text.splitlines():
        m = BLOCK_RE.match(line)
        if m:
            cur = {"kind": m.group(1), "head": m.group(2).strip(), "id": m.group(3), "sections": {}}
            blocks.append(cur)
            section = None
            continue
        if cur is None:
            continue  # preamble / instructions
        m = SECTION_RE.match(line)
        if m:
            section = m.group(1)
            if section in cur["sections"]:
                fail(f"duplicate section {section!r} in {cur['id']}")
            cur["sections"][section] = []
            continue
        if section is not None:
            cur["sections"][section].append(line)
    for b in blocks:
        b["sections"] = {k: "\n".join(v).strip() for k, v in b["sections"].items()}
    return blocks


def require(block, names):
    for n in names:
        if n not in block["sections"] or not block["sections"][n]:
            fail(f"{block['kind']} {block['id']}: missing or empty section {n!r}")
    extra = set(block["sections"]) - set(names) - set(FIG2_SECTIONS)
    if extra:
        fail(f"{block['kind']} {block['id']}: unknown section(s) {sorted(extra)} — check heading spelling")


def fig(sections, n):
    return {
        "title": paragraphs(sections[f"Figure {n} title"]),
        "caption": paragraphs(sections[f"Figure {n} caption"]),
        "anno": paragraphs(sections[f"Figure {n} note"]),
        "prov": paragraphs(sections[f"Figure {n} source line"]),
    }


def build_entry(b):
    require(b, ENTRY_SECTIONS)
    s = b["sections"]
    out = {
        "title": rich(b["head"]),
        "q": paragraphs(s["Question"]),
        "answer": paragraphs(s["Answer"], big=True),
        "kv": key_figures(s["Key figures"]),
        "brief": bullets(s["In brief"]),
        "fig": fig(s, 1),
        "measured": paragraphs(s["How it's measured"]),
        "variation": paragraphs(s["Variation vs. uncertainty"]),
        "change": paragraphs(s["What would change this entry"]),
        "misread": bullets(s["Common misreadings"]),
        "keys": paragraphs(s["Search keywords"]),
    }
    if any(name in s for name in FIG2_SECTIONS):
        require(b, ENTRY_SECTIONS + FIG2_SECTIONS)
        out["fig2"] = fig(s, 2)
    return out


def build_claim(b):
    require(b, CLAIM_SECTIONS)
    s = b["sections"]
    return {
        "claim": rich(b["head"]),
        "verdict": paragraphs(s["Verdict"]),
        "why": paragraphs(s["Why"]),
        "lines": argument_lines(s["Argument lines"]),
        "change": paragraphs(s["What would change this verdict"]),
    }


def known_ids(index_html):
    def region(start, end):
        a = index_html.index(start)
        return index_html[a:index_html.index(end, a)]
    entries = re.findall(r'\{id:"([a-z0-9-]+)"', region("var ENTRIES=", "var EXTRA="))
    claims = re.findall(r'\{id:"([a-z0-9-]+)"', region("var CLAIMS=", "var DAILY="))
    return entries, claims


APPLIER = """
/* HA_TEXT_APPLY: prose from content.md (via build_text.py) overrides the
   entry/claim text above. content.md is the source of truth for site text. */
if(window.HA_TEXT){(function(T){
 ENTRIES.forEach(function(e){var o=T.entries&&T.entries[e.id];if(!o)return;
  ["title","q","answer","kv","brief","measured","variation","change","misread","keys"].forEach(function(k){if(o[k]!=null)e[k]=o[k]});
  ["fig","fig2"].forEach(function(f){if(o[f]&&e[f])["title","caption","anno","prov"].forEach(function(k){if(o[f][k]!=null)e[f][k]=o[f][k]})});
 });
 CLAIMS.forEach(function(c){var o=T.claims&&T.claims[c.id];if(!o)return;
  ["claim","verdict","why","lines","change"].forEach(function(k){if(o[k]!=null)c[k]=o[k]})});
})(window.HA_TEXT);}
"""


MOTION_CSS = """
/* HA_MOTION:BEGIN — micro-animation layer. Source of truth is MOTION_CSS in
   build_text.py; edit it there, not in index.html (exports overwrite this).
   Rubric budget: 150-250ms state transitions, figure motion that preserves
   object constancy, no scroll-jacking/parallax/hover-only content, and
   everything collapses to instant under prefers-reduced-motion. */
:root{--ha-ease:cubic-bezier(.22,.61,.36,1);--ha-fast:140ms;--ha-med:220ms}
::selection{background:var(--accent);color:var(--accent-ink)}
@keyframes ha-rise{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:none}}
@keyframes ha-fade{from{opacity:0}to{opacity:1}}
@keyframes ha-pop{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:none}}
@keyframes ha-draw{to{stroke-dashoffset:0}}
@keyframes ha-area{from{opacity:0}to{opacity:.3}}
@keyframes ha-bar{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes ha-dot{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:scale(1)}}
/* Page entry: each screen's blocks settle in with a short stagger. */
.screen.active>*{animation:ha-rise 380ms var(--ha-ease) both}
.screen.active>*:nth-child(2){animation-delay:40ms}
.screen.active>*:nth-child(3){animation-delay:80ms}
.screen.active>*:nth-child(4){animation-delay:120ms}
.screen.active>*:nth-child(5){animation-delay:160ms}
.screen.active>*:nth-child(n+6){animation-delay:200ms}
/* Instruments: question/result changes crossfade instead of snapping. */
.quiz-card>*{animation:ha-rise 300ms var(--ha-ease) both}
.quiz-card>*:nth-child(2){animation-delay:30ms}
.quiz-card>*:nth-child(3){animation-delay:60ms}
.quiz-card>*:nth-child(n+4){animation-delay:90ms}
#daily-result>*,#calc-out>*{animation:ha-rise 360ms var(--ha-ease) both}
#daily-result>*:nth-child(2),#calc-out>*:nth-child(2){animation-delay:70ms}
#daily-result>*:nth-child(n+3),#calc-out>*:nth-child(n+3){animation-delay:140ms}
.progress i{transition:width 350ms var(--ha-ease)}
/* Figures: curves draw, areas fade under them, bars grow, dots land,
   labels arrive last — the figure assembles in reading order. */
figure{transition:border-color var(--ha-med) var(--ha-ease),background-color var(--ha-med) var(--ha-ease)}
figure svg text{animation:ha-fade 500ms var(--ha-ease) 250ms both}
figure svg .ha-curve{stroke-dasharray:1;stroke-dashoffset:1;animation:ha-draw 800ms var(--ha-ease) 150ms forwards}
figure svg .ha-curve~.ha-curve{animation-delay:320ms}
figure svg .ha-area{animation:ha-area 700ms var(--ha-ease) 350ms both}
figure svg .ha-bar{transform-box:fill-box;transform-origin:left center;animation:ha-bar 650ms var(--ha-ease) both}
figure svg circle{transform-box:fill-box;transform-origin:center;animation:ha-dot 450ms var(--ha-ease) 280ms both}
/* Theme change crossfades instead of flashing. */
body,header.site,footer.site,.edition-bar,.today-strip,.daily-panel,.quiz-card,.sharecard,.cite,.warnline,figure{
 transition:background-color 260ms var(--ha-ease),color 260ms var(--ha-ease),border-color 260ms var(--ha-ease)}
figure svg *{transition:fill 260ms var(--ha-ease),stroke 260ms var(--ha-ease)}
/* Links and navigation. */
a{transition:color var(--ha-fast) var(--ha-ease),text-decoration-color var(--ha-fast) var(--ha-ease),text-underline-offset var(--ha-fast) var(--ha-ease)}
nav.main a,nav.main button{transition:background-color var(--ha-fast) var(--ha-ease),color var(--ha-fast) var(--ha-ease),box-shadow var(--ha-med) var(--ha-ease)}
nav.main a:hover,nav.main button:hover{background:var(--sheet);background:color-mix(in srgb,var(--accent) 8%,transparent);color:var(--accent)}
nav.main a:active,nav.main button:active{transform:translateY(1px)}
.wordmark svg line{transform-box:fill-box;transform-origin:bottom;transition:transform 300ms var(--ha-ease)}
.wordmark:hover svg line:nth-child(2){transform:scaleY(1.35)}
.wordmark:hover svg line:nth-child(3){transform:scaleY(.72);transition-delay:30ms}
.wordmark:hover svg line:nth-child(4){transform:scaleY(1.12);transition-delay:60ms}
.wordmark:hover svg line:nth-child(5){transform:scaleY(1.45);transition-delay:90ms}
.wordmark:hover svg line:nth-child(6){transform:scaleY(.8);transition-delay:120ms}
footer.site a,footer.site button{transition:color var(--ha-fast) var(--ha-ease),padding-left var(--ha-fast) var(--ha-ease)}
footer.site a:hover,footer.site button:hover{padding-left:4px}
#skip-link{transition:top 200ms var(--ha-ease)}
/* Buttons and tappable rows. */
.btn{transition:transform var(--ha-fast) var(--ha-ease),box-shadow var(--ha-fast) var(--ha-ease),background-color var(--ha-fast) var(--ha-ease),color var(--ha-fast) var(--ha-ease),border-color var(--ha-fast) var(--ha-ease),opacity var(--ha-fast) var(--ha-ease)}
.btn:hover:not([disabled]){transform:translateY(-1px);box-shadow:0 4px 14px rgba(0,0,0,.16)}
.btn.secondary:hover:not([disabled]){background:var(--sheet);border-color:var(--accent);color:var(--accent)}
.btn:active:not([disabled]){transform:translateY(0) scale(.99);box-shadow:0 1px 3px rgba(0,0,0,.14)}
.entry-row{transition:background-color var(--ha-fast) var(--ha-ease),transform var(--ha-fast) var(--ha-ease)}
.entry-row .et{transition:text-underline-offset var(--ha-fast) var(--ha-ease),color var(--ha-fast) var(--ha-ease)}
.entry-row .et::after{content:" \\2192";display:inline-block;opacity:0;transform:translateX(-4px);transition:opacity var(--ha-fast) var(--ha-ease),transform var(--ha-fast) var(--ha-ease)}
.entry-row .grade{transition:border-color var(--ha-fast) var(--ha-ease),color var(--ha-fast) var(--ha-ease)}
.entry-row:hover{background:var(--sheet);background:color-mix(in srgb,var(--accent) 6%,transparent)}
.entry-row:hover .et{text-underline-offset:5px}
.entry-row:hover .et::after{opacity:1;transform:none}
.entry-row:hover .grade{border-color:var(--accent);color:var(--accent)}
.claims-list a,.instrument a{transition:background-color var(--ha-fast) var(--ha-ease),transform var(--ha-fast) var(--ha-ease)}
.claims-list .claim,.instrument .claim{transition:color var(--ha-fast) var(--ha-ease)}
.claims-list a:hover,.instrument a:hover{background:var(--sheet);background:color-mix(in srgb,var(--accent) 6%,transparent);transform:translateX(3px)}
.claims-list a:hover .claim,.instrument a:hover .claim{color:var(--accent)}
.verdict,.start-here a,.related a,.related button{transition:transform var(--ha-fast) var(--ha-ease),box-shadow var(--ha-fast) var(--ha-ease),border-color var(--ha-fast) var(--ha-ease),background-color var(--ha-fast) var(--ha-ease),color var(--ha-fast) var(--ha-ease)}
.verdict:hover,.start-here a:hover,.related a:hover,.related button:hover{transform:translateY(-1px);border-color:var(--accent);box-shadow:0 4px 14px rgba(0,0,0,.12)}
.verdict:active,.start-here a:active,.related a:active,.related button:active{transform:translateY(0) scale(.99)}
.az a,.sources a,.crumb a,.examples button{transition:color var(--ha-fast) var(--ha-ease),text-underline-offset var(--ha-fast) var(--ha-ease),background-color var(--ha-fast) var(--ha-ease)}
.az a:hover,.sources a:hover,.crumb a:hover,.examples button:hover{text-underline-offset:5px}
tbody tr{transition:background-color var(--ha-fast) var(--ha-ease)}
tbody tr:hover{background:var(--sheet);background:color-mix(in srgb,var(--accent) 5%,transparent)}
/* Search and form controls. */
.searchrow{transition:border-color var(--ha-fast) var(--ha-ease),box-shadow var(--ha-fast) var(--ha-ease)}
.searchrow:focus-within{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 25%,transparent)}
.searchrow button{transition:background-color var(--ha-fast) var(--ha-ease),opacity var(--ha-fast) var(--ha-ease)}
.searchrow button:hover{opacity:.88}
.header-search input,.field input,.field select,.field textarea{transition:border-color var(--ha-fast) var(--ha-ease),box-shadow var(--ha-fast) var(--ha-ease),background-color var(--ha-med) var(--ha-ease)}
.header-search input:focus,.field input:focus,.field select:focus,.field textarea:focus{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 25%,transparent);outline:none}
#global-results:not([hidden]){animation:ha-pop 200ms var(--ha-ease) both}
#global-results a,#search-results a{transition:background-color var(--ha-fast) var(--ha-ease),padding-left var(--ha-fast) var(--ha-ease),color var(--ha-fast) var(--ha-ease)}
#global-results a:hover,#search-results a:hover{background:var(--paper);background:color-mix(in srgb,var(--accent) 7%,transparent);padding-left:8px;color:var(--accent)}
.opts label{transition:border-color var(--ha-fast) var(--ha-ease),background-color var(--ha-fast) var(--ha-ease),transform var(--ha-fast) var(--ha-ease)}
.opts label:hover{border-color:var(--accent)}
.opts label:has(input:checked){border-color:var(--accent);background:var(--warn);background:color-mix(in srgb,var(--accent) 9%,var(--sheet));transform:translateX(2px)}
input[type=range]{cursor:pointer}
.guess-out{transition:color var(--ha-fast) var(--ha-ease)}
/* Touch devices: no sticky hover lifts. */
@media (hover:none){
 .btn:hover:not([disabled]),.verdict:hover,.start-here a:hover,.related a:hover,.related button:hover,
 .claims-list a:hover,.instrument a:hover{transform:none;box-shadow:none}
 .entry-row:hover .et::after{opacity:0}
}
/* Reduced motion and print: everything instant and fully drawn. */
@media (prefers-reduced-motion:reduce){
 *,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
 figure svg .ha-curve{stroke-dashoffset:0!important}
 figure svg .ha-area{opacity:.3!important}
}
@media print{
 *,*::before,*::after{animation:none!important;transition:none!important}
 figure svg .ha-curve{stroke-dashoffset:0!important}
 figure svg .ha-area{opacity:.3!important}
}
/* HA_MOTION:END */
"""

# Desktop scale (Alex, 2026-12-21: the site felt "slightly too zoomed in" —
# a whole section would not fit on screen). ~12-15% smaller type, header,
# figures, and spacing on pointer-sized screens so a section reads at a
# glance; mobile is untouched (figure labels are already at their readable
# floor there). Source of truth is SCALE_CSS here, re-injected on every run
# like HA_MOTION so a Space export cannot silently revert the scale.
SCALE_CSS = """
/* HA_SCALE:BEGIN — desktop scale-down; source of truth is SCALE_CSS in build_text.py. */
@media (min-width:701px){
 body{font-size:16.5px;line-height:1.52}
 .wrap{max-width:1120px;padding:0 24px}
 .edition-bar{font-size:12.5px;padding:5px 0}
 .mast{padding:12px 0 8px}
 .wordmark .name{font-size:29px}
 .wordmark .sub{font-size:12px}
 .edition{font-size:12.5px}
 nav.main{padding:4px 0}
 nav.main button,nav.main a{font-size:14.5px;padding:8px 11px;min-height:40px}
 .header-search input{padding:8px 11px;min-height:40px;font-size:15px}
 .header-search button{min-height:40px}
 .screen{padding:20px 0 48px}
 h1{font-size:36px;margin-bottom:8px}
 .hero h1{font-size:34px}
 h2{font-size:23px;margin:26px 0 8px}
 h3{font-size:15px;margin:18px 0 6px}
 p{margin-bottom:10px}
 .lede{font-size:19px;line-height:1.42}
 .answer{font-size:19.5px;line-height:1.42;padding:13px 0}
 .small{font-size:14px}
 .crumb{margin-bottom:10px}
 .crumb a,.crumb .copy-top{min-height:36px;padding:6px 4px}
 .hero{gap:34px}
 .searchbox{margin:14px 0 6px}
 .searchrow input{padding:11px 14px;font-size:16px;min-height:46px}
 .searchrow button{min-height:46px;padding:0 18px}
 .contents{margin-top:18px}
 .contents h2{font-size:18px;margin:10px 0 2px}
 .domain-head{padding:10px 0 0}
 .entry-row{padding:8px 0 8px 54px;min-height:40px}
 .today-strip{padding:13px 15px;margin-top:16px}
 .today-strip .q{font-size:18px}
 .btn{padding:10px 17px;min-height:44px;font-size:15px}
 figure{margin:16px 0;padding:14px 14px 10px}
 figure .fig-title{font-size:16px}
 /* SVG text is sized for phone legibility (~24 units in a 720 viewBox),
    so at desktop width it renders oversized and the figure runs tall;
    capping the rendered width brings labels to ~20px and lets the
    answer + figure share one screen. */
 figure svg{max-width:520px}
 figure.fig-wide svg{max-width:560px}
 figure.fig-wide{margin-left:-80px;margin-right:-80px}
 figcaption{font-size:13px;padding-top:7px;margin-top:6px}
 table{font-size:15px;margin:10px 0}
 caption{font-size:15.5px;padding:6px 0}
 th,td{padding:8px 10px 8px 0}
 .kv{margin:14px 0}
 .kv div{padding:10px 12px 10px 0}
 .kv .v{font-size:22px}
 .cols{gap:34px}
 .instrument{margin:14px 0}
 .instrument a{padding:13px 0}
 .instrument .claim{font-size:20px}
 .instrument .why{font-size:14.5px}
 .quiz-card,.daily-panel,.sharecard{padding:18px}
 .opts{gap:8px;margin:14px 0}
 .opts label{padding:11px 13px;min-height:46px}
 .field input,.field select,.field textarea{padding:10px;min-height:44px}
 .verdict{padding:13px 15px}
 .verdict .claim{font-size:18px}
 footer.site{padding:20px 0 32px}
}
@media (min-width:701px) and (max-width:1100px){
 figure.fig-wide{margin-left:0;margin-right:0}
}
/* Topic pages (Alex, 2026-12-21): a broader topic is subsections of
   ~350 words each, every one figure-led and readable standalone. */
.topic-sub{border-top:2px solid var(--strong);margin-top:26px;padding-top:16px}
.topic-sub h2{margin-top:0}
.topic-sub .takeaway{font-size:18px;line-height:1.42;font-weight:600;max-width:62ch}
.topic-sub .sub-no{font-family:var(--mono);font-size:12.5px;color:var(--faint);font-weight:400}
@media (min-width:901px){
 .entry-top .one-line{display:none}
 .entry-top:has(figure){display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);column-gap:30px;align-items:start}
 .entry-top:has(figure) .one-line{grid-column:1/-1}
 .entry-top:has(figure) .answer{grid-column:1;grid-row:2}
 .entry-top:has(figure) .kv{grid-column:1;grid-row:3}
 .entry-top:has(figure) figure{grid-column:2;grid-row:2/4;margin:0}
}
@media (min-width:901px){
 .topic-grid{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,6fr);gap:30px;align-items:start}
 .topic-grid figure{margin:4px 0}
 .topic-grid .topic-text p{max-width:58ch}
}
/* HA_SCALE:END */
"""

# Topic-page template + the Intelligence exemplar (Alex, 2026-12-21).
# A topic entry carries e.topic: subsections of ~350 words max, each with
# its own figure, rendered instead of the single-figure + prose-columns
# layout. Injected here so a Space export cannot silently drop it; when
# more topics are built, move subsection prose into content.md.
TOPIC_JS = r'''
/* HA_TOPIC:BEGIN — broader-topic template; source of truth is TOPIC_JS in build_text.py. */
function topicHTML(e){
 return e.topic.map(function(s,i){
  var fig=s.fig==="fig"?e.fig:s.fig==="fig2"?e.fig2:s.fig;
  return '<article class="topic-sub" id="sub-'+s.id+'"><h2><span class="sub-no">'+(i+1)+' · </span>'+esc(s.title)+'</h2>'
   +'<p class="takeaway">'+esc(s.takeaway)+'</p><div class="topic-grid">'
   +figureHTML(fig,String(i+1))
   +'<div class="topic-text">'+s.body.map(function(p){return "<p>"+esc(p)+"</p>"}).join("")+'</div>'
   +'</div></article>';
 }).join("");
}
(function(){
 var e=entryById("intelligence");if(!e||e.topic)return;
 e.topic=[
  {id:"distribution",title:"The distribution: what an IQ score is",fig:"fig",
   takeaway:"IQ is a scaled rank. 100 is the norming population's mean; 15 points is one standard deviation.",
   body:[
   "Intelligence tests are batteries — reasoning, vocabulary, working memory, processing speed — whose subtest scores intercorrelate positively. That shared variance is the g factor, and a full-scale IQ score is essentially a weighted summary of it. The score is not a reading from one mental organ; it is where a person sits, relative to others their age, on the common thread running through many cognitive tasks.",
   "The scale is set by construction. Test publishers norm each edition on a representative sample and rescale raw performance to a mean of 100 and a standard deviation of 15. That is why about 68% of people score between 85 and 115 and about 95% between 70 and 130: the bell shape in Figure 1 is fitted to the norming data, not discovered in nature. A score of 130 is roughly the top 2%; 70 is roughly the bottom 2%. Because raw performance drifts upward across generations (the Flynn effect), tests are re-normed periodically, and the same raw performance earns a lower score on a newer edition.",
   "Precision is easily overstated. A five-point gap between two people is well within typical measurement error, and the same person retested will move several points by chance alone. Read scores as bands and percentiles, not exact quantities: the difference between 100 and 115 (the 50th vs 84th percentile) is substantial; the difference between 100 and 105 is mostly noise."]},
  {id:"heritability-age",title:"Heritability rises with age",fig:"fig2",
   takeaway:"Genetic differences account for about a fifth of IQ differences in infancy and perhaps four-fifths in later adulthood — within the populations studied.",
   body:[
   "Heritability is estimated mainly from twins. Identical twins share essentially all their DNA; fraternal twins share about half of the DNA that varies. If identical pairs are much more alike in IQ than fraternal pairs, genetic differences are doing much of the work in making people differ. The estimate is a share of variation within a population, at a given age, in a given range of environments — never a share of one person's score.",
   "That share climbs steeply across development, one of the most replicated findings in behaviour genetics (the Wilson effect). In infancy it is roughly 20%; by late adolescence twin studies put it near two-thirds; adult samples centre higher still, with values across samples roughly in the 60–80% range. The mirror image is shared environment — the part of variation attributable to growing up in the same family — which matters in childhood and fades toward zero for adult IQ. One mechanism is amplification: as people gain freedom, they select and evoke environments that match their dispositions, so small initial differences compound.",
   "High heritability does not mean fixed. Height is highly heritable within populations and still rose about 10 cm in a century in some countries as nutrition changed. Nor does within-population heritability say anything, by itself, about the causes of differences between populations: the estimate is silent on that question, in either direction."]},
  {id:"measured-genes",title:"Measured genes: the ladder from twins to DNA",
   fig:{type:"bars",title:"Three different quantities: twin, SNP, and polygenic-score estimates",unit:"% of variance in intelligence",
    rows:[["Twin, later adulthood",80,60,80,null,"range"],["SNP, common variants",19,17,21,null,"ci"],["Polygenic score",5.2]],max:100,suffix:"%",
    prov:"Plomin & Deary 2015 · Savage et al. 2018, n=269,867, European-ancestry cohorts",
    anno:"Dashed whisker = range across adult twin samples, not a CI. Solid = approx. 95% interval from published SE.",
    caption:"Figure 3. Twin heritability (later adulthood, range across samples), SNP heritability from measured common variants (0.19, SE 0.01), and variance explained by a polygenic score in independent samples (up to 5.2%). These are different quantities, not one estimate shrinking: each rung down uses less of the genome's information."},
   takeaway:"DNA measured directly explains less than twins imply, and a usable prediction explains less still: roughly 80 → 19 → 5 percent.",
   body:[
   "Genome-wide association studies (GWAS) test millions of common DNA variants for association with test scores. In the largest such meta-analysis of intelligence (Savage et al. 2018; 269,867 people in European-ancestry cohorts), 205 genomic loci reached significance, each with a tiny effect. Intelligence is highly polygenic: thousands of variants, none individually important, summing to a substantial total.",
   "Figure 3 is a ladder of three different quantities. Twin heritability (~80% in later adulthood) captures all genetic influence, however transmitted. SNP heritability (19%) captures only what measured common variants tag. A polygenic score — a weighted sum of variant effects, applied to people not in the study — explained up to 5.2% of variance. The gaps are expected: rare and poorly tagged variants, imperfect effect estimates, and gene–environment interplay all sit between the rungs. The ladder should climb as samples grow; how close it gets to the twin figure is an open empirical question.",
   "Two limits matter. First, the GWAS cohorts are overwhelmingly of European ancestry, and polygenic scores lose accuracy when applied across ancestries. Second, 5% of variance is real prediction for groups and weak prediction for a person: it shifts expected scores by a few points, with wide overlap between any two score bands."]},
  {id:"stability-prediction",title:"Stability, and what IQ predicts",
   fig:{type:"bars",title:"IQ is stable in adults and predicts education best, income weakly",unit:"correlation × 100",
    rows:[["Stability, age 20, 5-year interval",76],["Later education",56],["Later occupational level",43],["Later income",20]],max:100,suffix:"",
    prov:"Breit et al. 2024 (205 studies, n=87,408) · Strenze 2007 (longitudinal meta-analysis)",
    anno:"Correlations multiplied by 100. Stability is test–retest rank order; outcomes are corrected longitudinal correlations.",
    caption:"Figure 4. Rank-order stability of cognitive ability at age 20 over five years (r = .76, meta-analysis of 205 longitudinal studies), and correlations of earlier IQ with later education (.56), occupational level (.43), and income (.20) across longitudinal studies (Strenze 2007, corrected correlations)."},
   takeaway:"After adolescence people largely keep their rank order; IQ forecasts schooling well, job level moderately, and income only weakly.",
   body:[
   "Rank-order stability — whether people keep their relative position — rises through childhood and is high from late adolescence onward. A 2024 meta-analysis of 205 longitudinal studies (87,408 participants) puts five-year stability at age 20 at r = .76. Childhood scores are much weaker forecasts of adult scores, which is why early testing should be read cautiously. Stability is about rank, not level: a whole cohort can gain (the Flynn effect) or an individual can learn a great deal while relative position persists.",
   "For later outcomes, the cleanest summary pools only longitudinal studies, where IQ was measured before the outcome. Strenze (2007) found corrected correlations of .56 with educational level, .43 with occupational level, and .20 with income — about 31%, 18%, and 4% of variance respectively. The gradient is the finding: IQ is closest to school-like performance, further from the labour market, and furthest from pay, which depends on occupation, hours, place, and luck as well as ability.",
   "Two cautions keep this honest. Parental socioeconomic status predicted the same outcomes almost as well in the same meta-analysis (.55, .38, .18), and education itself raises test scores, so the arrows run both ways. And every figure here is a group average with wide individual scatter: a correlation of .20 with income means many high scorers earn little and many average scorers earn a great deal."]}
 ];
 e.estimates.push(
  ["Rank-order stability, age 20 (5-year)","0.76","correlation","205 longitudinal studies, n=87,408","2024","Meta-analysis, age/interval model","Breit et al. 2024, Psychological Bulletin","A","","","mean across cognitive abilities; g-specific estimates higher"],
  ["IQ with later education","0.56","correlation","59 samples, n=84,828","2007","Longitudinal meta-analysis, corrected r","Strenze 2007, Intelligence","A","","","corrected for unreliability/dichotomisation"],
  ["IQ with later occupational level","0.43","correlation","45 samples, n=72,290","2007","Longitudinal meta-analysis, corrected r","Strenze 2007, Intelligence","A","","","corrected for unreliability/dichotomisation"],
  ["IQ with later income","0.20","correlation","31 samples, n=58,758","2007","Longitudinal meta-analysis, corrected r","Strenze 2007, Intelligence","A","","","corrected; .23 in best-designed subset"]);
 e.sources.push(
  ["Breit, Scherrer, Tucker-Drob & Preckel (2024), The stability of cognitive abilities: a meta-analytic review of longitudinal studies, Psychological Bulletin 150:399–439","https://doi.org/10.1037/bul0000425"],
  ["Strenze (2007), Intelligence and socioeconomic success: a meta-analytic review of longitudinal research, Intelligence 35:401–426","https://doi.org/10.1016/j.intell.2006.09.004"]);
})();
/* HA_TOPIC:END */
'''


def patch_topic(html):
    changed = False
    topic_re = re.compile(r"\n?/\* HA_TOPIC:BEGIN.*?/\* HA_TOPIC:END \*/\n", re.S)
    if topic_re.search(html):
        new_html = topic_re.sub(lambda _: TOPIC_JS, html, count=1)
        if new_html != html:
            html = new_html
            changed = True
    else:
        anchor = "function entryScreen(id){"
        if anchor not in html:
            fail("index.html: cannot find entryScreen anchor for HA_TOPIC")
        html = html.replace(anchor, TOPIC_JS + "\n" + anchor, 1)
        changed = True
    old = (' if(e.fig2)h+=figureHTML(e.fig2,"2");\n'
           ' h+=\'<div class="cols"><div><h2>How it is measured</h2><p>\'+esc(e.measured)+\'</p></div>\'\n'
           ' +\'<div><h2>Variation vs uncertainty</h2><p>\'+esc(e.variation)+\'</p></div></div>\'\n'
           ' +\'<h2>Estimate records</h2>')
    new = (' if(e.topic)h+=topicHTML(e);\n'
           ' else{if(e.fig2)h+=figureHTML(e.fig2,"2");\n'
           ' h+=\'<div class="cols"><div><h2>How it is measured</h2><p>\'+esc(e.measured)+\'</p></div>\'\n'
           ' +\'<div><h2>Variation vs uncertainty</h2><p>\'+esc(e.variation)+\'</p></div></div>\'}\n'
           ' h+=\'<h2>Estimate records</h2>')
    if old in html:
        html = html.replace(old, new, 1)
        changed = True
    elif "if(e.topic)h+=topicHTML(e);" not in html:
        fail("index.html: topic render patch cannot find its anchor")
    # Repair the first version of this patch, whose else-brace broke the
    # h+= concatenation chain and discarded Estimate records onward.
    broken = "</div></div>'}\n +'<h2>Estimate records</h2>"
    if broken in html:
        html = html.replace(broken, "</div></div>';}\n h+='<h2>Estimate records</h2>", 1)
        changed = True
    # Topic entries carry their figures in the subsections; the entry-top
    # block keeps only the answer and key-figures strip (no duplicate Fig.1).
    old_top = ' +figureHTML(e.fig,"1")+\'</div>\''
    new_top = ' +(e.topic?"":figureHTML(e.fig,"1"))+\'</div>\''
    if old_top in html:
        html = html.replace(old_top, new_top, 1)
        changed = True
    elif new_top not in html:
        fail("index.html: topic entry-top patch cannot find its anchor")
    return html, changed

# Figure-animation hooks in the site's JS: class + pathLength so CSS can draw
# curves in, fade their areas, and grow bars. Exact-string, idempotent.
MOTION_HOOKS = [
    ("'<path d=\"'+pts+'L'+X(xmax)+' '+base+' L'+X(xmin)+' '+base+' Z\" fill=\"'+col+'\" opacity=\"0.30\"/>'",
     "'<path class=\"ha-area\" d=\"'+pts+'L'+X(xmax)+' '+base+' L'+X(xmin)+' '+base+' Z\" fill=\"'+col+'\" opacity=\"0.30\"/>'"),
    ("'<path d=\"'+pts+'\" fill=\"none\" stroke=\"'+col+'\" stroke-width=\"4\"/>'",
     "'<path class=\"ha-curve\" pathLength=\"1\" d=\"'+pts+'\" fill=\"none\" stroke=\"'+col+'\" stroke-width=\"4\"/>'"),
    ("'<path d=\"M'+pts2+'\" fill=\"none\" stroke=\"var(--dist2)\" stroke-width=\"4\"/>'",
     "'<path class=\"ha-curve\" pathLength=\"1\" d=\"M'+pts2+'\" fill=\"none\" stroke=\"var(--dist2)\" stroke-width=\"4\"/>'"),
    ("'<path d=\"'+pts+'\" fill=\"none\" stroke=\"var(--accent)\" stroke-width=\"3.5\"/>'",
     "'<path class=\"ha-curve\" pathLength=\"1\" d=\"'+pts+'\" fill=\"none\" stroke=\"var(--accent)\" stroke-width=\"3.5\"/>'"),
    ("s+='<rect x=\"'+barX+'\" y=\"'+y+'\" width=\"'+w+'\" height=\"'+bh+'\" fill=\"var(--dist2)\" opacity=\"0.85\"/>';",
     "s+='<rect class=\"ha-bar\" style=\"animation-delay:'+(120+i*55)+'ms\" x=\"'+barX+'\" y=\"'+y+'\" width=\"'+w+'\" height=\"'+bh+'\" fill=\"var(--dist2)\" opacity=\"0.85\"/>';"),
]


# Clean per-page URLs (Alex, 2026-12-21): every entry/claim/tool is its own
# address (/entries/height-sex/, /daily/, /claims/<id>/, ...) instead of a
# #/ hash route on one page, so each can rank, unfurl, and be cited as its
# own page. build_pages.py stamps a static page per route with its own
# title/meta/canonical/OG; this patch rewrites the router and every
# internal/share link to the clean paths and keeps legacy #/ links working
# by redirecting them. Applied here so a Space export cannot silently
# revert the site to hash routing; fails loudly if the export's router
# changed shape.
CLEAN_URL_BLOCKS = [
    (
        'var SHARE_BASE="https://humanalmanac.org"; /* registered domain; share/citation text carries absolute URLs with the hash route appended */\n'
        'function shareURL(hash){return SHARE_BASE?SHARE_BASE+"/"+hash:hash}',
        'var SHARE_BASE="https://humanalmanac.org"; /* registered domain; share/citation text carries absolute clean URLs */\n'
        'function shareURL(path){return SHARE_BASE?SHARE_BASE+path:path}',
    ),
    (
        'function go(html,nav,title){app.innerHTML=html;setNav(nav||"");document.title=(title?title+" · ":"")+"Human Almanac";window.scrollTo(0,0);bindGo(app);',
        'function go(html,nav,title,desc){app.innerHTML=html;setNav(nav||"");document.title=(title?title+" · ":"")+"Human Almanac";syncMeta(desc);window.scrollTo(0,0);bindGo(app);',
    ),
    (
        'function hrefFor(go,arg){return "#/"+go+(arg?"/"+arg:"")}',
        'function hrefFor(go,arg){return pathFor(go,arg)}',
    ),
    (
        ' go(h,"home","Entry "+e.no+" · "+e.title);',
        ' go(h,"home","Entry "+e.no+" · "+e.title,e.q);',
    ),
    (
        ' go(h,"claims",c.claim);',
        ' go(h,"claims",c.claim,"Verdict: "+c.verdict+". "+c.why);',
    ),
    (
        'function route(name,arg){name=String(name).toLowerCase();if(arg)arg=String(arg).toLowerCase();\n'
        ' var hash="#/"+name+(arg?"/"+arg:"");\n'
        ' if(!routing&&location.hash!==hash){try{history.pushState(null,"",hash)}catch(e){}}',
        'function route(name,arg){name=String(name).toLowerCase();if(arg)arg=String(arg).toLowerCase();\n'
        ' var path=pathFor(name,arg);\n'
        ' if(!routing&&location.pathname!==path){try{history.pushState(null,"",path)}catch(e){}}',
    ),
    (
        ' else notFoundScreen("#/"+name+(arg?"/"+arg:""));',
        ' else notFoundScreen(pathFor(name,arg));',
    ),
    (
        'bindGo(document);\n'
        'window.addEventListener("hashchange",function(){if(location.hash!=="#main")parseHash()});\n'
        'document.getElementById("skip-link").addEventListener("click",function(ev){ev.preventDefault();var m=document.getElementById("main");m.focus({preventScroll:true});m.scrollIntoView()});\n'
        'function parseHash(){\n'
        ' var parts=location.hash.replace(/^#\\//,"").split("/");\n'
        ' var name=(parts[0]||"home").toLowerCase(),arg=parts[1]?parts[1].toLowerCase():undefined;\n'
        ' var known={home:1,index:1,entry:1,measure:1,bigfive:1,calc:1,daily:1,claims:1,claim:1,methods:1,corrections:1};\n'
        ' if(location.hash&&location.hash.indexOf("#/")!==0&&location.hash!=="#main"){routing=true;notFoundScreen(location.hash);routing=false;return}\n'
        ' routing=true;route(known[name]?name:"__404",arg);routing=false;\n'
        '}',
        r'''bindGo(document);
/* HA_CLEAN_URLS: clean per-page paths; legacy #/ routes redirect here. */
var HA_PATHS={home:"/",index:"/index-a-z/",measure:"/measure/",bigfive:"/measure/big-five/",calc:"/measure/height-bmi/",daily:"/daily/",claims:"/claims/",methods:"/methods/",corrections:"/corrections/"};
function pathFor(name,arg){
 if(name==="entry")return "/entries/"+(arg||"")+"/";
 if(name==="claim")return "/claims/"+(arg||"")+"/";
 return HA_PATHS[name]||"/"+name+"/";
}
function routeFromPath(pathname){
 var parts=pathname.split("/").filter(function(p){return p}).map(function(p){try{return decodeURIComponent(p).toLowerCase()}catch(e){return p.toLowerCase()}});
 if(!parts.length)return["home"];
 if(parts.length===1){
  if(parts[0]==="index-a-z"||parts[0]==="index")return["index"];
  if(parts[0]==="measure")return["measure"];
  if(parts[0]==="bigfive")return["bigfive"];
  if(parts[0]==="calc")return["calc"];
  if(parts[0]==="daily")return["daily"];
  if(parts[0]==="claims")return["claims"];
  if(parts[0]==="methods")return["methods"];
  if(parts[0]==="corrections")return["corrections"];
 }
 if(parts.length===2){
  if(parts[0]==="entries"||parts[0]==="entry")return["entry",parts[1]];
  if(parts[0]==="claims"||parts[0]==="claim")return["claim",parts[1]];
  if(parts[0]==="measure"&&parts[1]==="big-five")return["bigfive"];
  if(parts[0]==="measure"&&parts[1]==="height-bmi")return["calc"];
 }
 return null;
}
function syncMeta(desc){
 var url=SHARE_BASE+location.pathname;
 function set(sel,attr,val){var el=document.querySelector(sel);if(el)el.setAttribute(attr,val)}
 set('link[rel="canonical"]',"href",url);
 set('meta[property="og:url"]',"content",url);
 set('meta[property="og:title"]',"content",document.title);
 set('meta[name="twitter:title"]',"content",document.title);
 var d=desc||"Measured human variation with overlap and uncertainty shown: intelligence, height, income, fertility, lifespan — every number sourced, figures with downloadable estimate records.";
 set('meta[name="description"]',"content",d);
 set('meta[property="og:description"]',"content",d);
 set('meta[name="twitter:description"]',"content",d);
}
function parseLocation(){
 if(location.hash&&location.hash.indexOf("#/")===0){
  var parts=location.hash.replace(/^#\//,"").split("/");
  var name=(parts[0]||"home").toLowerCase(),arg=parts[1]?parts[1].toLowerCase():undefined;
  var known={home:1,index:1,entry:1,measure:1,bigfive:1,calc:1,daily:1,claims:1,claim:1,methods:1,corrections:1};
  if(!known[name]){routing=true;notFoundScreen(location.hash);routing=false;return}
  try{history.replaceState(null,"",pathFor(name,arg))}catch(e){}
  routing=true;route(name,arg);routing=false;return;
 }
 if(location.hash&&location.hash!=="#main"){routing=true;notFoundScreen(location.hash);routing=false;return}
 var r=routeFromPath(location.pathname);
 if(!r){routing=true;notFoundScreen(location.pathname);routing=false;return}
 var canonical=pathFor(r[0],r[1]);
 if(location.pathname!==canonical){try{history.replaceState(null,"",canonical)}catch(e){}}
 routing=true;route(r[0],r[1]);routing=false;
}
window.addEventListener("popstate",parseLocation);
window.addEventListener("hashchange",function(){if(location.hash!=="#main")parseLocation()});
document.addEventListener("click",function(ev){
 if(ev.defaultPrevented||ev.button!==0||ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.altKey)return;
 var a=ev.target&&ev.target.closest?ev.target.closest("a[href]"):null;
 if(!a||a.target==="_blank"||a.hasAttribute("download"))return;
 var url;try{url=new URL(a.href)}catch(e){return}
 if(url.origin!==location.origin)return;
 if(url.hash&&url.hash.indexOf("#/")===0){ev.preventDefault();location.hash=url.hash;return}
 if(url.hash==="#main")return;
 if(!routeFromPath(url.pathname))return;
 ev.preventDefault();
 if(url.pathname===location.pathname){window.scrollTo(0,0);return}
 try{history.pushState(null,"",url.pathname)}catch(e){location.href=url.pathname;return}
 parseLocation();
});
document.getElementById("skip-link").addEventListener("click",function(ev){ev.preventDefault();var m=document.getElementById("main");m.focus({preventScroll:true});m.scrollIntoView()});''',
    ),
    (
        "\nparseHash();\n",
        "\nparseLocation();\n",
    ),
]

CLEAN_URL_LINKS = [
    ('href="#/home"', 'href="/"'),
    ('href="#/index"', 'href="/index-a-z/"'),
    ('href="#/measure"', 'href="/measure/"'),
    ('href="#/bigfive"', 'href="/measure/big-five/"'),
    ('href="#/calc"', 'href="/measure/height-bmi/"'),
    ('href="#/daily"', 'href="/daily/"'),
    ('href="#/claims"', 'href="/claims/"'),
    ('href="#/claim/', 'href="/claims/'),
    ('href="#/entry/', 'href="/entries/'),
    ('href="#/methods"', 'href="/methods/"'),
    ('href="#/corrections"', 'href="/corrections/"'),
    ('shareURL("#/entry/', 'shareURL("/entries/'),
    ("shareURL('#/entry/", "shareURL('/entries/"),
    ('shareURL("#/bigfive")', 'shareURL("/measure/big-five/")'),
    ('shareURL("#/calc")', 'shareURL("/measure/height-bmi/")'),
    ('shareURL("#/daily")', 'shareURL("/daily/")'),
    ("shareURL('#/claim/", "shareURL('/claims/"),
    ('https://humanalmanac.org/#/entry/', 'https://humanalmanac.org/entries/'),
    ('notFoundScreen(id?"#/entry/"+id:"#/entry")',
     'notFoundScreen(id?"/entries/"+id+"/":"/entries/")'),
    ('notFoundScreen("#/claim/"+id)', 'notFoundScreen("/claims/"+id+"/")'),
]


def patch_clean_urls(html):
    changed = False
    for old, new in CLEAN_URL_BLOCKS:
        if old in html:
            html = html.replace(old, new, 1)
            changed = True
        elif new not in html:
            fail("index.html: clean-URL patch cannot find its anchor — "
                 "the export's router changed shape; update CLEAN_URL_BLOCKS "
                 f"in build_text.py. Missing anchor starts: {old[:80]!r}")
    for old, new in CLEAN_URL_LINKS:
        if old in html:
            html = html.replace(old, new)
            changed = True
    # Canonical clean URLs end in a slash; dynamic hrefs/share URLs built
    # from ids need it appended explicitly.
    for pattern, repl in [
        (r'href="/(entries|claims)/([a-z0-9-]+)"', r'href="/\1/\2/"'),
        (r"""href="/(entries|claims)/'\+([A-Za-z_.]+)\+'\"""",
         r"""href="/\1/'+\2+'/" """.strip()),
        (r"""shareURL\(["']/(entries|claims)/["']\+([A-Za-z_.]+)\)""",
         r"""shareURL("/\1/"+\2+"/")"""),
        (r"https://humanalmanac\.org/entries/'\+e\.id\+'</span>",
         r"https://humanalmanac.org/entries/'+e.id+'/</span>"),
    ]:
        html, n = re.subn(pattern, repl, html)
        changed = changed or n > 0
    for leftover in ('href="#/', 'shareURL("#/', "shareURL('#/", "parseHash"):
        if leftover in html:
            fail(f"index.html: clean-URL patch left {leftover!r} behind")
    if "HA_CLEAN_URLS" not in html:
        fail("index.html: HA_CLEAN_URLS router missing after patch")
    return html, changed


def patch_index(html):
    changed = False
    if 'src="text-overrides.js"' not in html:
        anchor = '<script>\n"use strict";'
        if anchor not in html:
            fail("index.html: cannot find main script anchor to insert text-overrides.js")
        html = html.replace(anchor, '<script src="text-overrides.js"></script>\n' + anchor, 1)
        changed = True
    if "HA_TEXT_APPLY" not in html:
        claims_at = html.index("var CLAIMS=")
        anchor_at = html.index("\n];\nvar DAILY=", claims_at)
        html = html[:anchor_at] + "\n];" + APPLIER + html[anchor_at + len("\n];"):]
        changed = True
    # Motion layer: replace the marked block, or inject before </style>.
    motion_re = re.compile(r"\n?/\* HA_MOTION:BEGIN.*?/\* HA_MOTION:END \*/\n", re.S)
    if motion_re.search(html):
        new_html = motion_re.sub(lambda _: MOTION_CSS, html, count=1)
    elif "</style>" in html:
        new_html = html.replace("</style>", MOTION_CSS + "</style>", 1)
    else:
        fail("index.html: cannot find </style> to inject the HA_MOTION layer")
    if new_html != html:
        html, changed = new_html, True
    # Desktop scale layer: same replace-or-inject treatment as motion.
    scale_re = re.compile(r"\n?/\* HA_SCALE:BEGIN.*?/\* HA_SCALE:END \*/\n", re.S)
    if scale_re.search(html):
        new_html = scale_re.sub(lambda _: SCALE_CSS, html, count=1)
    elif "</style>" in html:
        new_html = html.replace("</style>", SCALE_CSS + "</style>", 1)
    else:
        fail("index.html: cannot find </style> to inject the HA_SCALE layer")
    if new_html != html:
        html, changed = new_html, True
    for old, new in MOTION_HOOKS:
        if old in html:
            html = html.replace(old, new, 1)
            changed = True
    html, clean_changed = patch_clean_urls(html)
    html, topic_changed = patch_topic(html)
    return html, changed or clean_changed or topic_changed


def main():
    if not CONTENT.exists():
        fail("content.md not found")
    if not INDEX.exists():
        fail("index.html not found")
    index_html = INDEX.read_text(encoding="utf-8")
    want_entries, want_claims = known_ids(index_html)

    blocks = parse_blocks(CONTENT.read_text(encoding="utf-8"))
    entries, claims = {}, {}
    for b in blocks:
        target = entries if b["kind"] == "Entry" else claims
        if b["id"] in target:
            fail(f"duplicate {b['kind']} id {b['id']!r} in content.md")
        target[b["id"]] = build_entry(b) if b["kind"] == "Entry" else build_claim(b)

    for label, got, want in [("entry", entries, want_entries), ("claim", claims, want_claims)]:
        unknown = sorted(set(got) - set(want))
        missing = sorted(set(want) - set(got))
        if unknown:
            fail(f"content.md has unknown {label} id(s) {unknown} — check the [id: ...] tags")
        if missing:
            fail(f"content.md is missing {label}(s) {missing} — every {label} must be present")

    payload = {"entries": entries, "claims": claims}
    OUT.write_text(
        "/* Generated from content.md by build_text.py — do not edit by hand. */\n"
        "window.HA_TEXT = " + json.dumps(payload, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )
    patched, changed = patch_index(index_html)
    if changed:
        INDEX.write_text(patched, encoding="utf-8")
    # Stamp a static page per clean URL (own title/meta/canonical/OG,
    # plain-text answer summary, sitemap/robots/404). Imported here so
    # build_pages stays usable standalone and no import cycle forms.
    sys.path.insert(0, str(ROOT))
    import build_pages
    pages, pages_changed = build_pages.generate(patched, entries, claims)
    print(f"build_text: wrote {OUT.name} ({len(entries)} entries, {len(claims)} claims)"
          + ("; patched index.html" if changed else "; index.html already patched")
          + f"; generated {pages} clean-URL pages ({pages_changed} files changed)")


if __name__ == "__main__":
    main()
