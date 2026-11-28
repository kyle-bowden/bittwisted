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
2. Generate web images: `python3 tools/build_images.py <src_dir> <out_dir>`. Source folders map to served folders like this:
   - `assets/art` → `site/img/art`
   - `assets/games/desktop-destruction` → `site/img/dd`
   - `assets/games/pyramid-builder` → `site/img/games`
   - `assets/zazoo` → `site/img/zazoo`

   For example: `python3 tools/build_images.py assets/art site/img/art`. The tool skips GIFs; copy those across as they are.
3. Add the markup to the relevant page in `site/`.
4. Run the checks above.

### A reduced-motion still for a GIF

The checker fails any GIF `<img>` that is not inside a `<picture>` with a `<source media="(prefers-reduced-motion: reduce)">` first. Make the still from the GIF's last frame:

```
python3 - <<'PY'
from PIL import Image
with Image.open("site/img/games/pyramid_build.gif") as im:
    im.seek(im.n_frames - 1)
    still = im.convert("RGBA")
still.save("site/img/games/pyramid_build-still.webp", lossless=True)
still.save("site/img/games/pyramid_build-still.png", optimize=True)
PY
```

Then use it in the page:

```html
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="/img/games/pyramid_build-still.webp" type="image/webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="/img/games/pyramid_build-still.png" type="image/png">
  <img src="/img/games/pyramid_build.gif" alt="..." width="150" height="150">
</picture>
```

## Deploy

Push to `main`. The workflow `.github/workflows/pages.yml` runs the tests and the checker, then publishes `site/` to GitHub Pages. It can also be run manually (`workflow_dispatch`). Pull requests run the tests and the checker only; they never deploy.

## Go-live

Done by Kyle, in this order:

1. Create the `kyle-bowden/bittwisted` repo on GitHub and push.
2. In the repo's Settings → Pages, set Source to "GitHub Actions" before or at the first push. `actions/configure-pages` fails until this is set. If the first run failed, re-run the workflow.
3. Verify `bittwisted.co.uk` under your GitHub account's Settings → Pages → verified domains. This stops anyone else from claiming the domain on GitHub Pages.
4. Set the custom domain to `bittwisted.co.uk` in the repo's Settings → Pages. Deploys from Actions ignore `site/CNAME`; the settings field is what counts.
5. Change the DNS records in Wix:
   - Replace only the apex A records with:
     - 185.199.108.153
     - 185.199.109.153
     - 185.199.110.153
     - 185.199.111.153
   - Set the `www` CNAME to `kyle-bowden.github.io`.
   - Leave MX, TXT/SPF and autodiscover records untouched. Email (`kyle.bowden@bittwisted.co.uk`, Microsoft 365) depends on them.
6. Tick "Enforce HTTPS" in the repo's Settings → Pages once the certificate is issued.
7. Before cancelling the Wix site plan, confirm that doing so does not cancel the domain or its DNS.
