# Bit Twisted Website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Wix site at bittwisted.co.uk with a hand-written static "Workshop" site on GitHub Pages that leads with Kyle's creativity and self-learning.

**Architecture:** Plain HTML/CSS pages in `site/`, one shared stylesheet, no build step and no required JavaScript. A Python stdlib checker (`tools/check_site.py`) is the quality gate: it runs locally and in the GitHub Pages workflow before deploy. A Pillow script turns source images in `assets/` into sized WebP/JPEG files in `site/img/`.

**Tech Stack:** HTML5, CSS (custom properties, grid), Python 3 stdlib `unittest` + `html.parser`, Pillow 12 (already installed), GitHub Actions + Pages.

**Spec:** `docs/superpowers/specs/2026-11-28-bittwisted-website-design.md`

## Global Constraints

- Static files only; site root is `site/`; served at `https://bittwisted.co.uk/` (root-relative URLs like `/games/` are fine).
- No page may load anything from another host (fonts, CSS, scripts, images all self-hosted). Outbound `<a>` links are fine.
- Works fully without JavaScript. Any JS is progressive enhancement and `defer`.
- Palette: background `#101418`, grid lines `#1a2128` on a 22px grid, text `#d7dde3`, muted `#8d9aa6`, accent lime `#b6f36b`, panel `#151b21`, panel border `#26303a`, dashed bench border `#3a4652`.
- Type: monospace for labels/nav/meta/small print; heavy sans for headlines; body in readable sans. Code-flavoured micro-copy (`/work`, `status: coming_soon(steam)`, `shipped_for: [...]`) in labels only. Body copy is plain English.
- Header on every page: brand mark (logo SVG) + `> bit_twisted` linking `/`; nav labels `/work /games /art /about /contact` → hrefs `/#work`, `/games/`, `/art/`, `/about/`, `mailto:kyle.bowden@bittwisted.co.uk`.
- Footer on every page: `© 2026 Bit Twisted Ltd`, email, LinkedIn `https://www.linkedin.com/in/kyle-bowden-761b366b/`, GitHub `https://github.com/kyle-bowden`.
- Facts allowed (no others may be invented: no dates, numbers, clients or materials beyond these):
  - 20 years of software; UK and South Africa (SA 2008–2015, then London); contracting via Equal Experts and directly.
  - Clients: AstraZeneca, HMRC, Sky, The National Archives.
  - Desktop Destruction: captures your desktop and freezes it into a picture; smash, saw, burn, shoot and paint it; six materials (glass, wood, metal, paper, concrete, flesh); a 3D room behind the holes; Challenges and Sandbox modes. Steam: `https://store.steampowered.com/app/5460370`. Site: `https://desktopdestruction.com/`. Status: coming soon.
  - Zazoo: family venue in Almancil, Portugal. Zazoo Order: QR table ordering, bar and kitchen screens, shared table tabs, happy-hour pricing, allergens, loyalty, play-park waivers. Results (Aug–Nov 2026, as published on zazoo.fun/software): 1,700+ orders; 4.98/5 from 43 ratings; 86% of phone orders from tables with a child in the play area. Link `https://zazoo.fun/software`.
  - Pyramid Builder: `https://kyle-bowden.github.io/pyramid_builder/`.
  - Art captions: title + "polymer clay, painted"; the Minion caption says it is fan art.
- Accessibility: WCAG AA contrast, visible `:focus-visible`, skip link to `#main`, one `<h1>` per page, every `<img>` has `alt`, `width`, `height`; `prefers-reduced-motion` respected.
- Responsive to 360px wide with no horizontal scroll.
- Git: personal remote `github-personal:kyle-bowden/bittwisted.git`. Never use `gh`. PRs/repo creation in the browser (Claude in Chrome, personal account). Commit trailer: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Visitor with reduced motion:** the 2.8MB `intro.gif` must not autoplay for them; expect a still frame. → Task 1 checker rule `gif-needs-still` + test; Task 4 uses `<picture>` with a reduced-motion still.
2. **Phone at 360px:** the nav and code-style labels wrap without horizontal scroll. → Task 3 manual check at 360px (Chrome resize) with screenshot.
3. **Huge originals shipping:** the 3456×4608 sculpture JPEGs (≈4MB) must never be served. → Task 1 rule `image-too-heavy` (>350 KB, GIFs exempt up to 3 MB) + test.
4. **Keyboard-only user:** can reach every link with visible focus and skip the header. → Task 1 rule `missing-skip-link` + test; Task 3 CSS `:focus-visible`.
5. **Shared link preview:** pasting any page into LinkedIn/Slack shows a title, description and image. → Task 1 rule `missing-meta` (description, og:title, og:description, og:image, twitter:card, canonical) + test.

---

## File Structure

```
bittwisted/
├── .github/workflows/pages.yml   # test + check, then deploy site/ to Pages
├── .gitignore                    # .superpowers/, __pycache__/
├── README.md                     # local preview, checks, go-live DNS steps
├── assets/                       # source images (not served)
│   ├── art/ brand/ games/ zazoo/
├── docs/                         # spec, plan, source notes
├── site/                         # everything served
│   ├── CNAME                     # bittwisted.co.uk
│   ├── index.html                # home
│   ├── desktop-destruction/index.html
│   ├── zazoo/index.html
│   ├── games/index.html
│   ├── art/index.html
│   ├── about/index.html
│   ├── 404.html
│   ├── robots.txt  sitemap.xml
│   ├── css/style.css
│   ├── fonts/                    # woff2, OFL licences
│   └── img/                      # generated + copied images, logo.svg, favicon
├── tests/
│   ├── test_check_site.py        # checker rules against tiny fixture sites
│   ├── test_build_images.py
│   ├── test_contrast.py          # palette pairs meet AA
│   └── test_content.py           # facts and links on the real site
└── tools/
    ├── check_site.py
    └── build_images.py
```

---

### Task 1: Repo, checker and its tests

**Files:**
- Create: `.gitignore`, `tools/check_site.py`, `tests/test_check_site.py`, `tests/__init__.py`

**Interfaces:**
- Produces: `check_site.PAGES: list[str]` (paths relative to `site/`, in this order: `index.html`, `desktop-destruction/index.html`, `zazoo/index.html`, `games/index.html`, `art/index.html`, `about/index.html`, `404.html`); `check_site.NAV: list[str]` = `["/#work", "/games/", "/art/", "/about/", "mailto:kyle.bowden@bittwisted.co.uk"]`; `check_site.check(site: Path, pages: list[str] = PAGES) -> list[str]` returning problems, each `"<rule>: <page>: <detail>"`; `main(argv: list[str]) -> int` (0 clean, 1 problems, one per line). CLI: `python3 tools/check_site.py site`.

- [ ] **Step 1:** `git init -b main`; write `.gitignore` with `.superpowers/` and `__pycache__/`; `git remote add origin github-personal:kyle-bowden/bittwisted.git`.

- [ ] **Step 2: Write failing tests** in `tests/test_check_site.py`. `setUp` builds a temp site whose every page in a 2-page `pages` list is valid (title, meta viewport, meta description, og:title, og:description, og:image to an existing file, twitter:card, link rel=canonical, skip link `<a href="#main">`, `<main id="main">`, one `<h1>`, nav containing all `NAV` hrefs). One test per rule, each asserting the rule name appears in `check(...)`:
  - `test_valid_site_passes` → `[]`
  - `test_missing_page` → `missing-page`
  - `test_broken_internal_link_or_image` (href `/nope/`, src `/img/nope.webp`) → `broken-link`
  - `test_root_relative_dir_link_resolves_to_index` (`/games/` → `games/index.html`) passes
  - `test_external_load` (`<img src="https://x.com/a.png">`, `<link href="https://fonts.googleapis.com/...">`, `<script src="//cdn...">`, CSS `url(https://...)`) → `external-load`
  - `test_external_anchor_ok` (`<a href="https://store.steampowered.com/app/5460370">`) passes
  - `test_missing_meta` (drop each of description/og:title/og:description/og:image/twitter:card/canonical in turn) → `missing-meta`
  - `test_img_needs_alt_and_size` → `img-attrs`
  - `test_one_h1` (zero and two) → `h1-count`
  - `test_nav_incomplete` → `nav-incomplete`
  - `test_missing_skip_link` → `missing-skip-link`
  - `test_image_too_heavy` (400 KB `.webp` referenced) → `image-too-heavy`; a 2 MB `.gif` passes; a 4 MB `.gif` fails
  - `test_gif_needs_still` (`<img src="/img/a.gif">` not inside `<picture>` with `<source media="(prefers-reduced-motion: reduce)">`) → `gif-needs-still`
  - `test_script_must_defer` (`<script src="/js/a.js">` without `defer`) → `script-not-deferred`

- [ ] **Step 3:** Run `python3 -m unittest discover -s tests -v`. Expected: FAIL (`ModuleNotFoundError: check_site`).

- [ ] **Step 4:** Implement `tools/check_site.py` with `html.parser.HTMLParser` (pattern: `../desktop-doodler/tools/site/check_site.py`). Internal URL resolution: strip `#fragment` and `?query`; `/x/` → `site/x/index.html`; `/x` → `site/x`; relative paths resolve against the page's directory. Ignore `mailto:`, `tel:`, and bare `#anchors` for link checks. Also scan `site/css/*.css` for `url(...)`. Size limits: 350 KB for non-GIF images, 3 MB for GIFs. Tests import via `sys.path.insert(0, "tools")`.

- [ ] **Step 5:** Run tests. Expected: all PASS.

- [ ] **Step 6:** Commit `feat: site checker`.

---

### Task 2: Image pipeline and source media

**Files:**
- Create: `tools/build_images.py`, `tests/test_build_images.py`, `assets/games/`, `assets/zazoo/`
- Output: `site/img/art/`, `site/img/dd/`, `site/img/games/`, `site/img/zazoo/`

**Interfaces:**
- Produces: `build_images.build(src: Path, out_dir: Path, widths: tuple[int, ...] = (480, 960, 1600)) -> list[Path]`. For each width ≤ the source width it writes `<stem>-<w>.webp` (quality 80) and `<stem>-<w>.jpg` (quality 82, progressive), after applying EXIF orientation and stripping metadata. Never upscales; if the source is narrower than 480 it writes one pair at source width. CLI: `python3 tools/build_images.py <src_dir> <out_dir>` processes `*.jpg|*.jpeg|*.png`, skipping `*.gif`.

- [ ] **Step 1: Failing tests** in `tests/test_build_images.py` using Pillow-generated temp images:
  - `test_writes_webp_and_jpg_per_width`: 2000×1500 source → 6 files; `-960.webp` is 960×720.
  - `test_never_upscales`: 700×700 → only the `-480` pair.
  - `test_tiny_source_one_pair`: 300×200 → `-300` pair.
  - `test_strips_exif_and_applies_orientation`: source with EXIF Orientation=6 (800×600) → output is portrait, no EXIF.
  - `test_outputs_under_350kb`: noisy 3456×4608 source → every output < 350 KB.
- [ ] **Step 2:** Run, expect FAIL. **Step 3:** Implement. **Step 4:** Run, expect PASS.
- [ ] **Step 5: Gather media.**
  - Copy `../desktop-doodler/site/img/intro.gif` and `shot-1…shot-6*.jpg` to `assets/games/desktop-destruction/`.
  - Make a still of the GIF's last frame with Pillow → `assets/games/desktop-destruction/intro-still.png`.
  - Copy `../pyramid-builder/res/images/pharoah_splash_screen.png` and `../pyramid-builder/res/tutorial/pyramid_build.gif` to `assets/games/pyramid-builder/`.
  - Zazoo: capture three screenshots of `https://zazoo.fun/software` (the phone ordering view, the bar/kitchen screen and the table tab) with Claude in Chrome. If the page's demo doesn't show a view, use the local `../zazoo` app instead. Save as `assets/zazoo/{order-phone,kitchen-screen,table-tab}.png`. Product UI only: no customer or child photos.
- [ ] **Step 6:** Run the CLI for `assets/art → site/img/art`, `assets/games/desktop-destruction → site/img/dd`, `assets/games/pyramid-builder → site/img/games`, `assets/zazoo → site/img/zazoo`. Copy the GIFs as-is (`intro.gif`, `pyramid_build.gif`). If `pyramid_build.gif` > 3 MB, re-save it at a smaller width with Pillow.
- [ ] **Step 7:** Commit `feat: image pipeline and media`.

---

### Task 3: Design system: CSS, fonts, logo, shared shell

**Files:**
- Create: `site/css/style.css`, `site/fonts/` (woff2 + `OFL.txt` each), `site/img/logo.svg`, `site/img/favicon.svg`, `site/img/favicon.png` (32px), `tests/test_contrast.py`

**Interfaces:**
- Produces: CSS custom properties `--bg --grid --text --muted --accent --panel --panel-border --bench-border` (values from Global Constraints). Classes later tasks use: `.site-header`, `.brand`, `.site-nav`, `.skip-link`, `.site-footer`, `.wrap` (max-width 1100px), `.label` (mono, small, muted), `.tag` (mono, accent), `.hero`, `.hl` (highlighter underline: `linear-gradient(transparent 62%, #b6f36b55 62%)`), `.bench` (dashed panel), `.tiles` (auto-fit grid, min 220px), `.tile`, `.btn` (outline accent), `.btn--solid`, `.proof`, `.gallery`, `.prose` (max 68ch).
- Shared shell (copy verbatim into every page; Tasks 4–8 fill `<main>`):

```html
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header wrap">
  <a class="brand" href="/"><img src="/img/logo.svg" alt="" width="32" height="32"><span>&gt; bit_twisted</span></a>
  <nav class="site-nav" aria-label="Main">
    <a href="/#work">/work</a><a href="/games/">/games</a><a href="/art/">/art</a><a href="/about/">/about</a><a href="mailto:kyle.bowden@bittwisted.co.uk">/contact</a>
  </nav>
</header>
<main id="main" class="wrap">…</main>
<footer class="site-footer wrap">…</footer>
```

- [ ] **Step 1: Failing test** `tests/test_contrast.py`: parse `:root` custom properties from `site/css/style.css` and assert the WCAG ratio is ≥ 4.5 for (`--text`,`--bg`), (`--muted`,`--bg`), (`--accent`,`--bg`), (`--text`,`--panel`), (`--muted`,`--panel`). Run it and expect FAIL (file missing).
- [ ] **Step 2: Fonts.** Ask Kyle before downloading: JetBrains Mono (Regular, Bold) from `github.com/JetBrains/JetBrainsMono` releases, and Inter (Regular, ExtraBold) from `github.com/rsms/inter` releases, both OFL. Put the woff2 files plus `OFL.txt` in `site/fonts/`. If Kyle declines, use the system stacks `ui-monospace, SFMono-Regular, Menlo, monospace` and `system-ui, sans-serif` and drop the `@font-face` rules.
- [ ] **Step 3: Logo.** Hand-trace `assets/brand/logo.jpg` (512×512: block body with a notched top-right edge of three scallops, a curl at top left, two round eyes and a barcode mouth) as `site/img/logo.svg`, viewBox `0 0 512 512`. Fill it with `#d7dde3`, with the eyes and the barcode's gaps cut out (`fill-rule="evenodd"`) so the background shows through. `favicon.svg` is the same shape filled `#b6f36b`; render `favicon.png` from it.
- [ ] **Step 4:** Write `style.css`: `@font-face` with `font-display: swap`; body background colour plus the 22px grid (`--grid` lines); `:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px }`; `.skip-link` hidden until focused; `@media (prefers-reduced-motion: reduce)` turns off transitions and animations; a mobile nav that wraps at ≤ 600px. Every `url()` in it must be root-relative.
- [ ] **Step 5:** Run `python3 -m unittest discover -s tests -v`. Expected: PASS. If a palette pair fails, darken `--panel` or lighten `--muted`, never the accent.
- [ ] **Step 6:** Commit `feat: workshop design system`.

---

### Task 4: Home page

**Files:**
- Create: `site/index.html`, `site/img/og-default.png` (1200×630: grid background, logo, "Always learning the next thing by building it.")
- Test: `tests/test_content.py` (created here, extended in Tasks 5–8)

**Interfaces:**
- Consumes: shared shell and classes (Task 3); images from Task 2.
- Produces: `tests/test_content.py` helpers `page(path: str) -> str` (reads `site/<path>`) and the class `ContentTest`.

- [ ] **Step 1: Failing tests** in `ContentTest`:
  - `test_whole_site_checks_clean`: `check_site.check(Path("site"))` == `[]`. Until Task 8, pass a `pages` list of only the pages that exist so far.
  - `test_home_features_desktop_destruction`: `index.html` contains `https://store.steampowered.com/app/5460370`, `/desktop-destruction/` and `coming_soon(steam)`.
  - `test_home_work_section`: it contains `id="work"` and links to `/desktop-destruction/`, `/zazoo/`, `/games/` and `/art/`.
  - `test_home_proof_strip`: it contains `AstraZeneca`, `HMRC`, `Sky` and `The National Archives`.
- [ ] **Step 2:** Run, expect FAIL.
- [ ] **Step 3:** Write `index.html` in the spec's home order:
  1. Hero: `<h1>Always <span class="hl">learning the next thing</span> by building it.</h1>`, then the label `// kyle bowden: software · games · sculpture · 20 yrs and counting`.
  2. `.bench` feature: `<picture>` with `<source media="(prefers-reduced-motion: reduce)" srcset="/img/dd/intro-still-960.webp">` and `<img src="/img/dd/intro.gif" …>`, the tag `status: coming_soon(steam)`, the title, a one-line pitch, `.btn--solid` `wishlist()` linking to Steam, and `.btn` `read more` linking to `/desktop-destruction/`.
  3. `<section id="work">` with four `.tile` links.
  4. The proof label `shipped_for: [AstraZeneca, HMRC, Sky, The National Archives]` and `20 years · two continents`.
  5. An about teaser linking `/about/`.
  6. A contact block.
  Add meta description, canonical `https://bittwisted.co.uk/`, og tags pointing to `/img/og-default.png`, and favicon links.
- [ ] **Step 4:** Run tests, expect PASS. Then preview with `python3 -m http.server -d site 8000`, open it in Chrome at 1280px and 360px, and screenshot both. There must be no horizontal scroll at 360px.
- [ ] **Step 5:** Commit `feat: home page`.

---

### Task 5: Desktop Destruction page

**Files:** Create `site/desktop-destruction/index.html`; extend `tests/test_content.py`.

- [ ] **Step 1: Failing test** `test_dd_page`: the page contains the Steam URL, `https://desktopdestruction.com/`, each of `glass wood metal paper concrete flesh` (case-insensitive), `Sandbox` and `Challenges`, and at least 3 `<img` tags under `/img/dd/`.
- [ ] **Step 2:** Run, expect FAIL.
- [ ] **Step 3:** Write the page using the project-page shape: *what it is* (paragraph plus the GIF in a reduced-motion `<picture>`), *what I had to learn* (realistic material behaviour, desktop capture, a 3D room behind a 2D picture; keep to what the facts list supports and don't name an engine), *what came out of it* (Steam wishlist and the game's site). Include a screenshot `.gallery` of shot-1…6 with `srcset` (480/960). Set og:image to `/img/dd/shot-1-hammer-glass-960.jpg`.
- [ ] **Step 4:** Run, expect PASS. **Step 5:** Commit `feat: desktop destruction page`.

---

### Task 6: Zazoo Order case study

**Files:** Create `site/zazoo/index.html`; extend `tests/test_content.py`.

- [ ] **Step 1: Failing test** `test_zazoo_page`: the page contains `1,700+`, `4.98`, `43`, `86%`, `Almancil` and `https://zazoo.fun/software`, and at least 2 `<img` under `/img/zazoo/`.
- [ ] **Step 2:** Run, expect FAIL.
- [ ] **Step 3:** Write the page: the headline idea "Built a venue, then built the software that runs it", *the problem*, *what I built* (the feature list from Global Constraints), *results* as three large mono stat blocks with the source line `Aug–Nov 2026, from Zazoo's own venue`, and a link to zazoo.fun/software. Use screenshots only.
- [ ] **Step 4:** Run, expect PASS. **Step 5:** Commit `feat: zazoo case study`.

---

### Task 7: Games and Art pages

**Files:** Create `site/games/index.html` and `site/art/index.html`; extend `tests/test_content.py`.

- [ ] **Step 1: Failing tests:**
  - `test_games_page`: it links `/desktop-destruction/` and `https://kyle-bowden.github.io/pyramid_builder/`, and contains `20 years`.
  - `test_art_page`: it has 3 `<figure>` elements, each with a `<figcaption>`; the text contains `polymer clay, painted` and `fan art`.
- [ ] **Step 2:** Run, expect FAIL.
- [ ] **Step 3:** Games: an intro on 20 years of making games, then a list: Desktop Destruction (card linking to its page) and Pyramid Builder (splash image, link, `pyramid_build.gif` in a reduced-motion `<picture>` with a still from the splash). The markup is a `<ol class="timeline">` so more titles can be added later without a redesign.
- [ ] **Step 4:** Art: an intro telling the sculpting story (he found he could sculpt by trying), then a `.gallery` of three figures with captions:
  - lizard figure: "Character study, polymer clay, painted"
  - vulture: "Vulture, polymer clay, painted"
  - Minion: "Minion (fan art), polymer clay, painted"
  
  Use `srcset` 480/960/1600 and `sizes`. Set og:image to the vulture at 960.
- [ ] **Step 5:** Run, expect PASS. **Step 6:** Commit `feat: games and art pages`.

---

### Task 8: About, 404, SEO files

**Files:** Create `site/about/index.html`, `site/404.html`, `site/robots.txt` and `site/sitemap.xml`; extend `tests/test_content.py`.

- [ ] **Step 1: Failing tests:**
  - `test_about_page`: it contains `artist by mind`, `South Africa`, `London` and `Equal Experts`, and does **not** contain `Senior System Developer` (no role list).
  - `test_sitemap_lists_every_page`: every page in `PAGES` except `404.html` appears as `https://bittwisted.co.uk/<path-without-index.html>`.
  - `test_robots_points_to_sitemap`.
  - `test_whole_site_checks_clean` now uses the full `PAGES`.
- [ ] **Step 2:** Run, expect FAIL.
- [ ] **Step 3:** About: the throughline "software engineer at heart, artist by mind", the urge to get better pulling him into each craft, a career told in brief prose, and contact links. 404: the `> 404: nothing built here yet` label and a link home. `robots.txt`: allow all plus the sitemap URL.
- [ ] **Step 4:** Run the full suite and `python3 tools/check_site.py site`. Expected: PASS and no output.
- [ ] **Step 5:** Commit `feat: about, 404, sitemap`.

---

### Task 9: Deploy pipeline, README, publish

**Files:** Create `.github/workflows/pages.yml`, `site/CNAME` (`bittwisted.co.uk`) and `README.md`.

- [ ] **Step 1:** Write `pages.yml`. It runs on push to `main` (paths `site/**`, `tools/**`, `tests/**`) and on `workflow_dispatch`. Job `check`: `actions/setup-python@v5` (3.12), `pip install pillow`, `python3 -m unittest discover -s tests`, `python3 tools/check_site.py site`. Job `deploy` (needs `check`): `actions/configure-pages@v5`, `actions/upload-pages-artifact@v3` with `path: site`, then `actions/deploy-pages@v4`. Permissions: `pages: write`, `id-token: write`. Environment: `github-pages`.
- [ ] **Step 2:** Write `README.md` with:
  - local preview (`python3 -m http.server -d site 8000`)
  - the checks
  - how to add a game or artwork (drop the source in `assets/`, run `build_images.py`, add markup)
  - **Go-live** steps, verbatim from the spec's Deployment section: in Wix DNS, change only the apex A records to 185.199.108.153/109.153/110.153/111.153 and `www` CNAME to `kyle-bowden.github.io`; leave MX/TXT/autodiscover alone; enable HTTPS in Pages; confirm the domain survives cancelling the Wix plan before cancelling.
- [ ] **Step 3:** Run the full suite and the checker. Expected: clean.
- [ ] **Step 4:** Commit `ci: pages deploy, README`.
- [ ] **Step 5:** Ask Kyle to confirm, then create the public repo `kyle-bowden/bittwisted` in Chrome (personal account, empty, no README). Push with `git push -u origin main` via `github-personal`. In the repo's Settings → Pages, set Source to "GitHub Actions" and the custom domain to `bittwisted.co.uk`; both are Kyle's clicks if he prefers. Watch the Actions run go green in Chrome.
- [ ] **Step 6:** Report the Actions run URL. DNS cutover stays with Kyle.
