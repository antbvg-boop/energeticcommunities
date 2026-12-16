#!/usr/bin/env python3
"""Build the static site into public/.

Usage: python3 scripts/build.py              # version A, the live site, into public/
       python3 scripts/build.py --variant b  # version B (comparison), into dist-b/
       python3 scripts/build.py --variant c  # version C (strategy day), into dist-c/

Reads content/<slug>.html fragments (see scripts/import_content.py) and
templates/*.html, and writes public/<slug>.html. Standard library only.

A variant lives in variants/<name>/: variant.py (navigation and content
changes), templates/ and content/ (files that replace the shared ones),
extra.css (appended to the shared stylesheet) and main.js. Everything else is
shared with version A. A variant can set INHERITS = "<other variant>" to start
from that variant's templates, content, extra.css and main.js.
"""
import html
import importlib.util
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
TEMPLATES = os.path.join(ROOT, "templates")
OUT = os.path.join(ROOT, "public")

SITE_NAME = "Energetic Communities Association"

# Energetic Property Intelligence: a separate service linked from the Home Energy
# Tools page and some guides. Content files write {{EPI}}; change this when it
# moves to its own domain.
EPI_URL = "https://energetic-property-intelligence.antbvg.workers.dev"
TAGLINE = "Equity in Climate Action"

# (label, slug, children). Children may have their own children.
NAV = [
    ("About", "who-are-we", [
        ("Who Are We?", "who-are-we", []),
        ("Membership", "membership", []),
        ("Association Rules", "association-rules", []),
        ("Contact Us", "contact-us", []),
    ]),
    ("Energy Literacy", "energy-literacy", []),
    ("EmPowering Households", "empowering-households", [
        ("EmPowering Households", "empowering-households", []),
        ("Understanding Your Bill", "understanding-your-electricity-bill", [
            ("What Do Tariffs Mean?", "what-do-tariffs-mean", []),
            ("How to Choose a Tariff", "how-to-choose-a-tariff", []),
            ("Reading Your Meter", "reading-your-meter", []),
        ]),
        ("Get a Better Energy Deal", "getting-a-better-energy-deal", [
            ("Energy Concessions", "energy-concessions", []),
            ("No Interest Loan Scheme", "no-interest-loans", []),
        ]),
        ("Save Energy, Save Money", "save-energy-save-money", [
            ("How to Keep Cool", "how-to-keep-cool", []),
            ("Appliance Star Ratings", "appliance-star-ratings", []),
            ("Mould and Your Home", "mould-and-your-home", []),
        ]),
        ("Home Energy Tools", "home-energy-tools", []),
        ("Training Modules", "training-modules", []),
        ("How-to Videos", "how-to-videos", []),
        ("Downloads", "household-energy-downloads", []),
    ]),
    ("Livable Homes for All", "livable-homes-for-all", [
        ("Livable Homes for All", "livable-homes-for-all", []),
        ("Mandatory Energy Standards for Rentals", "mandatory-energy-standards-for-rentals", []),
        ("Solar for Rentals", "solar-for-rentals", [
            ("Principles for Solar for Rentals", "solar-for-rentals-principles", []),
        ]),
        ("Make Renting Fair in Queensland", "make-renting-fair-in-queensland", []),
    ]),
    ("Community Energy", "community-energy", [
        ("Community Energy", "community-energy", []),
        ("FoodConnect Shed", "foodconnect-shed", []),
        ("Key Organisations and Documents", "key-organisations-and-documents", []),
    ]),
    ("Consumer Research", "consumer-research", []),
    ("Take Action", "take-action", [
        ("Take Action", "take-action", []),
        ("It’s time for Rental Reforms", "its-time-for-rental-reforms", []),
        ("Feedback on the 10 Year Energy & Jobs Plan", "feedback-on-the-10-year-energy-jobs-plan", []),
        ("Sign Up to Updates", "get-updates", []),
        ("Sign ACOSS Declaration", "sign-acoss-declaration", []),
    ]),
]

# Page titles shown in the page header (fall back to the imported titles)
TITLE_OVERRIDES = {
    "contact-us": "Contact Us",
    "take-action": "Take Action",
    "get-updates": "Sign Up to Updates",
    "sign-acoss-declaration": "Sign the ACOSS Declaration",
    "key-organisations-and-documents": "Key Organisations and Documents",
    "feedback-on-the-10-year-energy-jobs-plan": "Feedback on the 10 Year Energy & Jobs Plan",
    "empowering-households": "EmPowering Households",
    "understanding-your-electricity-bill": "Understanding Your Electricity Bill",
    "what-do-tariffs-mean": "What Do Tariffs Mean?",
    "how-to-choose-a-tariff": "How to Choose a Tariff",
    "reading-your-meter": "Reading Your Meter",
    "getting-a-better-energy-deal": "How to Get a Better Energy Deal",
    "energy-concessions": "Are You Missing Out on Energy Concessions?",
    "no-interest-loans": "No Interest Loan Scheme (NILS)",
    "save-energy-save-money": "Save Energy, Save Money",
    "how-to-keep-cool": "How to Keep Cool Without Breaking the Bank",
    "appliance-star-ratings": "Appliance Star Ratings",
    "mould-and-your-home": "Mould and Your Home",
    "training-modules": "Energy Literacy Training Modules",
    "how-to-videos": "How-to Videos",
    "household-energy-downloads": "Downloads",
    "home-energy-tools": "Home Energy Tools",
}

# Short descriptions for <meta name="description">
DESCRIPTIONS = {
    "index": "Energetic Communities Association is a Queensland-wide community organisation working for fairer, affordable and sustainable energy for all.",
    "who-are-we": "Meet the team and management committee behind Energetic Communities Association.",
    "livable-homes-for-all": "Everybody deserves access to clean, affordable energy and healthy, climate-resilient homes, whether they rent or own.",
    "community-energy": "Community energy in all its forms: community ownership, donation models, community grids and community batteries.",
    "foodconnect-shed": "Community-financed solar and batteries powering the Food Connect Shed in Brisbane.",
    "empowering-households": "Free guides to help Queensland households understand power bills, get a better energy deal, access concessions and save energy at home.",
    "understanding-your-electricity-bill": "A step-by-step guide to every part of a Queensland electricity bill, with downloadable bill explainers.",
    "what-do-tariffs-mean": "Flat, time-of-use, demand and controlled load electricity tariffs explained.",
    "how-to-choose-a-tariff": "Three questions to help you choose the electricity tariff that suits your household.",
    "reading-your-meter": "How to find and read a smart, digital or wheel electricity meter, and what to do with the reading.",
    "getting-a-better-energy-deal": "Three steps to check you are on a good electricity deal, plus tips for switching safely.",
    "energy-concessions": "Up to 40% of concession cardholders miss out on energy bill support. Check what you are entitled to.",
    "no-interest-loans": "No-interest loans for essential items like fridges, washing machines and air conditioners.",
    "save-energy-save-money": "Simple everyday tips to cut your energy and water bills.",
    "how-to-keep-cool": "Shade, air flow and smarter air conditioning to keep cool in a Queensland summer.",
    "appliance-star-ratings": "How to read energy and water star rating labels and estimate appliance running costs.",
    "mould-and-your-home": "Mould science, prevention tips and the links between mould, housing and energy.",
    "training-modules": "Free energy literacy training modules with slides and notes for community workers and trainers.",
    "how-to-videos": "Short videos on reading your meter, draught-proofing and simple home energy efficiency jobs.",
    "household-energy-downloads": "Free guides, flyers and training notes on energy bills, tariffs, concessions and saving energy.",
    "home-energy-tools": "Free online tools to check a home, decode your power bill and work out which upgrades are worth it, from Energetic Property Intelligence.",
    "take-action": "Ways you can support fairer, affordable and sustainable energy in Queensland.",
}

# Extra content appended to a page after the imported fragment
EXTRA = {
    "get-updates": """
<div class="signup-box">
<h3>Get in touch to join the list</h3>
<p>Email us and we’ll add you to our e-news updates, sent when we have big news to share.</p>
<p><a class="btn btn-green" href="mailto:core@energeticcommunities.org.au?subject=Sign%20me%20up%20to%20updates">Email us to sign up <span class="arrow">→</span></a></p>
</div>""",
}


def esc(s):
    return html.escape(s, quote=True)


def href(slug):
    return "index.html" if slug == "index" else f"{slug}.html"


def contains(item, slug):
    label, s, kids = item
    return s == slug or any(contains(k, slug) for k in kids)


SUB_TOGGLES = False  # variants can add a show/hide button to each menu group


def render_nav(current):
    out = ['<ul>']
    for n, item in enumerate(NAV):
        label, slug, kids = item
        active = ' class="active"' if contains(item, current) else ""
        if kids and SUB_TOGGLES:
            out.append(f'<li class="has-sub{" active" if active else ""}">'
                       f'<a href="{href(slug)}">{esc(label)}</a>'
                       f'<button class="sub-toggle" type="button" aria-expanded="false" '
                       f'aria-controls="sub-{n}"><span class="visually-hidden">{esc(label)} pages</span></button>'
                       f'<ul class="sub" id="sub-{n}">')
        elif kids:
            out.append(f'<li class="has-sub{" active" if active else ""}">'
                       f'<a href="{href(slug)}" aria-haspopup="true">{esc(label)}</a><ul class="sub">')
        if kids:
            for kl, ks, kk in kids:
                cur = ' aria-current="page"' if ks == current else ""
                out.append(f'<li><a href="{href(ks)}"{cur}>{esc(kl)}</a></li>')
                for gl, gs, _ in kk:
                    cur = ' aria-current="page"' if gs == current else ""
                    out.append(f'<li class="sub-2"><a href="{href(gs)}"{cur}>{esc(gl)}</a></li>')
            out.append("</ul></li>")
        else:
            cur = ' aria-current="page"' if slug == current else ""
            out.append(f'<li{active}><a href="{href(slug)}"{cur}>{esc(label)}</a></li>')
    out.append("</ul>")
    out.append('<div class="mobile-cta"><a class="btn btn-yellow" href="membership.html">Become a member</a>'
               '<a class="btn btn-outline" href="take-action.html">Take action</a></div>')
    return "\n".join(out)


def section_of(slug):
    """Return (section label, section slug, flat list of (label, slug)) for a page."""
    for item in NAV:
        label, s, kids = item
        if kids and contains(item, slug):
            flat = []
            for kl, ks, kk in kids:
                flat.append((kl, ks))
                flat.extend((gl, gs) for gl, gs, _ in kk)
            return label, s, flat
        if s == slug:
            return label, s, []
    return None, None, []


def render_aside(slug):
    label, sslug, flat = section_of(slug)
    if not flat:
        return ""
    links = "\n".join(
        f'<li><a href="{href(s)}"{" aria-current=\"page\"" if s == slug else ""}>{esc(l)}</a></li>'
        for l, s in flat)
    return f"""<aside class="page-aside"><div class="aside-box">
<h2>In this section</h2>
<ul>{links}</ul>
<a class="btn btn-green" href="take-action.html">Take action <span class="arrow">→</span></a>
<p class="aside-note">Membership is $20 a year ($10 concession). <a href="membership.html">Join us</a>.</p>
</div></aside>"""


def render_crumbs(slug, title):
    label, sslug, _ = section_of(slug)
    parts = ['<a href="index.html">Home</a>']
    if label and sslug != slug:
        parts.append(f'<a href="{href(sslug)}">{esc(label)}</a>')
    parts.append(esc(title))
    return "<span>/</span>".join(parts)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{{" + k + "}}", v)
    return tpl


VARIANT = None   # the loaded variants/<name>/variant.py module, if any
VDIR = None
VDIRS = []       # the variant's folder, then the folder of any variant it inherits from


def src(kind, name):
    """Path of a template or content file, preferring the variant's copy."""
    for d in VDIRS:
        p = os.path.join(d, kind, name)
        if os.path.exists(p):
            return p
    return os.path.join(TEMPLATES if kind == "templates" else CONTENT, name)


def load_variant(name):
    global VARIANT, VDIR, OUT, NAV, SUB_TOGGLES
    VDIR = os.path.join(ROOT, "variants", name)
    spec = importlib.util.spec_from_file_location("variant_" + name, os.path.join(VDIR, "variant.py"))
    VARIANT = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(VARIANT)
    VDIRS[:] = [VDIR]
    parent = getattr(VARIANT, "INHERITS", None)
    if parent:
        VDIRS.append(os.path.join(ROOT, "variants", parent))
    OUT = os.path.join(ROOT, f"dist-{name}")
    NAV = VARIANT.NAV
    SUB_TOGGLES = True
    TITLE_OVERRIDES.update(getattr(VARIANT, "TITLE_OVERRIDES", {}))
    DESCRIPTIONS.update(getattr(VARIANT, "DESCRIPTIONS", {}))
    # Static files (images, PDFs, fonts) are shared with version A
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "public"), OUT,
                    ignore=lambda d, fs: [f for f in fs if f.endswith(".html") and d == os.path.join(ROOT, "public")])
    css = read(os.path.join(OUT, "assets", "css", "site.css"))
    for old, new in getattr(VARIANT, "CSS_REPLACE", []):
        css = css.replace(old, new)
    for d in reversed(VDIRS):
        if os.path.exists(os.path.join(d, "extra.css")):
            css += "\n" + read(os.path.join(d, "extra.css"))
    with open(os.path.join(OUT, "assets", "css", "site.css"), "w", encoding="utf-8") as f:
        f.write(css)
    js = next(os.path.join(d, "main.js") for d in VDIRS if os.path.exists(os.path.join(d, "main.js")))
    shutil.copy(js, os.path.join(OUT, "assets", "js", "main.js"))


def transform(slug, text):
    if not VARIANT:
        return text
    text = getattr(VARIANT, "PREPEND", {}).get(slug, "") + text + getattr(VARIANT, "APPEND", {}).get(slug, "")
    for where, pattern, repl in getattr(VARIANT, "TRANSFORMS", []):
        if where == "*" or where == slug:
            text, n = re.subn(pattern, repl, text)
            if not n and where != "*":
                sys.exit(f"variant transform matched nothing on {slug}: {pattern}")
    return text


def main():
    if "--variant" in sys.argv:
        load_variant(sys.argv[sys.argv.index("--variant") + 1])
    base = read(src("templates", "base.html"))
    page_tpl = read(src("templates", "page.html"))
    home = transform("index", read(src("templates", "home.html"))).replace("{{EPI}}", EPI_URL)
    titles = json.loads(read(os.path.join(CONTENT, "_titles.json")))

    def write(slug, title, body):
        doc_title = SITE_NAME + " – " + TAGLINE if slug == "index" else f"{title} – {SITE_NAME}"
        out = fill(base, title=esc(doc_title), description=esc(DESCRIPTIONS.get(slug, DESCRIPTIONS["index"])),
                   nav=render_nav(slug), body=body)
        if slug == "404":  # served at any depth, so use root-relative URLs
            out = re.sub(r'(href|src)="(?![a-z]+:|/|#)', r'\1="/', out)
        with open(os.path.join(OUT, href(slug)), "w", encoding="utf-8") as f:
            f.write(out)
        print("wrote", os.path.relpath(os.path.join(OUT, href(slug)), ROOT))

    write("index", "Home", home)
    write("404", "Page not found", fill(
        page_tpl, title="Page not found", crumbs='<a href="/">Home</a><span>/</span>404',
        content='<p>Sorry, we couldn’t find that page. It may have moved when the site was rebuilt.</p>'
                '<p><a class="btn btn-green" href="/">Go to the home page <span class="arrow">→</span></a></p>',
        aside="", layout_class=" no-aside"))
    names = set(os.listdir(CONTENT))
    for d in VDIRS:
        if os.path.isdir(os.path.join(d, "content")):
            names |= set(os.listdir(os.path.join(d, "content")))
    for fn in sorted(names):
        if not fn.endswith(".html") or fn == "index.html":
            continue
        slug = fn[:-5]
        title = TITLE_OVERRIDES.get(slug, titles.get(slug, {}).get("title", slug))
        aside = render_aside(slug)
        body = fill(page_tpl, title=esc(title), crumbs=render_crumbs(slug, title),
                    content=transform(slug, read(src("content", fn)) + EXTRA.get(slug, "")).replace("{{EPI}}", EPI_URL),
                    aside=aside, layout_class="" if aside else " no-aside")
        write(slug, title, body)


if __name__ == "__main__":
    main()
