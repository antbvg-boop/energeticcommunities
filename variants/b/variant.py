"""Version B: a comparison version for user testing.

Leads with advocacy (energy, housing, equity and climate change) and keeps
household help one clear step away. Built with: python3 scripts/build.py --variant b
"""

# Four top-level groups instead of seven, so the full menu fits on laptops.
NAV = [
    ("Our work", "our-work", [
        ("Overview", "our-work", []),
        ("Livable Homes for All", "livable-homes-for-all", [
            ("Mandatory Energy Standards for Rentals", "mandatory-energy-standards-for-rentals", []),
            ("Solar for Rentals", "solar-for-rentals", []),
            ("Principles for Solar for Rentals", "solar-for-rentals-principles", []),
            ("Make Renting Fair in Queensland", "make-renting-fair-in-queensland", []),
        ]),
        ("Community Energy", "community-energy", [
            ("FoodConnect Shed", "foodconnect-shed", []),
            ("Key Organisations and Documents", "key-organisations-and-documents", []),
        ]),
        ("Energy Literacy", "energy-literacy", []),
        ("Consumer Research", "consumer-research", []),
    ]),
    ("Household energy help", "empowering-households", [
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
    ("Get involved", "take-action", [
        ("Take Action", "take-action", []),
        ("Membership", "membership", []),
        ("Sign Up to Updates", "get-updates", []),
        ("It’s time for Rental Reforms", "its-time-for-rental-reforms", []),
        ("Sign ACOSS Declaration", "sign-acoss-declaration", []),
        ("Our 2022 Energy & Jobs Plan Feedback", "feedback-on-the-10-year-energy-jobs-plan", []),
    ]),
    ("About", "who-are-we", [
        ("Who Are We?", "who-are-we", []),
        ("Association Rules", "association-rules", []),
        ("Contact Us", "contact-us", []),
    ]),
]

TITLE_OVERRIDES = {
    "our-work": "Our Work",
    "feedback-on-the-10-year-energy-jobs-plan": "Our 2022 Feedback on the Energy & Jobs Plan",
}

DESCRIPTIONS = {
    "index": "Energetic Communities Association is a Queensland advocacy organisation working for equity and sustainability in energy, housing and climate action.",
    "our-work": "Our advocacy on energy, housing, equity and climate change in Queensland.",
}

CSS_REPLACE = [
    # Version A hides the name beside the logo on desktop to fit seven menu items
    ("@media (min-width: 1301px) { .brand-text, .header-cta .btn-outline-dark { display: none; } }",
     "@media (min-width: 1024px) and (max-width: 1240px) { .brand-text { display: none; } }"),
    ("1300px", "1023px"),
    ("1301px", "1024px"),
]

EPI_CUE = '<span class="ext-cue">Opens Energetic Property Intelligence</span>'

PREPEND = {
    "community-energy": """<div class="proof-box">
<div><p class="eyebrow">Community energy in action</p>
<h2>FoodConnect Shed</h2>
<p>Community-financed solar and batteries powering a Brisbane food hub and dozens of social enterprises. It shows what community ownership looks like in practice.</p></div>
<p class="btn-row"><a class="btn btn-green" href="foodconnect-shed.html">See the project <span class="arrow" aria-hidden="true">→</span></a><a class="btn btn-outline-dark" href="contact-us.html">Partner with us</a></p>
</div>
""",
    "consumer-research": """<p class="status-note"><strong>Project status:</strong> findings are not yet published on this site. <a href="contact-us.html">Contact us</a> to ask about the research or its results.</p>
""",
}

APPEND = {
    "how-to-keep-cool": """
<p class="tool-link"><strong>Renting a hot home?</strong> <a href="{{EPI}}/renting">Help for renters</a> suggests things to try, what to ask the owner or agent, and where to get help. """ + EPI_CUE + """</p>""",
    "mould-and-your-home": """
<p class="tool-link"><strong>Renting a damp or mouldy home?</strong> <a href="{{EPI}}/renting">Help for renters</a> suggests things to try, what to ask the owner or agent, and where to get help. """ + EPI_CUE + """</p>""",
}

import re as _re


def _label_module(m):
    n = m.group(1)
    t = m.group(0)
    t = t.replace(">View slides <", f">Module {n} slides <")
    t = _re.sub(r">(Notes|Checklist|Tip sheets) \(PDF\)<", lambda x: f">Module {n} {x.group(1).lower()} (PDF)<", t)
    return t


TRANSFORMS = [
    # A consistent cue on every link that leaves for the separate tools service
    ("*", r'<span class="tool-note">Energetic Property Intelligence, an independent service\. <a href="home-energy-tools\.html">About our tools</a>\.</span>',
     EPI_CUE + ' <a class="tool-about" href="home-energy-tools.html">About our tools</a>'),
    # Training: name each button so screen readers can tell them apart
    ("training-modules", r'<h3>Module (\w+):[^<]*</h3>\s*<p>[\s\S]*?</p>\s*<p class="btn-row">[\s\S]*?</p>', _label_module),
    # Past consultation: say so
    ("feedback-on-the-10-year-energy-jobs-plan", r'^',
     '<p class="status-note"><strong>Past consultation.</strong> This is our response to the Queensland Energy and Jobs Plan, published in 2022. It is kept here as a record.</p>\n'),
]
