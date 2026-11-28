# Bit Twisted

## What this is

Hand-written static personal website for Kyle Bowden (Bit Twisted). Plain HTML and CSS in `site/`, no JavaScript required, no build step for pages. Python tools in `tools/` process images and check the site.

Remote: `github-personal:kyle-bowden/bittwisted.git`

## Local preview

```
python3 -m http.server -d site 8000
```

Open http://localhost:8000.

## Checks

Run from the repo root (needs Pillow: `pip install pillow`):

```
python3 -m unittest discover -s tests
python3 tools/check_site.py site
```

## Adding a game or artwork

1. Drop the source images in `assets/`.
2. Generate web images: `python3 tools/build_images.py <src_dir> <out_dir>` (for example `assets/<name>` into the matching folder under `site/`).
3. Add the markup to the relevant page in `site/`.
4. Run the checks above.

## Deploy

Push to `main`. The workflow `.github/workflows/pages.yml` runs the tests and the checker, then publishes `site/` to GitHub Pages. It can also be run manually (`workflow_dispatch`).

## Go-live

Done by Kyle, after the first successful deploy. In Pages settings set Source to "GitHub Actions" and custom domain to `bittwisted.co.uk` (`site/CNAME` already holds it).

1. In Wix DNS settings, replace only the apex A records with:
   - 185.199.108.153
   - 185.199.109.153
   - 185.199.110.153
   - 185.199.111.153
2. Set the `www` CNAME to `kyle-bowden.github.io`.
3. Leave MX, TXT/SPF and autodiscover records untouched. Email (`kyle.bowden@bittwisted.co.uk`, Microsoft 365) depends on them.
4. Enable HTTPS in the repo's Pages settings once the certificate is issued.
5. Before cancelling the Wix site plan, confirm that doing so does not cancel the domain or its DNS.
