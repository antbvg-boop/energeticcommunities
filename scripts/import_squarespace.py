#!/usr/bin/env python3
"""One-off importer for the EmPowering Renters Squarespace site.

Usage: python3 -I scripts/import_squarespace.py <saved-pages-dir> <out-dir>

<saved-pages-dir> holds pages saved from the Squarespace site (one .html per
page, named after the path with "/" replaced by "__"). For each page this
writes <out-dir>/<name>.html: a plain content fragment (headings, text,
lists, images, buttons, video and slide embeds) with Squarespace markup
removed. Images are downloaded into public/assets/img/eh/. The fragments are
then edited by hand into content/.
"""
import hashlib
import os
import re
import sys
import urllib.request

from bs4 import BeautifulSoup, NavigableString

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "public", "assets", "img", "eh")
KEEP_ATTRS = {"a": ["href"], "img": ["src", "alt"], "iframe": ["src", "title"]}
ALLOWED = {"h1", "h2", "h3", "h4", "p", "ul", "ol", "li", "a", "strong", "em",
           "br", "blockquote", "img", "iframe", "figure", "figcaption", "hr", "table",
           "thead", "tbody", "tr", "th", "td"}


def fetch_image(url):
    url = url.split("?")[0]
    if url.startswith("//"):
        url = "https:" + url
    base = os.path.basename(url)
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", urllib.request.unquote(base)) or "image"
    name, ext = os.path.splitext(base)
    if ext.lower() not in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
        ext = ".jpg"
    fn = f"{name[:50]}-{hashlib.sha1(url.encode()).hexdigest()[:6]}{ext.lower()}"
    path = os.path.join(IMG_DIR, fn)
    if not os.path.exists(path):
        for u in (url + "?format=1000w", url):
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
                break
            except Exception as e:  # noqa: BLE001
                print("  image failed:", u, e, file=sys.stderr)
        else:
            return None
        with open(path, "wb") as f:
            f.write(data)
    return "assets/img/eh/" + fn


def clean(node):
    """Strip Squarespace attributes and unknown wrapper tags in place."""
    for el in list(node.find_all(True)):
        if el.name in ("script", "style", "noscript", "svg", "button"):
            el.decompose()
            continue
        if el.name not in ALLOWED:
            el.unwrap()
            continue
        keep = KEEP_ATTRS.get(el.name, [])
        el.attrs = {k: v for k, v in el.attrs.items() if k in keep}
    return node


def block_html(block, soup):
    cls = block.get("class", [])
    if "sqs-block-html" in cls or "sqs-block-markdown" in cls:
        inner = block.select_one(".sqs-html-content") or block
        return str(clean(inner)).replace('<div class="sqs-html-content">', "")
    if "sqs-block-image" in cls:
        img = block.find("img")
        if not img:
            return ""
        src = img.get("data-src") or img.get("src") or ""
        if "squarespace-cdn" not in src and "static1.squarespace" not in src:
            return ""
        alt = img.get("alt", "")
        if re.search(r"\.(png|jpe?g|webp)$", alt, re.I) or alt.lower().startswith("img_"):
            alt = ""
        cap = block.select_one("figcaption, .image-caption")
        link = block.find("a", href=True)
        local = fetch_image(src)
        if not local:
            return ""
        tag = f'<img src="{local}" alt="{alt}">'
        if link and not link["href"].startswith("#"):
            tag = f'<a href="{link["href"]}">{tag}</a>'
        if cap and cap.get_text(strip=True):
            return f"<figure>{tag}<figcaption>{cap.get_text(' ', strip=True)}</figcaption></figure>"
        return f"<p>{tag}</p>"
    if "sqs-block-button" in cls:
        a = block.find("a", href=True)
        if a:
            return f'<p class="btn-row"><a class="btn btn-green" href="{a["href"]}">{a.get_text(" ", strip=True)}</a></p>'
        return ""
    if "sqs-block-video" in cls or "sqs-block-embed" in cls:
        raw = str(block)
        m = re.search(r"youtube\.com/embed/([A-Za-z0-9_-]{6,})", raw)
        if m:
            return f'<p class="video" data-youtube="{m.group(1)}"></p>'
        m = re.search(r"canva\.com%2Fdesign%2F([A-Za-z0-9_-]+)%2F([A-Za-z0-9_-]+)", raw)
        if m:
            return f'<p class="slides" data-canva="https://www.canva.com/design/{m.group(1)}/{m.group(2)}/view"></p>'
        return ""
    if "sqs-block-quote" in cls:
        return f"<blockquote>{clean(block).get_text(' ', strip=True)}</blockquote>"
    if "sqs-block-horizontalrule" in cls:
        return "<hr>"
    return ""


def page_fragment(path):
    soup = BeautifulSoup(open(path, encoding="utf-8", errors="ignore"), "html.parser")
    root = soup.select_one("article .blog-item-content") or soup.find("main") or soup.body
    out = []
    for block in root.select(".sqs-block"):
        if block.find_parent(class_="sqs-block") is not None:
            continue
        h = block_html(block, soup)
        if h and BeautifulSoup(h, "html.parser").get_text(strip=True) or "<img" in h or "data-" in h:
            out.append(h)
    # The blog-post title lives outside the content blocks
    title_el = soup.select_one("article .blog-item-title h1, article h1.entry-title")
    title = title_el.get_text(" ", strip=True) if title_el else (soup.title.get_text(strip=True).split(" — ")[0] if soup.title else "")
    return title, "\n".join(out)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    os.makedirs(IMG_DIR, exist_ok=True)
    for fn in sorted(os.listdir(src)):
        if not fn.endswith(".html"):
            continue
        title, frag = page_fragment(os.path.join(src, fn))
        frag = re.sub(r"&nbsp;|\xa0", " ", frag)
        with open(os.path.join(dst, fn), "w", encoding="utf-8") as f:
            f.write(f"<!-- title: {title} -->\n{frag}\n")
        print(f"{fn}: {title} ({len(frag)} chars)")


if __name__ == "__main__":
    main()
