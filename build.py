#!/usr/bin/env python3
"""Builds the static site into dist/ (production) or preview/ (with index.html links).

Usage:
  python3 build.py                          -> dist/            clean URLs, for GitHub Pages
  python3 build.py --preview                -> preview-<theme>/ links end in index.html, for opening files directly
  python3 build.py --theme=makara [...]     pick the theme (atolye or makara; default THEME below)
"""
import datetime
import html
import json
import math
import re
import shutil
import sys
from urllib.parse import urlparse
from pathlib import Path

import art as A
import content as C

# ---- Settings to fill in before going live -------------------------------
SITE_NAME = "FilamentMath"                # change if you buy a different domain
BASE_URL = "https://misutea16.github.io/filamentmath"  # live address, no trailing slash; change to your domain once you buy one
CONTACT_EMAIL = ""                        # e.g. hello@yourdomain.com
ADSENSE_CLIENT = ""                       # e.g. ca-pub-1234567890123456, once AdSense approves the site
CNAME = ""                                # same domain without https://, for GitHub Pages
THEME = "atolye"                          # atolye (dark workshop) or makara (colourful spools)
# --------------------------------------------------------------------------

ROOT = Path(__file__).parent
TODAY = datetime.date.today().isoformat()
PREVIEW = "--preview" in sys.argv
for _arg in sys.argv[1:]:
    if _arg.startswith("--theme="):
        THEME = _arg.split("=", 1)[1]
if THEME not in A.HERO:
    sys.exit(f"Unknown theme {THEME!r}; use one of {', '.join(A.HERO)}")
OUT = ROOT / (f"preview-{THEME}" if PREVIEW else "dist")
CALC_BY_SLUG = {c["slug"]: c for c in C.CALCULATORS}

e = html.escape
SEARCH_META = ('<meta name="claude:search" content="Preview of a free 3D printing calculator website. Visitors enter numbers and get print cost, '
               'filament length, extruder E-steps, Klipper rotation distance, flow rate, max speed and selling price. Illustrated calculator pages with a theme of their own, formulas, worked examples and FAQs.">')


def page(path, title, description, body, depth, extra_head="", relative=True):
    """Wrap body in the shared layout. path is like 'calculators/e-steps/' ('' for home)."""
    canonical = f"{BASE_URL}/{path}"
    ads = ""
    if ADSENSE_CLIENT:
        ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(ADSENSE_CLIENT)}" '
               'crossorigin="anonymous"></script>')
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{SEARCH_META if PREVIEW and depth == 0 else ""}
<link rel="canonical" href="{e(canonical)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{e(canonical)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="{A.FONTS[THEME]}">
<link rel="stylesheet" href="/static/style.css">
<link rel="stylesheet" href="/static/theme-{THEME}.css">
{ads}
{extra_head}
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="/">{A.LOGO}{e(SITE_NAME[:-4])}<span>{e(SITE_NAME[-4:])}</span></a>
<nav><a href="/calculators/">Calculators</a><a href="/materials/">Materials</a></nav>
</div></header>
<main>
{body}
</main>
<footer class="site"><div class="wrap">
<p><a href="/about/">About</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></p>
<p>© {datetime.date.today().year} {e(SITE_NAME)}. Free 3D printing calculators. Results are estimates; check them before relying on them.</p>
</div></footer>
</body>
</html>
"""
    return relink(doc, depth) if relative else doc


def relink(doc, depth):
    """Turn root links (/x/) into relative ones so the site works on any host or folder."""
    prefix = "../" * depth if depth else "./"

    def fix(m):
        attr, target = m.group(1), m.group(2)
        if PREVIEW and (target == "" or target.endswith("/")):
            target += "index.html"
        return f'{attr}="{prefix}{target}"'
    return re.sub(r'(href|src)="/(?!/)([^"]*)"', fix, doc)


def write(path, doc):
    f = OUT / path / "index.html" if path else OUT / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding="utf-8")


def depth_of(path):
    return path.count("/")


def band(title, lead="", crumbs=None, icon_slug=None):
    """Coloured page header with breadcrumbs, title, lead and an optional icon."""
    crumbs = crumbs if crumbs is not None else [("Home", "/")]
    trail = " › ".join(f'<a href="{u}">{e(t)}</a>' for t, u in crumbs)
    lead_html = f'<p class="lead">{e(lead)}</p>' if lead else ""
    art = A.icon(icon_slug, "icon") if icon_slug else ""
    return (f'<section class="pagehead"><div class="wrap"><div><p class="crumbs">{trail}</p>'
            f'<h1>{e(title)}</h1>{lead_html}</div>{art}</div></section>')


# ---- Calculator pages ------------------------------------------------------

def field_html(f):
    if f["kind"] == "group":
        inner = "\n".join(field_html(x) for x in f["fields"])
        return f'<fieldset data-mode="{e(f["mode"])}">\n{inner}\n</fieldset>'
    cls = ' class="full"' if f.get("full") else ""
    unit = f' <small>({e(f["unit"])})</small>' if f.get("unit") else ""
    help_ = f'<small>{e(f["help"])}</small>' if f.get("help") else ""
    if f["kind"] == "select":
        opts = "".join(
            f'<option value="{e(v)}"{" selected" if v == f["default"] else ""}>{e(t)}</option>'
            for v, t in f["options"])
        ctrl = f'<select name="{e(f["name"])}">{opts}</select>'
    elif f["kind"] == "text":
        ctrl = f'<input type="text" name="{e(f["name"])}" value="{e(str(f["default"]))}" maxlength="4">'
    else:
        ctrl = (f'<input type="number" inputmode="decimal" step="{e(f["step"])}" '
                f'name="{e(f["name"])}" value="{e(str(f["default"]))}">')
    return f'<label{cls}>{e(f["label"])}{unit}{ctrl}{help_}</label>'


def length_rows():
    rows = []
    for name, dens, *_ in C.MATERIAL_TABLE:
        rho = float(dens)
        m175 = 1000 / (rho * math.pi * 1.75 ** 2 / 4)
        m285 = 1000 / (rho * math.pi * 2.85 ** 2 / 4)
        rows.append(f"<tr><td>{e(name)}</td><td>{dens}</td><td>{m175:.0f} m</td><td>{m285:.0f} m</td></tr>")
    return "\n".join(rows)


def calc_page(c):
    path = f"calculators/{c['slug']}/"
    fields = "\n".join(field_html(f) for f in c["fields"])
    steps = ""
    if c.get("steps"):
        steps = "<h2>Step by step</h2><ol class=\"steps\">" + "".join(f"<li>{e(s)}</li>" for s in c["steps"]) + "</ol>"
    extra = c.get("extra", "").replace("{rows}", length_rows())
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in c["faq"])
    related = "".join(card(CALC_BY_SLUG[s]) for s in c["related"])
    body = f"""{band(c['name'], c['lead'], [("Home", "/"), ("Calculators", "/calculators/")], c['slug'])}
<div class="wrap narrow">
<section class="tool"><div class="tool-grid">
<form class="calc" data-calc="{e(c['calc'])}" autocomplete="off">
{fields}
</form>
<div>
<div id="result" aria-live="polite"></div>
<div class="buttons"><button type="button" id="copy">Copy result</button><button type="button" id="reset" class="ghost">Reset</button></div>
<p class="note">Your inputs are saved in this browser so they're here next time.</p>
</div>
</div></section>
<div class="ad-slot"></div>
{steps}
<h2>How it works</h2>
{c['how']}
<h2>Worked example</h2>
{c['example']}
{extra}
<h2>Questions</h2>
{faq}
<h2>Related calculators</h2>
<ul class="grid">{related}</ul>
</div>
<script src="/static/calc-core.js"></script>
<script src="/static/app.js"></script>"""
    ld = [{
        "@context": "https://schema.org", "@type": "WebApplication", "name": c["name"],
        "url": f"{BASE_URL}/{path}", "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "description": c["description"]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]}]
    head = "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in ld)
    write(path, page(path, c["seo_title"], c["description"], body, depth_of(path), head))
    return path


def card(c):
    return (f'<li><a href="/calculators/{e(c["slug"])}/">{A.icon(c["slug"])}<div><strong>{e(c["name"])}</strong>'
            f'<span>{e(c["card"])}</span></div></a></li>')


MATERIALS_CARD = ('<li><a href="/materials/">' + A.icon("materials") + '<div><strong>Filament Materials Chart</strong>'
                  '<span>Temperatures, density and drying for 7 materials.</span></div></a></li>')


# ---- Other pages -----------------------------------------------------------

def home():
    popular = "".join(card(CALC_BY_SLUG[s]) for s in C.HOME_POPULAR)
    rest = "".join(card(c) for c in C.CALCULATORS if c["slug"] not in C.HOME_POPULAR)
    body = f"""<section class="hero"><div class="wrap">
<div><h1>Know what every print <em>really</em> costs</h1>
<p>Free 3D printing calculators for cost, filament, calibration and pricing. Every tool shows its formula and a worked example. No sign-up.</p>
<a class="cta" href="/calculators/3d-print-cost/">Open the cost calculator</a></div>
<div class="art">{A.HERO[THEME]}</div>
</div></section>
<div class="wrap">
<h2>Most used</h2>
<ul class="grid">{popular}</ul>
<h2>More calculators</h2>
<ul class="grid">{rest}{MATERIALS_CARD}</ul>
<h2>Why these calculators</h2>
<p>Each tool shows its formula and a worked example, so you can check the result yourself. Your inputs stay in your browser and are remembered for next time.</p>
</div>"""
    write("", page("", f"{SITE_NAME} – Free 3D Printing Calculators",
                   "Free 3D printing calculators: print cost, filament weight to length, E-steps, Klipper rotation distance, flow rate, max speed and selling price.",
                   body, 0))


def calculators_index():
    groups = [("Cost and pricing", ["3d-print-cost", "resin-cost", "electricity-cost", "selling-price"], ""),
              ("Filament", ["filament-length", "spool-remaining"], MATERIALS_CARD),
              ("Calibration and tuning", ["e-steps", "rotation-distance", "flow-rate", "volumetric-flow", "layer-height", "shrinkage"], "")]
    sections = "".join(f'<h2>{e(t)}</h2><ul class="grid">{"".join(card(CALC_BY_SLUG[s]) for s in slugs)}{more}</ul>'
                       for t, slugs, more in groups)
    body = f"""{band("All 3D printing calculators", "Every tool on the site, grouped by what you're trying to do.")}
<div class="wrap">{sections}</div>"""
    write("calculators/", page("calculators/", f"All 3D Printing Calculators – {SITE_NAME}",
                               "The full list of free 3D printing calculators for cost, filament and printer calibration.", body, 1))


def materials():
    rows = "".join(
        f'<tr><td><strong><span class="dot" style="background:{A.SWATCH[THEME][i % 7]}"></span>{e(n)}</strong></td>'
        f"<td>{d}</td><td>{noz}</td><td>{bed}</td><td>{enc}</td><td>{dry}</td><td>{e(use)}</td></tr>"
        for i, (n, d, noz, bed, enc, dry, use) in enumerate(C.MATERIAL_TABLE))
    body = f"""{band("Filament Materials Chart", "Typical printing temperatures, density, enclosure needs and drying settings for the seven most common FDM materials.", None, "materials")}
<div class="wrap">
<div class="table-scroll"><table class="data">
<tr><th>Material</th><th>Density (g/cm³)</th><th>Nozzle (°C)</th><th>Bed (°C)</th><th>Enclosure</th><th>Drying</th><th>Typical use</th></tr>
{rows}
</table></div>
<p class="note">These are typical ranges across brands. Your spool's label and the maker's data sheet come first.
*Food contact depends on the exact filament, additives, the printer's hotend and how the part is finished; a PETG label alone doesn't make a print food safe.</p>
<div class="ad-slot"></div>
<h2>How to use these numbers</h2>
<ul>
<li><strong>Density</strong> turns grams into metres. Use it in the <a href="/calculators/filament-length/">weight to length converter</a> and the <a href="/calculators/spool-remaining/">spool remaining calculator</a>.</li>
<li><strong>Temperatures</strong> are starting points. Print a temperature tower to find the best value for your spool.</li>
<li><strong>Enclosure</strong>: ABS, ASA and PC warp and crack in drafts. A simple enclosure helps a lot.</li>
<li><strong>Drying</strong>: nylon, TPU and PC absorb moisture quickly. Wet filament pops, strings and prints weak parts.</li>
</ul>
<h2>Shrinkage and strength</h2>
<p>Materials that need high bed temperatures tend to shrink more as they cool. If parts must fit precisely, use the <a href="/calculators/shrinkage/">shrinkage calculator</a> for each material.</p>
</div>"""
    write("materials/", page("materials/", "Filament Materials Chart – Temperatures, Density and Drying",
                             "PLA, PETG, ABS, ASA, TPU, nylon and PC compared: nozzle and bed temperatures, density, enclosure and drying.", body, 1))


def simple(path, title, description, body):
    write(path, page(path, f"{title} – {SITE_NAME}", description,
                     f'{band(title)}\n<div class="wrap narrow">{body}</div>', depth_of(path)))


def legal():
    simple("about/", "About", f"About {SITE_NAME} and how its calculators work.", f"""
<p>{e(SITE_NAME)} is a small set of free calculators for people who 3D print as a hobby or sell their prints. It is built and maintained by a mechanical engineering student.</p>
<p>Every calculator shows the formula it uses and a worked example, so you can check the numbers yourself. Material values are typical figures from common manufacturer ranges, and the pages say so where it matters.</p>
<p>Found a mistake or want a new calculator? Use the <a href="/contact/">contact page</a>.</p>""")

    email = (f'<p>Email: <a href="mailto:{e(CONTACT_EMAIL)}">{e(CONTACT_EMAIL)}</a></p>'
             if CONTACT_EMAIL else "<p>A contact email will be added here soon.</p>")
    simple("contact/", "Contact", f"How to contact {SITE_NAME}.", f"""
<p>Questions, corrections and ideas for new calculators are welcome.</p>
{email}
<p>When you report a wrong result, please include the numbers you entered so it can be reproduced.</p>""")

    simple("privacy/", "Privacy Policy", f"How {SITE_NAME} handles your data.", f"""
<p>Last updated: {TODAY}</p>
<h2>What we collect</h2>
<p>The calculators run entirely in your browser. The values you type are saved in your browser's local storage so they're there next time. They are not sent to us, and you can clear them with the Reset button or your browser settings.</p>
<h2>Advertising and cookies</h2>
<p>This site may show ads served by Google. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this and other websites. Google's use of advertising cookies enables it and its partners to serve ads based on your visits to this site and other sites on the Internet.</p>
<p>You can opt out of personalised advertising in <a href="https://adssettings.google.com/" rel="nofollow">Google's Ads Settings</a>. You can learn more at <a href="https://policies.google.com/technologies/ads" rel="nofollow">how Google uses cookies in advertising</a>.</p>
<h2>Analytics</h2>
<p>We may use privacy-friendly analytics to count page views. These numbers are used only to decide which calculators to improve.</p>
<h2>Changes</h2>
<p>If this policy changes, the date above will change too.</p>
<h2>Contact</h2>
<p>See the <a href="/contact/">contact page</a>.</p>""")

    simple("terms/", "Terms of Use", f"Terms for using {SITE_NAME}.", f"""
<p>Last updated: {TODAY}</p>
<p>The calculators and articles on this site are provided free for general information. Results are estimates based on the formulas and typical values shown on each page. Check important results yourself, especially before selling products or relying on a part's dimensions or strength.</p>
<p>The site is provided as is, without warranties of any kind. We are not liable for any loss or damage that comes from using it.</p>
<p>You may link to any page. Please don't copy the calculators or text to another site without permission.</p>""")


def not_found():
    body = band("Page not found", "That page doesn't exist.") + \
        '<div class="wrap narrow"><p>Try the <a href="/calculators/">list of calculators</a>.</p></div>'
    # GitHub Pages serves 404.html at any path, so it keeps root links, under the site's folder if it has one.
    doc = page("404.html", f"Page not found – {SITE_NAME}", "Page not found.", body, 0, relative=PREVIEW)
    if not PREVIEW:
        site_path = urlparse(BASE_URL).path.rstrip("/")
        doc = re.sub(r'(href|src)="/(?!/)', rf'\1="{site_path}/', doc)
    (OUT / "404.html").write_text(doc, encoding="utf-8")


def sitemap(paths):
    urls = "".join(f"<url><loc>{BASE_URL}/{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in paths)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "static", OUT / "static",
                    ignore=lambda d, names: [n for n in names if n.startswith("theme-") and n != f"theme-{THEME}.css"])
    paths = [""]
    home()
    calculators_index()
    paths.append("calculators/")
    for c in C.CALCULATORS:
        paths.append(calc_page(c))
    materials()
    paths.append("materials/")
    legal()
    paths += ["about/", "contact/", "privacy/", "terms/"]
    not_found()
    sitemap(paths)
    if CNAME and not PREVIEW:
        (OUT / "CNAME").write_text(CNAME + "\n")
    (OUT / ".nojekyll").write_text("")
    print(f"Built {len(paths)} pages into {OUT.name}/")


if __name__ == "__main__":
    main()
