#!/usr/bin/env python3
"""Build text-overrides.js from content.md, and patch index.html to load it.

content.md is the source of truth for all entry and Common Claims prose on
humanalmanac.org. Edit that file, commit, and GitHub Actions runs this script
and commits the regenerated text-overrides.js; GitHub Pages then serves it.

Run locally after exporting a fresh index.html from the Human Almanac Space:
    python3 build_text.py
It re-adds the <script src="text-overrides.js"> tag and the override applier
if the export dropped them, so Alex's text in content.md always wins over
whatever prose the export contains.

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
    return html, changed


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
    print(f"build_text: wrote {OUT.name} ({len(entries)} entries, {len(claims)} claims)"
          + ("; patched index.html" if changed else "; index.html already patched"))


if __name__ == "__main__":
    main()
