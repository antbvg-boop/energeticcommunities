#!/usr/bin/env python3
"""One-off tidy of the imported page content in content/*.html.

- Replaces "picture of a button" images with real, styled link buttons.
- Unwraps links that only pointed to full-size images on the old WordPress site.
- Fills in or corrects image alt text; marks decorative images with alt="".
- Turns social-icon image links into text links.
- Normalises heading levels so every page goes h2 > h3 > h4 without skips.
- Removes leftover WordPress markup (empty headings/figures, stray attributes).

Safe to re-run: every step is idempotent.
"""
import glob
import os
import re

from bs4 import BeautifulSoup, NavigableString

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Image file -> button label. Links to PDFs get "(PDF)" appended.
BUTTON_IMAGES = {
    "Association-Rules-300x83.png": "Read our Association Rules",
    "Email-your-MP-300x55.png": "Email your MP",
    "Tell-the-government-300x24.png": "Email your MP",
    "Policy-Brief-300x84.png": "Read our policy brief",
    "Stage-2-1-300x87.png": "Read our Stage 2 rental reform submission",
    "Sign-the-delcaration-300x83.png": "Sign the declaration",
    "Renter-Survey-300x51.png": "Take our renter survey",
}

SOCIAL_IMAGES = {"X.png": "X", "02_facebook.png": "Facebook", "insta.jpg": "Instagram",
                 "threads-icon.png": "Threads"}

# Image file -> alt text ("" = decorative; the surrounding text says it all)
ALT = {
    "CommunityResilience_LR.jpg": "Luke Reade speaking at the Yeronga Community Resilience Forum",
    "audrey_headshot-260x300.jpg": "Audrey Cetois",
    "20-e1729224438306-253x300.jpeg": "Nina Collins",
    "antbio3-235x300.jpg": "Anthony Broese van Groenou",
    "clare.png": "Clare Silcock",
    "headshot_ud-225x300.jpg": "Deanna Borland-Sentinella",
    "Rob-Farago-200x300.jpg": "Rob Farago",
    "unnamed-300x300.jpg": "Annie McCabe",
    "IMG_3303-300x169.jpg": "Solar panels on the roof of the Food Connect Shed",
    "IMG_1546-300x225.jpg": "Battery inverters and batteries installed at the Food Connect Shed",
    "img_7550-300x200.jpg": "Community members in front of a community-owned solar array",
    "CORE-How-it-works-1024x620.png": "Diagram of the Energetic Communities model: community investors fund a special purpose vehicle, which installs solar on a host site and sells it power through a power purchase agreement",
    "Energy-Hierarchy.jpg": "The Energy Hierarchy: 1 energy conservation, 2 energy efficiency, 3 renewable energy, 4 low-carbon technology, 5 conventional energy as a last resort",
    "ERlogolandscape.png": "EmPowering Renters",
    "Charge-Up-QCOSS-proj-heading.png": "Charge-Up: a QCOSS energy literacy project for low-income households",
    "EC-logo5-300x155.png": "",
    "patrick-perkins-3wylDrjxH-E-unsplash-300x223.jpg": "A bright, comfortable living room with plants",
    "78840350_645042972910241_6424306485290860544_n-300x225.jpg": "Make Renting Fair Queensland supporters",
    "Healthy_Homes_for_Renters_Logo_smaller-300x119.png": "Healthy Homes for Renters",
    "MRFQ-generic-graphics-01-1-300x130.png": "Make Renting Fair Queensland",
    "Deaths-from-Natural-Hazzards-300x272.png": "Chart of deaths from natural hazards in Australia, 1900 to 2011: extreme heat has caused more deaths than any other natural hazard",
    "vivint-solar-9CalgkSRZb8-unsplash-200x300.jpg": "A brick home with rooftop solar panels",
    "SFR2-1-e1744002281836.png": "Sign on a rental property fence: Renters want solar savings, from Renew",
    "How-TO-Guide-2017-212x300.png": "Cover of the Small-Scale Community Solar Guide",
    "NCES-1-210x300.jpg": "Cover of the National Community Energy Strategy",
    "CPA-logo.png": "Community Power Agency",
    "C4CE-Logo.png": "Coalition for Community Energy",
    "image-300x160.jpg": "A child rugged up in front of a heater",
    "wind-farm-Raglan-NZ2-300x115.png": "Raglan wind farm, New Zealand",
    "energy-efficient-g2e897677b_1280-300x200.jpg": "A tradesperson installing ceiling insulation",
    "andrii-leonov-MnEgQdlA0Uo-unsplash-225x300.jpg": "A social housing apartment building",
}

OLD_HOSTS = re.compile(r"^https?://(www\.)?energeticcommunities\.(org|com)\.au", re.I)
IMAGE_EXT = re.compile(r"\.(png|jpe?g|gif|webp)$", re.I)


def fname(img):
    return img.get("src", "").split("/")[-1]


def make_button(soup, href, label, secondary=False):
    if href.lower().endswith(".pdf") and "(PDF)" not in label:
        label += " (PDF)"
    p = soup.new_tag("p", attrs={"class": "btn-row"})
    a = soup.new_tag("a", attrs={"class": "btn btn-outline-dark" if secondary else "btn btn-green", "href": href})
    if href.startswith("http"):
        a["target"] = "_blank"
        a["rel"] = "noopener"
    a.append(label + " ")
    arrow = soup.new_tag("span", attrs={"class": "arrow", "aria-hidden": "true"})
    arrow.string = "→"
    a.append(arrow)
    p.append(a)
    return p


def block_of(node):
    """The nearest block-level ancestor that sits directly in the content."""
    while node.parent is not None and node.parent.name not in (None, "[document]"):
        node = node.parent
    return node


def is_empty(tag):
    return not tag.get_text(strip=True).replace("\xa0", "") and not tag.find(["img", "iframe", "hr", "table", "a"])


def convert_buttons(soup):
    for img in list(soup.find_all("img")):
        label = BUTTON_IMAGES.get(fname(img))
        if not label:
            continue
        a = img.find_parent("a")
        if a is None:
            img.decompose()
            continue
        btn = make_button(soup, a["href"], label)
        top = block_of(a)
        # A wrapper that holds nothing but this link is replaced; otherwise
        # the button goes straight after the block that held the image link.
        a.extract()
        if is_empty(top):
            top.replace_with(btn)
        else:
            top.insert_after(btn)


def convert_social(soup):
    for img in list(soup.find_all("img")):
        name = SOCIAL_IMAGES.get(fname(img))
        a = img.find_parent("a") if name else None
        if not a:
            continue
        a.clear()
        a.string = name
        a.insert_after(NavigableString(" "))


def unwrap_image_links(soup):
    for a in list(soup.find_all("a")):
        href = a.get("href", "")
        if OLD_HOSTS.match(href) and IMAGE_EXT.search(href):
            a.unwrap()


def fix_images(soup):
    for img in list(soup.find_all("img")):
        src = img.get("src", "")
        # broken (never imported) or 1x1 tracking-size images
        if src.startswith("http") or img.get("height") == "1" or img.get("width") == "1":
            img.decompose()
            continue
        name = fname(img)
        if name in ALT:
            img["alt"] = ALT[name]
        for attr in ("title", "fetchpriority"):
            img.attrs.pop(attr, None)
        img["loading"] = "lazy"


def tidy(soup):
    for t in soup.find_all(attrs={"aria-level": True}):
        del t["aria-level"]
    for a in soup.find_all("a", href=True):
        a["href"] = re.sub(r"^https?://(www\.)?twitter\.com/", "https://x.com/", a["href"])
        a["href"] = re.sub(r"^http://(www\.)?energeticcommunities\.org\.au", "https://www.energeticcommunities.org.au", a["href"])
    # headings: move images out, drop <br> and bold wrappers, remove empties
    for h in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
        for img in h.find_all("img"):
            h.insert_after(img.extract())
        for br in h.find_all("br"):
            br.replace_with(" ")
        for b in h.find_all(["strong", "b"]):
            b.unwrap()
        text = re.sub(r"\s+", " ", h.get_text()).strip()
        if not text:
            h.decompose()
            continue
        # collapse whitespace in plain-text headings
        if not h.find(True):
            h.string = text.rstrip(":").strip()
    for t in soup.find_all(["figure", "div", "p", "a", "strong", "em", "b", "i"]):
        if t.parent is not None and is_empty(t) and not t.find("br"):
            t.decompose()


INLINE = ("strong", "b", "em", "i")


def only_inline_text(p):
    """Text of a paragraph that holds nothing but bold/italic text, else None."""
    kids = [c for c in p.contents if not (isinstance(c, NavigableString) and not c.strip()) and getattr(c, "name", None) != "br"]
    if len(kids) != 1 or getattr(kids[0], "name", None) not in INLINE:
        return None
    if kids[0].find(lambda t: t.name not in INLINE + ("br",)):
        return None
    return re.sub(r"\s+", " ", p.get_text()).strip()


def structure(soup):
    # the old site footer that was pasted at the bottom of many pages
    for p in soup.find_all("p"):
        a = p.find("a", href="privacy-policy.html")
        if a and "Get Updates" in p.get_text():
            prev = p.find_previous_sibling()
            if prev is not None and prev.name == "hr":
                prev.decompose()
            p.decompose()
    # plain <div> wrappers around whole sections
    for d in soup.find_all("div"):
        if not d.get("class"):
            d.unwrap()
    # <li><p>text</p></li> -> <li>text</li>
    for li in soup.find_all("li"):
        ps = li.find_all("p", recursive=False)
        if len(ps) == 1 and len([c for c in li.contents if getattr(c, "name", None) or str(c).strip()]) == 1:
            ps[0].unwrap()
    # bold/italic-only short paragraphs are headings in disguise
    for p in soup.find_all("p"):
        if p.find_parent(["li", "blockquote", "figure"]) or "lead" in (p.get("class") or []):
            continue
        text = only_inline_text(p)
        if text and len(text) <= 70 and not text.endswith((".", "?")) or (text and text.endswith(":") and len(text) <= 90):
            p.name = "h3"
            p.attrs = {}
            p.string = text.rstrip(":").strip()
    # leading/trailing <br> inside blocks and inline wrappers
    for t in soup.find_all(["p", "li", "strong", "b", "em", "i", "h2", "h3", "h4"]):
        for end in (0, -1):
            while t.contents:
                c = t.contents[end]
                if getattr(c, "name", None) == "br" or (isinstance(c, NavigableString) and not c.strip()):
                    c.extract()
                else:
                    break
    # links are already underlined and coloured: drop bold/italic stacked on them
    for a in soup.find_all("a"):
        for t in a.find_all(INLINE):
            t.unwrap()
        par = a.parent
        while par is not None and par.name in INLINE and par.get_text(strip=True) == a.get_text(strip=True):
            nxt = par.parent
            par.unwrap()
            par = nxt
    for t in soup.find_all(["ul", "ol"]):
        if not t.find("li"):
            t.decompose()
    # tidy horizontal rules: none at the edges, none doubled, none right before a heading
    hrs = soup.find_all("hr")
    for hr in hrs:
        nxt = hr.find_next_sibling()
        prev = hr.find_previous_sibling()
        if nxt is None or prev is None or nxt.name in ("hr", "h2", "h3") or prev.name in ("h2", "h3"):
            hr.decompose()


def floats_after_headings(soup):
    """A floated image right before a heading would leave a gap (headings clear
    floats), so move it to just after the heading."""
    for el in soup.find_all(["div", "figure", "p", "img"]):
        cls = el.get("class") or []
        floated = any(c in ("alignleft", "alignright") for c in cls) or (
            el.name == "p" and len(el.find_all(True)) == 1 and el.img and any(c in ("alignleft", "alignright") for c in el.img.get("class") or []))
        nxt = el.find_next_sibling()
        if floated and nxt is not None and nxt.name in ("h2", "h3"):
            nxt.insert_after(el.extract())


def normalise_headings(soup):
    """Re-level headings: the outermost level on the page becomes h2 and
    nothing skips a level. Siblings keep the same level."""
    stack = []  # (original level, new level)
    for h in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
        o = int(h.name[1])
        while stack and stack[-1][0] >= o:
            stack.pop()
        new = stack[-1][1] + 1 if stack else 2
        new = min(new, 6)
        stack.append((o, new))
        h.name = f"h{new}"


def main():
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "*.html"))):
        if path.endswith(os.sep + "index.html"):
            continue  # the home page is built from templates/home.html
        soup = BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")
        convert_buttons(soup)
        convert_social(soup)
        unwrap_image_links(soup)
        fix_images(soup)
        tidy(soup)
        structure(soup)
        tidy(soup)
        floats_after_headings(soup)
        normalise_headings(soup)
        html = str(soup).strip()
        html = re.sub(r"\n\s*\n+", "\n", html)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html + "\n")
        print("cleaned", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
