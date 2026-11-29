# AI training page: design

## Intent
Kyle offers paid, hands-on AI training that helps small businesses put AI to work. The page should get a business owner to email him. The model is OpenAI's OpenWorks (https://openai.com/openworks/), but this is Kyle's own offer: no OpenAI branding, no partnership claim.

## Goals
- A shareable page at `/ai/` that explains the offer and ends in an email.
- Reachable from the nav on every page and from a home-page tile.
- Fits the existing site: same shell, design system, checks and tests.

## Non-goals
- No prices, booking system, forms or JavaScript.
- No Portuguese translation (can come later).

## Anti-goals
- Implying OpenAI endorsement or OpenWorks membership.
- Reusing OpenWorks case-study figures, or inventing clients or results.
- Burying the creative work: the page sits beside it, it does not lead the home page.

## Content (allowed facts for this page)
- Audience: small businesses. In person in the Algarve; remote in the UK and anywhere else.
- Paid. Price on request: "get in touch for a price".
- Three steps: pick a task that matters to the business; work out together how AI can help and put it to work; build the skills so the team carries on alone.
- Formats: one-to-one sessions; team workshops.
- Example help (revised 2026-11-29, Kyle is not a marketer): streamlining everyday business-as-usual work to save time and money: admin and data entry, routine emails and enquiries, pulling details from invoices/orders/forms, building a small tool the team keeps using.
- Proof: existing allowed facts only (20 years of software; built and runs the Zazoo venue in the Algarve and wrote its software). No claim that Zazoo used AI.
- Added 2026-11-29 (Kyle, and LinkedIn): building AI systems for about the last two years. AstraZeneca (lead, Oct 2024 – Feb 2025): reusable backend and frontend components for AI systems such as RAG, cutting development time and cost of new AI solutions. Parloa (Apr 2025 – now): building agentic AI solutions. Link to LinkedIn for the full history.

## Approaches
1. **New `/ai/` page + nav link + home tile. Chosen.** Own URL to share and search for; same pattern as the project pages.
2. Home-page section only: no URL to share, pushes projects down.
3. Separate site/subdomain: double upkeep, loses the projects as proof.

## Decided
- Path `/ai/`; nav label `/ai`, placed after `/work`: `/work /ai /games /art /about /contact`.
- Nav change goes on every page, and in `NAV` in `tools/check_site.py`; `ai/index.html` joins `PAGES`; `sitemap.xml` gets the URL.
- CTA: `mailto:kyle.bowden@bittwisted.co.uk` with a subject line, labelled in the site's code style (e.g. `email_me()`).

## Left to the builder (Claude's calls)
- Exact copy within the facts above, in the site voice (plain, first person, short sentences).
- og:image: reuse an existing image rather than make a new one.
- Layout from existing classes (`.hero`, `.tiles`, `.stats`/`.timeline` for the steps, `.proof`); new CSS only if a component is missing.
