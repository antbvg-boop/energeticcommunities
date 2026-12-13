#!/usr/bin/env python3
"""Import page content from the existing Energetic Communities WordPress site.

Usage:
    python3 scripts/import_content.py <dir-of-downloaded-html>

<dir> must contain one saved HTML file per page, named <slug>.html, plus
home.html for the front page. The script pulls the `.entry-content` block out
of each page, strips the WordPress inline styling (colours, fonts, empty
spans) so the new theme controls the look, rewrites internal links to the
local pages, downloads images into public/assets/img/, and writes clean
fragments to content/<slug>.html. Run scripts/build.py afterwards.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request

from bs4 import BeautifulSoup, Comment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
IMG_DIR = os.path.join(ROOT, "public", "assets", "img")
SITE_HOSTS = {"www.energeticcommunities.org.au", "energeticcommunities.org.au",
              "www.energeticcommunities.com.au", "energeticcommunities.com.au"}

# Old WordPress paths -> local slugs
PATH_MAP = {
    "": "index",
    "association-rules": "association-rules",
    "who-are-we": "who-are-we",
    "contact-us": "contact-us",
    "membership": "membership",
    "energy-literacy": "energy-literacy",
    "livable-homes-for-all": "livable-homes-for-all",
    "mandatory-energy-efficiency-minimum-standards-for-renters": "mandatory-energy-standards-for-rentals",
    "solar-for-rentals": "solar-for-rentals",
    "solar-for-rentals-principles": "solar-for-rentals-principles",
    "make-renting-fair-in-queensland": "make-renting-fair-in-queensland",
    "community-energy": "community-energy",
    "foodconnect-shed": "foodconnect-shed",
    "key-core-links-and-documents": "key-organisations-and-documents",
    "consumer-research": "consumer-research",
    "take-action": "take-action",
    "take-action/its-time-for-rental-reforms": "its-time-for-rental-reforms",
    "take-action/feedback-on-the-10-year-energy-jobs-plan": "feedback-on-the-10-year-energy-jobs-plan",
    "join-enews/action-stations": "get-updates",
    "signacossdeclaration": "sign-acoss-declaration",
    "privacy-policy": "privacy-policy",
}
# Saved-file name -> local slug
FILE_MAP = {
    "home": "index",
    "mandatory-energy-efficiency-minimum-standards-for-renters": "mandatory-energy-standards-for-rentals",
    "key-core-links-and-documents": "key-organisations-and-documents",
    "action-stations": "get-updates",
    "signacossdeclaration": "sign-acoss-declaration",
}

KEEP_CLASSES = {"alignleft", "alignright", "aligncenter", "wp-caption", "wp-caption-text"}
DROP_ATTRS = {"style", "srcset", "sizes", "decoding", "loading", "id", "aria-describedby",
              "data-toggle", "data-hover", "data-delay", "data-submenu", "data-depth"}


def local_link(href):
    """Return a local page href for a link to the old site, else None."""
    u = urllib.parse.urlparse(href)
    if u.netloc and u.netloc not in SITE_HOSTS:
        return None
    if "/wp-content/" in u.path:
        return None
    path = u.path.strip("/")
    if path in PATH_MAP:
        slug = PATH_MAP[path]
        return ("index.html" if slug == "index" else f"{slug}.html") + (f"#{u.fragment}" if u.fragment else "")
    return None


def download(src):
    """Download an image from the old site into the assets folder."""
    u = urllib.parse.urlparse(src)
    if u.netloc and u.netloc not in SITE_HOSTS:
        return src
    url = urllib.parse.urlunparse(("https", "www.energeticcommunities.org.au", u.path, "", "", ""))
    name = re.sub(r"[^A-Za-z0-9._-]", "-", os.path.basename(u.path))
    dest = os.path.join(IMG_DIR, name)
    if not os.path.exists(dest):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
                f.write(r.read())
        except Exception as e:  # keep the remote URL if it cannot be fetched
            print("  ! image failed", url, e)
            return url
    return f"assets/img/{name}"


def clean(node):
    for c in node.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for t in node.find_all(["script", "style", "noscript", "form", "iframe"]):
        # keep embedded video iframes, drop everything else
        if t.name == "iframe" and "youtube" in (t.get("src") or ""):
            t.attrs = {"src": t["src"], "title": t.get("title", "Video"), "allowfullscreen": ""}
            continue
        t.decompose()
    for t in node.find_all(True):
        align = None
        style = t.get("style", "")
        m = re.search(r"text-align:\s*(center|right)", style)
        if m:
            align = m.group(1)
        for a in list(t.attrs):
            if a in DROP_ATTRS or a.startswith("data-"):
                del t[a]
        if "class" in t.attrs:
            keep = [c for c in t["class"] if c in KEEP_CLASSES]
            if keep:
                t["class"] = keep
            else:
                del t["class"]
        if align and t.name in ("p", "h1", "h2", "h3", "h4", "h5", "h6"):
            t["class"] = t.get("class", []) + [f"text-{align}"]
        if t.name == "a" and t.get("href"):
            loc = local_link(t["href"])
            if loc:
                t["href"] = loc
                for a in ("target", "rel"):
                    t.attrs.pop(a, None)
            elif "/wp-content/uploads/" in t["href"] and not t["href"].lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
                # documents stay on the original host
                t["href"] = t["href"].replace("http://", "https://")
            if t.get("rel"):
                t["rel"] = "noopener"
        if t.name == "img" and t.get("src"):
            t["src"] = download(t["src"])
            t["loading"] = "lazy"
            if "alt" not in t.attrs:
                t["alt"] = ""
            for a in ("width", "height"):
                if t.get(a) and not str(t[a]).isdigit():
                    del t[a]
    # unwrap presentational wrappers
    for t in node.find_all(["span", "font", "center"]):
        t.unwrap()
    # drop the "Email your MP" banner images that duplicate the button below them
    # and remove empty block elements
    changed = True
    while changed:
        changed = False
        for t in node.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6", "strong", "em", "b", "i", "div", "li", "a"]):
            if t.name == "a" and t.find("img"):
                continue
            if not t.get_text(strip=True).replace("\xa0", "") and not t.find(["img", "iframe", "br", "hr", "table"]):
                t.decompose()
                changed = True
    # merge redundant nested emphasis
    for t in node.find_all(["strong", "b"]):
        if t.parent and t.parent.name in ("strong", "b") and len(t.parent.contents) == 1:
            t.parent.unwrap()
    return node


def main(src_dir):
    os.makedirs(CONTENT, exist_ok=True)
    os.makedirs(IMG_DIR, exist_ok=True)
    index = {}
    for fn in sorted(os.listdir(src_dir)):
        if not fn.endswith(".html"):
            continue
        base = fn[:-5]
        slug = FILE_MAP.get(base, base)
        soup = BeautifulSoup(open(os.path.join(src_dir, fn), encoding="utf-8").read(), "html.parser")
        title = soup.title.get_text().split("–")[0].strip() if soup.title else slug
        body = soup.select_one(".entry-content")
        if body is None:
            print("no content in", fn)
            continue
        clean(body)
        html = body.decode_contents().strip()
        html = re.sub(r"\n\s*\n+", "\n", html)
        with open(os.path.join(CONTENT, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(html + "\n")
        index[slug] = {"title": "Home" if slug == "index" else title}
        print(f"{fn} -> content/{slug}.html ({len(html)} chars)")
    with open(os.path.join(CONTENT, "_titles.json"), "w") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
