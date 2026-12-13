#!/usr/bin/env python3
"""Build the static site into public/.

Usage: python3 scripts/build.py

Reads content/<slug>.html fragments (see scripts/import_content.py) and
templates/*.html, and writes public/<slug>.html. Standard library only.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
TEMPLATES = os.path.join(ROOT, "templates")
OUT = os.path.join(ROOT, "public")

SITE_NAME = "Energetic Communities Association"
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
        ("Take Action!", "take-action", []),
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
}

# Short descriptions for <meta name="description">
DESCRIPTIONS = {
    "index": "Energetic Communities Association is a Queensland-wide community organisation working for fairer, affordable and sustainable energy for all.",
    "who-are-we": "Meet the team and management committee behind Energetic Communities Association.",
    "livable-homes-for-all": "Everybody deserves access to clean, affordable energy and healthy, climate-resilient homes, whether they rent or own.",
    "community-energy": "Community energy in all its forms: community ownership, donation models, community grids and community batteries.",
    "foodconnect-shed": "Community-financed solar and batteries powering the Food Connect Shed in Brisbane.",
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
    "contact-us": """
<p>Email: <a href="mailto:core@energeticcommunities.org.au">core@energeticcommunities.org.au</a></p>""",
}


def esc(s):
    return html.escape(s, quote=True)


def href(slug):
    return "index.html" if slug == "index" else f"{slug}.html"


def contains(item, slug):
    label, s, kids = item
    return s == slug or any(contains(k, slug) for k in kids)


def render_nav(current):
    out = ['<ul>']
    for item in NAV:
        label, slug, kids = item
        active = ' class="active"' if contains(item, current) else ""
        if kids:
            out.append(f'<li class="has-sub{" active" if active else ""}">'
                       f'<a href="{href(slug)}" aria-haspopup="true">{esc(label)}</a><ul class="sub">')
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


def main():
    base = read(os.path.join(TEMPLATES, "base.html"))
    page_tpl = read(os.path.join(TEMPLATES, "page.html"))
    home = read(os.path.join(TEMPLATES, "home.html"))
    titles = json.loads(read(os.path.join(CONTENT, "_titles.json")))

    def write(slug, title, body):
        doc_title = SITE_NAME + " – " + TAGLINE if slug == "index" else f"{title} – {SITE_NAME}"
        out = fill(base, title=esc(doc_title), description=esc(DESCRIPTIONS.get(slug, DESCRIPTIONS["index"])),
                   nav=render_nav(slug), body=body)
        if slug == "404":  # served at any depth, so use root-relative URLs
            out = re.sub(r'(href|src)="(?![a-z]+:|/|#)', r'\1="/', out)
        with open(os.path.join(OUT, href(slug)), "w", encoding="utf-8") as f:
            f.write(out)
        print("wrote", href(slug))

    write("index", "Home", home)
    write("404", "Page not found", fill(
        page_tpl, title="Page not found", crumbs='<a href="/">Home</a><span>/</span>404',
        content='<p>Sorry, we couldn’t find that page. It may have moved when the site was rebuilt.</p>'
                '<p><a class="btn btn-green" href="/">Go to the home page <span class="arrow">→</span></a></p>',
        aside="", layout_class=" no-aside"))
    for fn in sorted(os.listdir(CONTENT)):
        if not fn.endswith(".html") or fn == "index.html":
            continue
        slug = fn[:-5]
        title = TITLE_OVERRIDES.get(slug, titles.get(slug, {}).get("title", slug))
        aside = render_aside(slug)
        body = fill(page_tpl, title=esc(title), crumbs=render_crumbs(slug, title),
                    content=read(os.path.join(CONTENT, fn)) + EXTRA.get(slug, ""),
                    aside=aside, layout_class="" if aside else " no-aside")
        write(slug, title, body)


if __name__ == "__main__":
    main()
