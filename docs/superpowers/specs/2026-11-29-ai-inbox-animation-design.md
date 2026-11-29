# AI page: inbox animation (design)

## Intent
Show, not tell, what AI does for everyday work: an inbox where AI reads each email, decides whether it is a **lead** or an **enquiry**, then re-sorts the inbox with leads first. A business owner should get it in one glance.

## Goals
- One animated example on `/ai/`, at the top of "Where it saves you time" (above the intro paragraph and tiles).
- Reads as a real inbox in the site's look (panel, mono labels, lime accent).
- Loops on its own; no interaction needed.

## Non-goals
- No interactivity, no real email data, no second example.

## Anti-goals
- JavaScript, anything loaded from another host, video or GIF.
- Text that reads as a real customer or a real result.

## Approaches
1. **Pure CSS keyframes. Chosen.** No script, real text, accessible; retiming means editing per-row delays.
2. Small deferred script (like the mockup): easier to tweak, adds the site's first script.
3. Video/GIF: heavy, blurry text, not readable by screen readers.

## Decided (from the mockup, option A)
- A `<figure>` panel labelled as an example: header bar `inbox (6)` and an AI status (`ai: reading…` → `ai: sorting` → `ai: done · 3 leads first`).
- Six made-up emails, in arrival order:
  1. Maria S. — "Can you **quote** for a **40-person** birthday in March?" → lead
  2. Tom — "Are you **open on Sundays**?" → enquiry
  3. Rio Catering — "Looking for a **supplier** for **12 weekly** orders" → lead
  4. Jo — "Is there **parking** nearby?" → enquiry
  5. Ana R. — "We'd like to **book** the whole space for a **wedding**" → lead
  6. Sam — "Is the menu **gluten-free**?" → enquiry
- Sequence (one loop, ~12 s): a highlight bar reads each row in turn and lights the bold words (lime for lead, blue for enquiry), the row's tag (`lead` / `enquiry`) appears; then rows slide so leads sit on top, a dashed divider shows `leads 3 · enquiries 3`; hold; fade and restart.
- `prefers-reduced-motion: reduce`: the loop still runs (owner's call, 2026-11-29, after seeing only the still on a desktop with animations off). The site-wide reduce rule skips the demo; everything else on the site still honours it. The base styles stay the finished state for anything that does not run animations.
- Screen readers: DOM keeps every email and its tag as text; a `<figcaption>` says it is an example of AI reading emails and putting leads first. Visual reordering uses `transform`, not DOM changes.
- Pause (WCAG 2.2.2, added 2026-11-29): a `pause` checkbox in the figcaption freezes the loop via `:has(:checked)`, no script.
- Works at 360px: subjects truncate with an ellipsis, no horizontal scroll.

## Left to the builder
- Exact keyframe timings and easing within the ~12 s loop.
- The enquiry colour (a blue that meets AA on the panel) as a new CSS token.
- Class names; new CSS goes in `site/css/style.css` as a small, token-based block.
