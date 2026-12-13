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
  assets/img/      Images imported from the original site
content/           Cleaned page bodies, one HTML fragment per page
templates/         base.html (header/footer), page.html (inner pages), home.html
scripts/
  import_content.py  Pulls page bodies out of saved WordPress pages and cleans them
  build.py           Renders templates + content into public/ (stdlib only)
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

`public/` is a plain static folder, so it can go to any static host
(Cloudflare Pages, GitHub Pages, Netlify). Use `public` as the output directory;
no build command is needed unless you want the host to run `python3 scripts/build.py`.

## Notes

- The font is Figtree (Google Fonts), a free stand-in for the commercial typeface used on energyalliance.org.
- PDFs and documents linked from pages still point to the original site's `wp-content/uploads`.
- The original "Sign Up to Updates" page had no working form; it now offers an email sign-up link.
