# Energetic Communities Association: website

A static rebuild of the Energetic Communities Association website
(content from energeticcommunities.org.au; the energeticcommunities.com.au
domain was not responding), restyled with a visual language modelled on
energyalliance.org: warm cream canvas, deep forest green, leaf-green accents,
sunshine-yellow calls to action, pill buttons, split hero, circular image crops.

## Structure

```
public/            The finished site: open public/index.html or deploy this folder
  assets/css/      Theme stylesheet (site.css)
  assets/js/       Mobile menu + scroll reveal (main.js)
  assets/img/      Images imported from the original site (eh/ = EmPowering Households)
  files/eh/        EmPowering Households PDFs (guides, flyers, training notes)
content/           Cleaned page bodies, one HTML fragment per page
templates/         base.html (header/footer), page.html (inner pages), home.html
scripts/
  import_content.py  Pulls page bodies out of saved WordPress pages and cleans them
  import_squarespace.py  One-off importer for the EmPowering Renters Squarespace pages
  build.py           Renders templates + content into public/ (stdlib only)
  gen_worker.py      Generates worker/index.js, which serves public/ on Cloudflare Workers
```

## Editing

1. Edit a page's text in `content/<page>.html`, or the home page in `templates/home.html`.
2. Navigation lives in the `NAV` list at the top of `scripts/build.py`.
3. Rebuild:

```bash
python3 scripts/build.py
```

## Preview locally

```bash
python3 -m http.server 8000 --directory public
```

Then open http://localhost:8000.

## Deploy

The site is live on Cloudflare Workers at https://energeticcommunities.antbvg.workers.dev.
The Worker bundles every file in `public/` into the script (`worker/index.js`,
generated), so no separate asset upload is needed. The bundle is about 6 MB
gzipped, mostly PDFs; Cloudflare's limit is 10 MB on paid plans and 3 MB on free plans. To redeploy after changes:

```bash
python3 scripts/build.py && python3 scripts/gen_worker.py
```

```bash
npx wrangler@4 deploy
```

`public/` is still a plain static folder, so it can also go to Cloudflare Pages,
GitHub Pages or Netlify with `public` as the output directory.

## Version B (comparison site for user testing)

A reworked version of the site lives alongside the live one, for testing with real people.
It leads with advocacy (energy, housing, equity and climate change), simplifies the menu to
four groups, fixes the menu's keyboard order, and puts task links at the top of the tools and
EmPowering Households pages. It is served at https://energeticcommunities-b.antbvg.workers.dev
and asks search engines not to index it.

Only the differences are stored, in `variants/b/`: `variant.py` (menu and content changes),
`templates/`, `content/`, `extra.css` and `main.js`. Everything else is shared with the live
site, so edits to shared content show up in both. To build and deploy it:

```bash
python3 scripts/build.py --variant b && python3 scripts/gen_worker.py --variant b
```

```bash
npx wrangler deploy --config wrangler-b.jsonc
```

## Version C (strategy day version, for user testing)

Version C puts the December 2026 strategy day into practice. It leads with the vision
("Our homes will protect us from the world that is coming"), states the mission, and
organises the site around the three groups the mission names: households, communities and
policymakers. It adds a Research & ideas page (home of the future Literacy corner and
nerding-session notes) and a Vision, mission and values page. It is served at
https://energeticcommunities-c.antbvg.workers.dev and asks search engines not to index it.

C starts from version B (`INHERITS = "b"` in `variants/c/variant.py`), so B's menu, task
links and accessibility fixes carry over. Only C's own changes are stored in `variants/c/`.

```bash
python3 scripts/build.py --variant c && python3 scripts/gen_worker.py --variant c
```

```bash
npx wrangler deploy --config wrangler-c.jsonc
```

Still to confirm with the team: the public wording of the values (especially Equity) and
their "in practice" lines, whether the vision is final, and the home energy assessments
pilot note on the For Households page.

## To do

- [ ] Set up online donations (for example Stripe, PayPal or GiveNow). For now the Take Action
  page asks people to email core@energeticcommunities.org.au to donate.
- [ ] Replace the bank-transfer-only membership sign-up and the email link on
  "Sign Up to Updates" with real forms once a membership and mailing-list service is chosen.

- [ ] **PDF links need the domain.** The EmPowering Households PDFs were rebranded
  (Energetic Communities logo, 0413 114 860, core@energeticcommunities.org.au, credit line
  for the original EmPowering Renters project). Their printed web addresses point to
  `www.energeticcommunities.org.au/...html` pages, which only work once this site is
  served on that domain.
- [ ] Decide who answers "Get support from our team" requests. These buttons now go
  to the Contact Us page; on the old site they went to the Tenants Queensland team.
- [ ] The training-module slides are Canva view links. Check they stay public, or
  export the decks to PDF and add them to `public/files/eh/`.
- [ ] Not carried over from the Squarespace site: the "Know your power" lunchtime
  session page (dated October 2025), contact forms, the Tenants Queensland privacy
  policy, the accessibility toolbar page, and unfinished template pages (Programs,
  Little/Big Kids).

- [ ] When Energetic Property Intelligence moves to its own domain, change `EPI_URL` in
  `scripts/build.py`, then rebuild and redeploy. It is linked from the Home Energy
  Tools page and four guides.

## Notes

- The font is Figtree, a free stand-in for the commercial typeface used on energyalliance.org. It is self-hosted in `public/assets/fonts/` (SIL Open Font License, see `OFL.txt` there), so pages make no requests to Google Fonts.
- PDFs and documents linked from pages still point to the original site's `wp-content/uploads`.
- The original "Sign Up to Updates" page had no working form; it now offers an email sign-up link.
