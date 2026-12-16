"""Version C: built from the December 2026 strategy day (Values, Vision, Mission).

Leads with the vision ("Our homes will protect us from the world that is coming")
and organises the site around the three groups named in the mission: households,
communities and policymakers. Starts from version B (INHERITS) and keeps its
menu, task links and accessibility fixes.
Built with: python3 scripts/build.py --variant c
"""
import importlib.util as _ilu
import os as _os

INHERITS = "b"

_spec = _ilu.spec_from_file_location("variant_b_base", _os.path.join(_os.path.dirname(_os.path.dirname(__file__)), "b", "variant.py"))
_b = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_b)

NAV = [
    ("Households", "for-households", [
        ("Help for households", "for-households", []),
        ("EmPowering Households guides", "empowering-households", []),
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
            ("Mould and Your Home", "mould-and-your-home", []),
            ("Appliance Star Ratings", "appliance-star-ratings", []),
        ]),
        ("Home Energy Tools", "home-energy-tools", []),
        ("How-to Videos", "how-to-videos", []),
        ("Downloads", "household-energy-downloads", []),
    ]),
    ("Communities", "for-communities", [
        ("Working with communities", "for-communities", []),
        ("Community Energy", "community-energy", [
            ("FoodConnect Shed", "foodconnect-shed", []),
            ("Key Organisations and Documents", "key-organisations-and-documents", []),
        ]),
        ("Energy Literacy", "energy-literacy", []),
        ("Training Modules", "training-modules", []),
        ("Sign ACOSS Declaration", "sign-acoss-declaration", []),
    ]),
    ("Policymakers", "for-policymakers", [
        ("Our policy work", "for-policymakers", []),
        ("Livable Homes for All", "livable-homes-for-all", [
            ("Mandatory Energy Standards for Rentals", "mandatory-energy-standards-for-rentals", []),
            ("Solar for Rentals", "solar-for-rentals", []),
            ("Principles for Solar for Rentals", "solar-for-rentals-principles", []),
            ("Make Renting Fair in Queensland", "make-renting-fair-in-queensland", []),
        ]),
        ("It’s time for Rental Reforms", "its-time-for-rental-reforms", []),
        ("Consumer Research", "consumer-research", []),
        ("Our 2022 Energy & Jobs Plan Feedback", "feedback-on-the-10-year-energy-jobs-plan", []),
    ]),
    ("Research & ideas", "research-and-ideas", []),
    ("About us", "our-purpose", [
        ("Vision, mission and values", "our-purpose", []),
        ("Who Are We?", "who-are-we", []),
        ("Take Action", "take-action", []),
        ("Membership", "membership", []),
        ("Sign Up to Updates", "get-updates", []),
        ("Association Rules", "association-rules", []),
        ("Contact Us", "contact-us", []),
    ]),
]

TITLE_OVERRIDES = dict(_b.TITLE_OVERRIDES)
TITLE_OVERRIDES.update({
    "for-households": "For Households",
    "for-communities": "For Communities",
    "for-policymakers": "For Policymakers",
    "research-and-ideas": "Research & Ideas",
    "our-purpose": "Our Vision, Mission and Values",
})

DESCRIPTIONS = {
    "index": "Energetic Communities Association researches and advocates for affordable and liveable homes and energy systems, for all Queenslanders.",
    "for-households": "Free, plain-language help with power bills, concessions and keeping your home cool, dry and affordable.",
    "for-communities": "Community energy, energy literacy and training for community groups and not-for-profits in Queensland.",
    "for-policymakers": "Our research and policy recommendations for affordable, liveable homes and a fair energy system.",
    "research-and-ideas": "Research, explainers and notes from the Energetic Communities team.",
    "our-purpose": "Our vision, mission and values.",
}

CSS_REPLACE = _b.CSS_REPLACE + [
    # Five menu items: hide the name beside the logo until there is room for it
    ("@media (min-width: 1024px) and (max-width: 1240px) { .brand-text { display: none; } }",
     "@media (min-width: 1024px) and (max-width: 1360px) { .brand-text { display: none; } }"),
]

PREPEND = dict(_b.PREPEND)
APPEND = dict(_b.APPEND)
TRANSFORMS = list(_b.TRANSFORMS)
