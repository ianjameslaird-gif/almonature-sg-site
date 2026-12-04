# Almo Nature Singapore – www.almonature.sg

Static site for Almo Nature in Singapore. Built with a tiny stdlib-only Python generator and deployed to GitHub Pages by GitHub Actions on every push to `main`.

- Test URL: https://ianjameslaird-gif.github.io/almonature-sg-site/
- Future live domain: https://www.almonature.sg (canonicals, sitemap and JSON-LD already point there)

## Edit content
- **Contact details, stockists, online retailers:** `data/site.json`. Values in `[square brackets]` are placeholders: they show highlighted on the site and are left out of structured data.
- **Products:** `data/products.json` (259 products from the live almonature.com/en All Cat / All Dog listings: name, description, ingredients, analytical components, additives, images).
- **Templates/pages:** `tools/build.py`. **Styles:** `assets/site.css`.

Build locally: `python3 tools/build.py` and open `_site/`.

## Go-live checklist (when www.almonature.sg is released)
1. Fill the placeholders in `data/site.json` and set `"noindex": false`.
2. Add a `CNAME` file containing `www.almonature.sg` (copied into the build automatically).
3. DNS: `www` CNAME → `ianjameslaird-gif.github.io`; apex A records → GitHub Pages IPs (185.199.108–111.153).
4. Repo Settings → Pages: set custom domain, then tick Enforce HTTPS.
