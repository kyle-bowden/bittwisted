# AI Training Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a paid AI-training page at `/ai/`, link it from the nav on every page and from the home page.

**Architecture:** One more hand-written static page in `site/`, built from the existing shell and CSS classes. The checker's `PAGES` and `NAV` lists grow by one entry each, so the existing gate covers the new page and the new nav link everywhere.

**Tech Stack:** HTML, existing `site/css/style.css`, Python 3 `unittest`, `tools/check_site.py`.

**Spec:** `docs/superpowers/specs/2026-11-29-ai-training-design.md`

## Global Constraints

- All rules in `docs/superpowers/plans/2026-11-28-bittwisted-website.md` → Global Constraints still bind (palette, type, no external loads, no JS needed, a11y, 360px, header/footer shell, git rules).
- Nav, every page, in this order: `/work /ai /games /art /about /contact` → `/#work`, `/ai/`, `/games/`, `/art/`, `/about/`, `mailto:kyle.bowden@bittwisted.co.uk`. The current page's link carries `aria-current="page"`.
- Allowed facts for `/ai/` (no others): small businesses; in person in the Algarve, remote in the UK and anywhere else; paid, price on request ("get in touch for a price"); three steps (pick a task that matters to the business / work out together how AI can help and put it to work / build the skills so the team carries on alone); formats: one-to-one sessions, team workshops; example help: finding new customers, drafting outreach, running an ad campaign, building a small tool the team keeps using; proof from existing facts only (20 years of software; built and runs Zazoo in the Algarve and wrote its software, linked to `/zazoo/`).
- Never on the page: "OpenAI", "OpenWorks", "ChatGPT", the word "free", a price, a client name for AI work, a claim that Zazoo used AI.
- CTA href exactly `mailto:kyle.bowden@bittwisted.co.uk?subject=AI%20training`.
- og:image `https://bittwisted.co.uk/img/og-default.png` with the same og:image:alt as `site/about/index.html`.
- Voice: plain, first person, short sentences; code-style strings only in `.label`/`.tag`/`.proof`/button text.

## Review Focus

1. **Phone at 360px with six nav links:** nav wraps with no horizontal scroll → Task 1 screenshot at 360px.
2. **Visitor reading the price line:** sees that it is paid and how to get a price, never "free" → Task 1 test `test_ai_page_paid_not_free`.
3. **Shared link to `/ai/`:** preview has title, description, image → checker `missing-meta` via `PAGES`.
4. **Third-party branding slipping in:** no OpenAI/OpenWorks/ChatGPT text → Task 1 test `test_ai_page_no_third_party_brands`.
5. **Clicking the CTA:** opens mail with subject "AI training" → Task 1 test `test_ai_page_cta`.

---

### Task 1: `/ai/` page, nav everywhere, sitemap

**Files:**
- Create: `site/ai/index.html`
- Modify: `tools/check_site.py:15-24` (`PAGES`, `NAV`)
- Modify: nav line in `site/index.html`, `site/desktop-destruction/index.html`, `site/zazoo/index.html`, `site/games/index.html`, `site/art/index.html`, `site/about/index.html`, `site/404.html`
- Modify: `site/sitemap.xml`
- Test: `tests/test_content.py`

**Interfaces:**
- Consumes: `check_site.check(site, pages=PAGES)`, `page(path)` in `tests/test_content.py`.
- Produces: page `/ai/` with `id="main"`; `NAV` = `["/#work", "/ai/", "/games/", "/art/", "/about/", "mailto:kyle.bowden@bittwisted.co.uk"]`.

- [ ] **Step 1: Write the failing tests** in `ContentTest`:

```python
    def test_ai_page_offer(self):
        html = page("ai/index.html")
        for needle in ("Algarve", "remote", "one-to-one", "workshop", "/zazoo/", "20 years"):
            self.assertIn(needle, html)
        self.assertEqual(len(re.findall(r"<li", html.split('<ol class="timeline">')[1].split("</ol>")[0])), 3)

    def test_ai_page_paid_not_free(self):
        html = page("ai/index.html")
        self.assertIn("get in touch for a price", html.lower())
        self.assertIsNone(re.search(r"\bfree\b", html, re.I))
        self.assertNotRegex(html, r"[£€$]\s?\d")

    def test_ai_page_no_third_party_brands(self):
        low = page("ai/index.html").lower()
        for name in ("openai", "openworks", "chatgpt"):
            self.assertNotIn(name, low)

    def test_ai_page_cta(self):
        self.assertIn('href="mailto:kyle.bowden@bittwisted.co.uk?subject=AI%20training"', page("ai/index.html"))
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_content -v` → the four new tests FAIL (FileNotFoundError).

- [ ] **Step 3: Update `PAGES` (add `"ai/index.html"` after `"index.html"`) and `NAV` (add `"/ai/"` after `"/#work"`) in `tools/check_site.py`.** Add `<a href="/ai/">/ai</a>` after the `/work` link in the nav of all seven existing pages. Add `<url><loc>https://bittwisted.co.uk/ai/</loc><lastmod>2026-11-29</lastmod></url>` after the home URL in `site/sitemap.xml`.

- [ ] **Step 4: Create `site/ai/index.html`** from the `site/about/index.html` shell (head, header with `/ai` as `aria-current="page"`, footer). Title `AI training | Bit Twisted`; canonical/og:url `https://bittwisted.co.uk/ai/`. Sections, existing classes only: `.hero` (label `// ai_training`, h1 with a `.hl` span, one-line pitch, `.actions` with `btn btn--solid` CTA `email_me()`); "How it works" as `<ol class="timeline">` with the three steps; "What we can work on" as `.tiles` of four non-link `<div class="tile">` items (the four example helps); formats and where (one-to-one, team workshops; Algarve in person, remote elsewhere) in `.prose`; "Why me" in `.prose` (20 years of software, Zazoo link); closing `.prose` with "get in touch for a price" and the CTA again.

- [ ] **Step 5: Run** `python3 -m unittest discover -s tests -v` and `python3 tools/check_site.py site` → all OK, checker prints nothing.

- [ ] **Step 6: Visual check.** Serve `python3 -m http.server -d site 8765`, screenshot `/ai/` and `/` at 1280 and 360 (method in `.superpowers/sdd/2026-11-28-bittwisted-website/page-context.md` → Visual verification). Nav wraps without horizontal scroll; non-link tiles show no arrow or hover. Fix anything broken.

- [ ] **Step 7: Commit**

```bash
git add site tools/check_site.py tests/test_content.py
git commit -m "feat(ai): AI training page, linked from the nav"
```

### Task 2: Home-page link to `/ai/`

**Files:**
- Modify: `site/index.html` (new section after the `.proof` strip, before `// about`)
- Test: `tests/test_content.py`

**Interfaces:**
- Consumes: page `/ai/` from Task 1.

- [ ] **Step 1: Write the failing test**

```python
    def test_home_links_ai_training(self):
        html = page("index.html")
        self.assertIn('id="ai"', html)
        section = html.split('id="ai"')[1].split("</section>")[0]
        self.assertIn('href="/ai/"', section)
        self.assertIn("Algarve", section)
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_content.ContentTest.test_home_links_ai_training -v` → FAIL.

- [ ] **Step 3: Add `<section id="ai">`** with label `/ai`, an h2, one sentence (hands-on AI help for small businesses, in the Algarve or remote), and `.tiles` holding one `<a class="tile" href="/ai/">` (`<strong>ai_training</strong><span>…</span>`).

- [ ] **Step 4: Run** the full suite and checker → OK, no output. Screenshot `/` at 1280 and 360.

- [ ] **Step 5: Commit**

```bash
git add site/index.html tests/test_content.py
git commit -m "feat(home): link to AI training"
```
