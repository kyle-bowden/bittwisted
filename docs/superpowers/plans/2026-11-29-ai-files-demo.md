# AI Files Demo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** A second pure-CSS demo on /ai/. A messy downloads folder is renamed and filed by AI.

**Architecture:**
- The markup is a `<figure class="files-demo">` under the inbox demo.
- The CSS is a new "Files demo" block that shares the inbox frame rules through selector lists.
- The rows slide with `translateY(var(--shift) * var(--row-h))`.
- Registered custom properties drive the highlight (`--read`), the rename and tag (`--done`), and the post-sort state (`--sorted`).

**Tech Stack:** static HTML and CSS; Python unittest.

**Spec:** `docs/superpowers/specs/2026-11-29-ai-files-demo-design.md`

## Global Constraints

- No JavaScript.
- 12 s loop.
- Always animates, also under reduced motion.
- Pause checkbox in the figcaption.
- The base styles are the finished still.
- Transform-only movement.
- Fixed row height.
- File names and folders exactly as in the spec table.

## Review Focus

- Every file lands directly under its own folder: the shifts are a permutation of 0..8.
- A 360px viewport and 200% zoom: long names truncate and never wrap or overflow.
- Pausing stops every files-demo animation, not just the inbox's.
- The reduce-motion rule does not freeze the files demo.
- Screen readers get a sensible list: the bar is aria-hidden, and the empty-folder text is aria-hidden.

### Task 1: Markup

**Files:** Modify `site/ai/index.html`, `tests/test_content.py`.

- [ ] **Step 1: Write the failing test** `test_ai_files_demo`. In the `/examples` slice:
  - `files-demo` comes after `inbox-demo` and before `class="prose"`;
  - the rows `<ol>` has 9 `<li`;
  - folder names in order: `invoices/`, `receipts/`, `photos/`;
  - old names, new names and tags in the spec's order;
  - the bar is aria-hidden;
  - the caption contains "example" and "folder";
  - the caption has the pause label.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3:** Add the figure.
- [ ] **Step 4:** Run the suite. Expected: OK.

### Task 2: CSS

**Files:** Modify `site/css/style.css`. Create `tests/test_files_css.py`.

- [ ] **Step 1: Write the failing tests:**
  - `test_files_demo_shifts_file_each_under_its_folder`: parse the HTML tags and the CSS `--shift` per nth-child. Assert that the final positions are a permutation of 0..8, and that each file's final slot is under its tag's folder.
  - `test_files_keyframes_defined`
  - `test_files_loop_is_12s`
  - `test_files_demo_animates_under_reduced_motion`
  - `test_files_pause_stops_every_animation`
  - `test_files_finished_still`: the base row has `--done: 1` and `--sorted: 1`.
  - `test_files_names_truncate`
  - `test_files_rows_are_opaque`
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Add the CSS block, and extend the shared selectors and the reduce rule.
- [ ] **Step 4:** Run the suite and `check_site`. Expected: OK, with no output from `check_site`.
- [ ] **Step 5:** Check in the browser at 1280px and 360px: screenshot mid-read, mid-sort and the end.
