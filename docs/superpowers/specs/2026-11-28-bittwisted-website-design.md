# Bit Twisted website: design

Date: 2026-11-28
Owner: Kyle Bowden
Replaces: https://www.bittwisted.co.uk/ (Wix)

## Intent

The site is Kyle's personal profile under his company name, Bit Twisted Ltd. Its job is to leave a visitor (a CTO, hiring lead, collaborator or player) with one impression:

> This person builds things because they can't help it, teaches themselves whatever the next thing needs, and ships it.

Kyle values his personal work (games, art, the business he built) above his contract history. The site must make that the centre of gravity **without saying so**. Contract work (AstraZeneca, HMRC, Sky, The National Archives) appears as supporting proof that the creativity ships in serious places, not as the headline.

Source material (inspiration, not a 1:1 mapping):
- `docs/source/linkedin-profile-2026-11-28.md`: career history, skills, current Wix site content.
- `docs/source/personal-work-notes.md`: games, art, Zazoo, GitHub repos, core message.

## Goals

- Lead with creativity and self-learning, proven through real work rather than adjectives.
- Feature **Desktop Destruction** (coming soon on Steam) as the headline piece, with a wishlist link.
- Show **Zazoo Order** as a case study: built a venue, then built the software that runs it, with real results.
- Give art (drawing, sculpture) and 20 years of games their own space.
- Read as highly professional: fast, accessible, polished, consistent.
- The site itself is evidence of craft: hand-built, no template feel.

## Non-goals

- Not a CV or LinkedIn mirror. No full role-by-role history.
- No blog, CMS, analytics dashboard, or contact form backend.
- No services/pricing page.

## Anti-goals (failure even if it works)

- Reads as "generic contractor for hire" or a stock consultant template.
- Says outright that personal work matters more than client work.
- Claims skills or facts that aren't backed by the source notes (no invented dates, numbers, or clients).
- Heavy, slow, or broken without JavaScript.

## Constraints

- Static files only, hosted on **GitHub Pages**, served at **bittwisted.co.uk** (custom domain; DNS currently points at Wix).
- Personal GitHub account `kyle-bowden`. Git pushes use the SSH host alias `github-personal` (`github-personal:kyle-bowden/<repo>.git`). Do not use the `gh` CLI (it is the work account). PRs are opened in the browser.
- Repo: `/home/kyle-bowden/development/bittwisted` (not yet a git repo).

## Approaches considered

1. **Hand-written HTML/CSS, no build step. CHOSEN.** About six pages, zero dependencies, instant load, source is itself a craft piece. Same approach as the desktopdestruction.com site (`../desktop-doodler/site/`). Trade-off: header/footer duplicated per page, which is acceptable at this size.
2. **Astro static generator.** Components and Markdown project pages, built by a GitHub Action. Rejected: Node toolchain and dependency upkeep are more machinery than six pages need.
3. Eleventy / Hugo: same category as Astro with no extra benefit here. Dropped.

## Decided by Kyle

- **Positioning:** creativity and self-learning first; contract work as supporting proof.
- **Visual direction: "Workshop"** (option C from the mockups, kept in `.superpowers/brainstorm/`):
  - Dark base (`#101418`) with a faint blueprint grid (about 22px squares, lines `#1a2128`).
  - Monospace for labels, nav, metadata and small print (JetBrains Mono or similar); a heavy sans for headlines.
  - One highlighter accent, lime `#b6f36b`, used for the brand mark, status tags, the headline highlight and outline buttons.
  - Code-flavoured micro-copy (`/work`, `status: coming_soon(steam)`, `shipped_for: [...]`) used as **seasoning in labels only**. Body copy stays plain English.
  - Dashed-border "bench" panels for featured work; muted text `#8d9aa6`.
- **Build:** hand-written HTML/CSS, no build step, GitHub Pages.
- **Desktop Destruction:** gets a "Made by Bit Twisted" footer credit linking back (done: desktop-doodler PR #1, merged).

## Site structure

```
/                 Home
/desktop-destruction/   Featured game
/zazoo/           Zazoo Order case study
/games/           20 years of games (Pyramid Builder and others)
/art/             Drawing and sculpture
/about/           The story: the urge to get better
```

Each page uses the same header (brand `> bit_twisted`, nav `/work /games /art /about /contact`) and footer. `/contact` in the nav is a `mailto:kyle.bowden@bittwisted.co.uk` link plus LinkedIn and GitHub links, not a page. `/work` points to the home page's work section.

### Home (top to bottom)

1. **Hero:** builder statement. Mockup draft: "Always learning the next thing by building it." Subline: "kyle bowden: software · games · sculpture · 20 yrs and counting".
2. **Featured: Desktop Destruction.** Gameplay GIF, one-line pitch, `wishlist()` button to https://store.steampowered.com/app/5460370 and a link to its page. After launch, the label changes to "Buy on Steam".
3. **Work tiles:** Desktop Destruction, Zazoo Order, Games, Art. Each links to its page.
4. **Proof strip:** `shipped_for: [AstraZeneca, HMRC, Sky, The National Archives]` plus "20 years, two continents" (UK and South Africa). Kept compact.
5. **About teaser** linking to `/about/`.
6. **Contact:** email, LinkedIn, GitHub.

### Project pages (shared shape)

Each project page tells a short "what I had to learn to build this" story:
- What it is (one paragraph plus media).
- What I had to learn.
- What came out of it (results, links).

**Desktop Destruction:** destruction sandbox on your own desktop; six materials; 3D room behind the holes; Challenges and Sandbox modes. Links to https://desktopdestruction.com/ and Steam. Media can come from `../desktop-doodler/site/img/` (intro.gif, shot-1 … shot-6), which is Kyle's own work.

**Zazoo Order:** Kyle built a family venue in Almancil, Portugal, then built its QR table-ordering system (bar and kitchen screens, shared table tabs, happy-hour pricing, allergens, loyalty, play-park waivers). Results, quoted as on zazoo.fun/software for Aug to Nov 2026: 1,700+ orders, 4.98/5 from 43 ratings, 86% of phone orders from tables with a child in the play area. Link to https://zazoo.fun/software. **Media (my call):** screenshots of the software only (guest ordering on a phone, bar and kitchen screens), taken from zazoo.fun/software or the local `../zazoo` app. No venue photos that show customers or children.

**Games:** 20 years of game making. Pyramid Builder (https://kyle-bowden.github.io/pyramid_builder/) plus whatever Kyle supplies.

**Art:** sculpture gallery with short captions (drawings to be added when Kyle has photos). The sculpting story: he found he could sculpt by trying it. Images were pulled from the Wix "Artism" page into `assets/art/`:
- `sculpture-lizard-figure.jpg` (3456×4608): original character, blue-green reptile head with orange spines, red jumper, jeans, on a wood-slice base.
- `sculpture-vulture.jpg` (1080×1080): vulture bust with sculpted feathers and talons on a wood-slice base.
- `sculpture-minion.jpg` (3456×4608): fan sculpture of a Minion (Illumination's character). Kyle made it and it stays. Caption it as fan art of the character.
- Captions use title and material only ("polymer clay, painted" style), no invented years. Kyle can correct the materials.
- Dropped: a stock dark-wood wallpaper (wallpaperswide.com watermark) that was the Wix hero background. Not Kyle's work.

**Brand mark:** the Bit Twisted logo (`assets/brand/logo.jpg`, 512×512, black block creature with a barcode mouth) is redrawn as SVG and used as the site mark beside `> bit_twisted`, in light/lime on the dark workshop background, and as the favicon.

**Games page content:** Desktop Destruction and Pyramid Builder at launch, as a short list; it grows into a timeline when Kyle supplies more titles (name, year, one line, link/screenshot) in `assets/games/`.

**About:** the throughline. A software engineer at heart, an artist by mind; an urge to get better pulls him into each new craft. Career in brief (South Africa 2008 to 2015, then London; contracting via Equal Experts and directly), without a role list.

### Professional polish

- Semantic HTML, WCAG AA contrast, visible focus states, keyboard navigable, `prefers-reduced-motion` respected.
- Responsive down to 360px wide.
- Open Graph and Twitter meta per page, favicon, `sitemap.xml`, `robots.txt`, `404.html`.
- Images optimised (WebP/AVIF with fallbacks, explicit width/height), self-hosted fonts with `font-display: swap`.
- Works fully without JavaScript; any JS is progressive enhancement only.

## Deployment

- **Repo: `kyle-bowden/bittwisted`**, a project repo, *not* `kyle-bowden.github.io` (my call). A custom domain on the user-site repo would move existing project sites such as https://kyle-bowden.github.io/pyramid_builder/ under bittwisted.co.uk; a project repo leaves them alone. Remote: `github-personal:kyle-bowden/bittwisted.git`. Pages served from the repo (root or `/site`, builder's call).
- `CNAME` file containing `bittwisted.co.uk`.
- **DNS today (checked 2026-11-28):** nameservers are Wix (`ns4/ns5.wixdns.net`). Email `kyle.bowden@bittwisted.co.uk` runs on Microsoft 365 (MX `bittwisted-co-uk.mail.protection.outlook.com`). Apex A records and `www` point at Wix.
- **Go-live (Kyle does it, the README lists the steps):** in Wix's DNS settings, replace only the apex A records with GitHub Pages IPs (185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153) and set `www` CNAME to `kyle-bowden.github.io`. **Leave MX and any TXT/SPF/autodiscover records untouched** so email keeps working. Then enable HTTPS in Pages settings. Cancelling the Wix site plan must not cancel the domain or its DNS. Check that before cancelling.
- Add `.superpowers/` to `.gitignore`.

## Left to the builder

- Exact copy wording (within the voice above), and final headline choice.
- Fonts (licence-free, self-hosted) and exact type scale.
- Whether pages live at repo root or `/site`, and whether to add a small link/HTML checker like desktop-doodler's `tools/site/check_site.py`.
- Small touches that show craft (for example a subtle cursor or hover detail), within the no-JS-required rule.
