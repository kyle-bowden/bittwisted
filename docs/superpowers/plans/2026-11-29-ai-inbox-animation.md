# AI inbox animation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A pure-CSS looping inbox on `/ai/` where AI reads six emails, tags each `lead` or `enquiry`, and re-sorts leads to the top.

**Architecture:** Static markup in `site/ai/index.html` (a `<figure>` with an `<ol>` of six emails, tags as text). CSS in `site/css/style.css`: the base styles ARE the finished, sorted still; all animation lives inside `@media (prefers-reduced-motion: no-preference)`. Per-row timing uses six small keyframes animating registered custom properties `--mark` and `--done`; sorting is one shared keyframe using `transform: translateY(calc(var(--shift) * var(--row-h)))`.

**Tech Stack:** HTML, CSS (`@property`, keyframes), Python `unittest` tests, `tools/check_site.py`.

**Spec:** `docs/superpowers/specs/2026-11-29-ai-inbox-animation-design.md`

## Global Constraints

- No JavaScript, no external loads, no video/GIF.
- `prefers-reduced-motion: reduce` → no animation, finished state shown (tags, leads first, divider).
- Reorder with `transform` only; DOM order stays arrival order.
- 360px wide: no horizontal scroll; subjects truncate with an ellipsis.
- Code-style strings only in `.label` / `.tag` text.
- Loop about 12 s.
- New enquiry colour token `--blue: #7cc4ff`, must be ≥ 4.5:1 on `--panel`.
- Six emails, order, key words and results exactly as the spec lists.
- Tests: `python3 -m unittest discover -s tests` and `python3 tools/check_site.py site` (no output).

## Review Focus

1. Reduced motion: the site-wide reduce rule shortens animations to 0.01ms; if any inbox animation were declared outside the no-preference block the still could land unsorted. Pinned by `test_inbox_animates_only_with_motion_allowed`.
2. Browsers without `@property`: tags and marks must still show in the still. Pinned by `test_inbox_still_shows_finished_state` (base rule sets `--done: 1` and `--mark: 1`).
3. "gluten-free" trips the existing `\bfree\b` paid-not-free test; that test must still reject "free" training wording. Pinned in Task 1.
4. Screen readers: each email and its tag read in arrival order; bar and divider hidden. Pinned by `test_ai_inbox_demo_emails`.
5. 360px overflow: checked in the browser in Task 2 (ellipsis rule pinned by `test_inbox_subjects_truncate`).

---

### Task 1: Inbox markup on /ai/

**Files:**
- Modify: `site/ai/index.html` (examples section)
- Test: `tests/test_content.py`

**Interfaces:**
- Produces: classes `inbox-demo`, `inbox-demo__bar`, `inbox-demo__status`, `inbox-demo__rows`, `inbox-demo__row`, `inbox-demo__from`, `inbox-demo__subj`, `inbox-demo__divider`, `tag tag--enquiry`; status spans in order reading/sorting/done.

- [ ] **Step 1: Write the failing tests**

`test_ai_inbox_demo_emails`: in the `/examples` slice, `class="inbox-demo"` appears before `class="prose"`; the `<ol class="inbox-demo__rows">` has 6 `<li`; senders in order `Maria S.`, `Tom`, `Rio Catering`, `Jo`, `Ana R.`, `Sam`; tag texts in order `lead, enquiry, lead, enquiry, lead, enquiry`; 9 `<mark>`; the bar and divider carry `aria-hidden="true"`; `<figcaption>` contains `example` and `made up`.

Change `test_ai_page_paid_not_free` regex to `(?<!gluten-)\bfree\b` and add `test_free_check_still_catches_free_training`: the same regex matches `"free training"` and not `"gluten-free"`.

- [ ] **Step 2: Run** `python3 -m unittest tests.test_content -v` — Expected: `test_ai_inbox_demo_emails` FAIL (no figure).

- [ ] **Step 3: Add the figure** at the top of the `/examples` section, after the h2:

```html
<figure class="inbox-demo">
  <div class="inbox-demo__bar" aria-hidden="true"><span class="label">inbox (6)</span><span class="inbox-demo__status"><span class="tag">ai: reading…</span><span class="tag">ai: sorting</span><span class="tag">ai: done · 3 leads first</span></span></div>
  <ol class="inbox-demo__rows">
    <li class="inbox-demo__row"><span class="inbox-demo__from">Maria S.</span><span class="inbox-demo__subj">Can you <mark>quote</mark> for a <mark>40-person</mark> birthday in March?</span><span class="tag">lead</span></li>
    … Tom / Rio Catering / Jo / Ana R. / Sam, enquiry rows add class `is-enquiry` and tag `tag tag--enquiry` …
  </ol>
  <p class="inbox-demo__divider label" aria-hidden="true">leads 3 · enquiries 3</p>
  <figcaption>An example: AI reads each email, tags it as a lead or an enquiry, and puts the leads first. The emails are made up.</figcaption>
</figure>
```

- [ ] **Step 4: Run** full suite + checker — Expected: OK, no checker output.

- [ ] **Step 5: Commit** `feat(ai): inbox example markup`

### Task 2: Inbox styles and animation

**Files:**
- Modify: `site/css/style.css` (`--blue` token in `:root`; new "Inbox demo" block before "Small screens")
- Test: `tests/test_contrast.py` (PAIRS), new `tests/test_inbox_css.py`

**Interfaces:**
- Consumes: Task 1 classes.

- [ ] **Step 1: Write the failing tests**

`test_contrast.PAIRS` += `("--blue", "--panel")`, `("--accent", "--panel")`.
`tests/test_inbox_css.py`:
- `test_inbox_animates_only_with_motion_allowed`: remove every `@media (prefers-reduced-motion: no-preference) { … }` block (brace-matched); the rest contains no `animation` declaration naming `inbox-`; the removed block names `inbox-sort`, `inbox-fade`, and `inbox-row-1` … `inbox-row-6`.
- `test_inbox_keyframes_defined`: every `inbox-*` name used in an `animation` declaration has an `@keyframes` of that name.
- `test_inbox_loop_is_12s`: `--inbox-loop: 12s` declared.
- `test_inbox_sort_uses_transform`: `@keyframes inbox-sort` body contains `transform` and not `top:`.
- `test_inbox_still_shows_finished_state`: outside the motion block, the `.inbox-demo__row` rule sets `--done: 1`, `--mark: 1` and a `transform` using `var(--shift)`.
- `test_inbox_subjects_truncate`: the `.inbox-demo__subj` rule has `text-overflow: ellipsis`, `white-space: nowrap`, `overflow: hidden`.

- [ ] **Step 2: Run** `python3 -m unittest tests.test_inbox_css tests.test_contrast -v` — Expected: FAIL (no rules, no `--blue`).

- [ ] **Step 3: Write the CSS.** Row height `--row-h: 3.375rem`; shifts by arrival index 1–6: `0, 2, -1, 1, -2, 0`. Timeline (12 s): rows fade in 0–4%; row i (0-based) reads from `(0.8 + 0.9i) s` for 0.8 s (row background `--accent-wash` + inset 3px `--accent` bar, `--mark` 0→1 at read start), `--done` 0→1 over the next 0.2 s; sort 56.67–63.33%; divider and "done" status in at 63.33–66.67%; everything fades 93–97%. Marks: `color-mix(in srgb, var(--accent|--blue) calc(var(--mark) * 18%), transparent)`. Tag: `opacity: var(--done)`.

- [ ] **Step 4: Run** full suite + checker — Expected: OK, no output. Browser: `/ai/` at 360px has no horizontal scroll; reduced-motion emulation shows the sorted still; with motion the loop runs.

- [ ] **Step 5: Commit** `feat(ai): animate the inbox example in CSS`
