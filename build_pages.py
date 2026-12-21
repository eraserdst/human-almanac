#!/usr/bin/env python3
"""Generate a static page per clean URL for humanalmanac.org.

Every entry, claim, and tool gets its own address (/entries/height-sex/,
/daily/, /claims/<id>/, ...) as a real file on GitHub Pages, with its own
<title>, meta description, canonical, Open Graph/Twitter card, JSON-LD, and
a plain-text summary of the answer inside #app (replaced by the full
interactive page when JavaScript runs; readable by crawlers and no-JS
readers as-is). Also writes 404.html, sitemap.xml, robots.txt, .nojekyll.

Called by build_text.py on every build (locally and in GitHub Actions), so
the generated pages cannot drift from content.md / index.html. Do not edit
the generated folders by hand — they are overwritten.
"""
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://humanalmanac.org"
OG_IMAGE = BASE + "/assets/og.png"
SITE_DESC = ("Measured human variation with overlap and uncertainty shown: "
             "intelligence, height, income, fertility, lifespan — every "
             "number sourced, figures with downloadable estimate records.")

GENERATED_DIRS = ["entries", "claims", "measure", "daily", "methods",
                  "corrections", "index-a-z"]


def plain(rich_text):
    text = re.sub(r"<br\s*/?>", " ", rich_text or "")
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def truncate(text, limit=158):
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:—-")
    return cut + "…"


def esc_attr(text):
    return html.escape(text, quote=True)


def entry_numbers():
    """id -> (number, title) from content.md headings."""
    out = {}
    content = ROOT / "content.md"
    if content.exists():
        for m in re.finditer(r"^# Entry (\d+) · (.+?) \[id: ([a-z0-9-]+)\]",
                             content.read_text(encoding="utf-8"), re.M):
            out[m.group(3)] = (m.group(1), m.group(2).strip())
    return out


def summary_entry(no, entry):
    brief = "".join(f"<li>{b}</li>" for b in entry.get("brief", []))
    return (
        '<section class="screen active">'
        f'<div class="crumb"><a href="/">Contents</a> · <b>Entry {no}</b></div>'
        f"<h1>{html.escape(plain(entry['title']))}</h1>"
        f'<p class="lede">{html.escape(plain(entry["q"]))}</p>'
        f'<div class="answer">{entry["answer"]}</div>'
        + (f'<ul class="tight">{brief}</ul>' if brief else "")
        + '<p class="small">Figures, estimate records, sources, and '
          'corrections for this entry load with the full page.</p></section>'
    )


def summary_claim(claim):
    return (
        '<section class="screen active">'
        '<div class="crumb"><a href="/claims/">Common Claims</a> · <b>Claim</b></div>'
        f"<h1>{html.escape(plain(claim['claim']))}</h1>"
        f'<div class="answer"><b>Verdict: {html.escape(plain(claim["verdict"]))}.</b> '
        f'{html.escape(plain(claim["why"]))}</div>'
        '<p class="small">The case for the claim, line by line, and the '
        'evidence behind the verdict load with the full page.</p></section>'
    )


def summary_simple(title, lede, links):
    items = "".join(f'<li><a href="{href}">{html.escape(label)}</a></li>'
                    for href, label in links)
    return (
        '<section class="screen active">'
        f"<h1>{html.escape(title)}</h1>"
        f'<p class="lede">{html.escape(lede)}</p>'
        + (f'<ul class="tight">{items}</ul>' if items else "")
        + "</section>"
    )


def routes(entries, claims):
    """(path, title, description, summary_html, jsonld_type) per page."""
    numbers = entry_numbers()
    entry_links = []
    out = []
    for eid, entry in entries.items():
        no, _ = numbers.get(eid, ("", entry["title"]))
        title = f"Entry {no} · {plain(entry['title'])}" if no else plain(entry["title"])
        desc = truncate(f"{plain(entry['q'])} {plain(entry['answer'])}")
        out.append((f"/entries/{eid}/", title, desc,
                    summary_entry(no, entry), "Article"))
        entry_links.append((f"/entries/{eid}/",
                            f"Entry {no} · {plain(entry['title'])}"))
    claim_links = []
    for cid, claim in claims.items():
        desc = truncate(f"Verdict: {plain(claim['verdict'])}. {plain(claim['why'])}")
        out.append((f"/claims/{cid}/", plain(claim["claim"]), desc,
                    summary_claim(claim), "Article"))
        claim_links.append((f"/claims/{cid}/", plain(claim["claim"])))

    static = [
        ("/index-a-z/", "Index A–Z",
         "Every published Human Almanac entry and claim, alphabetical.",
         summary_simple("Index A–Z",
                        "Published entries, alphabetical. Topics in "
                        "preparation are listed as such on the full page, "
                        "not linked to empty pages.",
                        entry_links + claim_links), "WebPage"),
        ("/measure/", "Measure",
         "Locate yourself in a distribution: a Big Five inventory and a "
         "height & BMI percentile calculator, with norms and limits stated.",
         summary_simple("Locate yourself in a distribution",
                        "Instruments with their norms, reliability, and "
                        "limits stated before you start. Nothing is sent "
                        "or stored.",
                        [("/measure/big-five/", "Big Five inventory"),
                         ("/measure/height-bmi/", "Height & BMI percentile")]),
         "WebPage"),
        ("/measure/big-five/", "Big Five inventory",
         "Twenty specimen items locating you in five trait distributions. "
         "Specimen norms and unmeasured reliability are disclosed; results "
         "are bands, never a type label.",
         summary_simple("Big Five inventory",
                        "Free, about three minutes, no account, nothing "
                        "sent. Specimen norms; reliability unmeasured; "
                        "results shown as bands with no exact percentile.",
                        [("/entries/personality/", "Entry 002 · Personality (Big Five)")]),
         "WebPage"),
        ("/measure/height-bmi/", "Height & BMI percentile",
         "Your height percentile and BMI band against NHANES measured "
         "norms for U.S. adults 20+, with the sensitivity interval shown.",
         summary_simple("Height & BMI percentile",
                        "Norms: NHANES measured means, U.S. adults 20+, "
                        "Aug 2021–Aug 2023. Nothing is stored or sent.",
                        [("/entries/height-sex/", "Entry 003 · Adult height by sex (U.S.)"),
                         ("/entries/body-mass/", "Entry 004 · Body mass & obesity")]),
         "WebPage"),
        ("/daily/", "Today’s calibration",
         "One number from the entries, guessed before it is shown. The "
         "skill being trained is calibration: knowing how much you know.",
         summary_simple("Today’s calibration",
                        "One number from the entries, guessed before it is "
                        "shown, with a spoiler-free share and a forgiving "
                        "streak.", []), "WebPage"),
        ("/claims/", "Common Claims",
         "Widely repeated claims about human nature that data can decide: "
         "strongest fair form, arguments line by line, verdict follows "
         "the evidence.",
         summary_simple("Claims examined",
                        "Each claim is stated in its strongest fair form, "
                        "its supporting arguments are taken one at a time, "
                        "and the verdict follows the evidence.",
                        claim_links), "WebPage"),
        ("/methods/", "Methods & evidence standards",
         "How Human Almanac numbers are sourced and graded: estimate "
         "records, overlap, uncertainty, and what would change an entry.",
         summary_simple("Methods & evidence standards",
                        "Every number comes from an estimate record: value, "
                        "population, years, method, source, evidence grade.",
                        [("/corrections/", "Corrections")]), "WebPage"),
        ("/corrections/", "Corrections",
         "Report an error in the Human Almanac; the correction log records "
         "what changed, when, and how severe it was.",
         summary_simple("Corrections",
                        "Found an error? The correction route and log are "
                        "on the full page.",
                        [("/methods/", "Methods & evidence standards")]),
         "WebPage"),
    ]
    return static + out, entry_links


def set_meta(page, pattern, replacement):
    new, n = re.subn(pattern, replacement, page, count=1)
    if n == 0:
        raise SystemExit(f"build_pages: meta pattern not found: {pattern}")
    return new


def transform(index_html, path, title, desc, summary, ld_type, noindex=False):
    page = index_html
    full_title = title if title.startswith("Human Almanac") else f"{title} · Human Almanac"
    url = BASE + path
    page = set_meta(page, r"<title>.*?</title>",
                    f"<title>{html.escape(full_title)}</title>")
    page = set_meta(page, r'(<meta name="description" content=")[^"]*(")',
                    lambda m: m.group(1) + esc_attr(desc) + m.group(2))
    if noindex:
        page = re.sub(r'<link rel="canonical"[^>]*>\n?', "", page, count=1)
        page = re.sub(r'<meta property="og:url"[^>]*>\n?', "", page, count=1)
        page = page.replace('<meta name="color-scheme" content="light dark">',
                            '<meta name="color-scheme" content="light dark">\n'
                            '<meta name="robots" content="noindex">', 1)
    else:
        page = set_meta(page, r'(<link rel="canonical" href=")[^"]*(")',
                        lambda m: m.group(1) + url + m.group(2))
        page = set_meta(page, r'(<meta property="og:url" content=")[^"]*(")',
                        lambda m: m.group(1) + url + m.group(2))
    page = set_meta(page, r'(<meta property="og:title" content=")[^"]*(")',
                    lambda m: m.group(1) + esc_attr(full_title) + m.group(2))
    page = set_meta(page, r'(<meta property="og:description" content=")[^"]*(")',
                    lambda m: m.group(1) + esc_attr(desc) + m.group(2))
    page = set_meta(page, r'(<meta name="twitter:title" content=")[^"]*(")',
                    lambda m: m.group(1) + esc_attr(full_title) + m.group(2))
    if 'name="twitter:description"' in page:
        page = set_meta(page, r'(<meta name="twitter:description" content=")[^"]*(")',
                        lambda m: m.group(1) + esc_attr(desc) + m.group(2))
    else:
        page = page.replace(
            '<meta name="twitter:image"',
            f'<meta name="twitter:description" content="{esc_attr(desc)}">\n'
            '<meta name="twitter:image"', 1)
    # Per-page structured data, replaced wholesale on each build.
    page = re.sub(r"<!--HA_PAGE_META-->.*?<!--/HA_PAGE_META-->\n?", "", page,
                  flags=re.S)
    if not noindex:
        ld = {
            "@context": "https://schema.org",
            "@type": ld_type,
            "headline" if ld_type == "Article" else "name": title,
            "description": desc,
            "url": url,
            "inLanguage": "en",
            "isPartOf": {"@type": "WebSite", "name": "Human Almanac",
                         "url": BASE + "/"},
            "image": OG_IMAGE,
        }
        block = ("<!--HA_PAGE_META-->\n"
                 '<script type="application/ld+json">'
                 + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
                 + "</script>\n<!--/HA_PAGE_META-->\n")
        page = page.replace("</head>", block + "</head>", 1)
    # The manuscript overrides live at the root; subpages must not look
    # for them relative to their own folder.
    page = page.replace('src="text-overrides.js"', 'src="/text-overrides.js"')
    # Static summary inside #app; the app replaces it on render.
    wrapped = f"<!--HA_STATIC_SUMMARY-->{summary}<!--/HA_STATIC_SUMMARY-->"
    if "<!--HA_STATIC_SUMMARY-->" in page:
        page = re.sub(r"<!--HA_STATIC_SUMMARY-->.*?<!--/HA_STATIC_SUMMARY-->",
                      lambda _: wrapped, page, count=1, flags=re.S)
    elif '<div id="app"></div>' in page:
        page = page.replace('<div id="app"></div>',
                            f'<div id="app">{wrapped}</div>', 1)
    else:
        raise SystemExit("build_pages: cannot find #app to place the summary")
    return page


def write_if_changed(path, text):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def generate(index_html, entries, claims):
    """Write every generated page; return (page_count, changed_count)."""
    all_routes, entry_links = routes(entries, claims)
    changed = 0

    # Root page: home summary + structured data, original title/desc.
    home_summary = summary_simple(
        "How people differ, by how much, and why.",
        "A reference work of measured human variation: distributions, "
        "overlap, uncertainty, and sources on every figure. First edition: "
        f"{len(entries)} entries across mind, body, life outcomes, "
        "populations, and demography.",
        entry_links + [("/daily/", "Today’s calibration"),
                       ("/claims/", "Common Claims"),
                       ("/measure/", "Measure"),
                       ("/methods/", "Methods & evidence standards")])
    root_page = transform(
        index_html, "/",
        "Human Almanac — How people differ, by how much, and why",
        SITE_DESC, home_summary, "WebSite")
    # Root keeps the relative overrides path (it is at the root).
    root_page = root_page.replace('src="/text-overrides.js"',
                                  'src="text-overrides.js"')
    if write_if_changed(ROOT / "index.html", root_page):
        changed += 1

    expected = set()
    for path, title, desc, summary, ld_type in all_routes:
        page = transform(root_page, path, title, desc, summary, ld_type)
        target = ROOT / path.strip("/") / "index.html"
        expected.add(target.resolve())
        if write_if_changed(target, page):
            changed += 1

    # Prune generated pages whose route no longer exists (removed entry),
    # identified by our marker so hand-written files are never touched.
    for name in GENERATED_DIRS:
        folder = ROOT / name
        if not folder.is_dir() or folder.resolve().parent != ROOT.resolve():
            continue
        for stale in sorted(folder.rglob("index.html"), reverse=True):
            if stale.resolve() in expected:
                continue
            if "HA_PAGE_META" in stale.read_text(encoding="utf-8",
                                                 errors="ignore"):
                stale.unlink()
                changed += 1
                parent = stale.parent
                while parent != folder and not any(parent.iterdir()):
                    parent.rmdir()
                    parent = parent.parent

    not_found = transform(
        root_page, "/404.html", "Not found",
        "No such page in this edition of the Human Almanac.",
        summary_simple("No such page in this edition",
                       "The address does not match an entry or section "
                       "published so far. It may belong to a later "
                       "edition, or the link may be mistyped.",
                       [("/", "Contents"), ("/index-a-z/", "Index A–Z")]),
        "WebPage", noindex=True)
    if write_if_changed(ROOT / "404.html", not_found):
        changed += 1

    today = date.today().isoformat()
    urls = ["/"] + [r[0] for r in all_routes]
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join(f"<url><loc>{BASE}{u}</loc>"
                         f"<lastmod>{today}</lastmod></url>\n" for u in urls)
               + "</urlset>\n")
    if write_if_changed(ROOT / "sitemap.xml", sitemap):
        changed += 1
    if write_if_changed(ROOT / "robots.txt",
                        f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n"):
        changed += 1
    if write_if_changed(ROOT / ".nojekyll", ""):
        changed += 1
    return len(all_routes) + 1, changed
