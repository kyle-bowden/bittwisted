# AI files demo (/ai/) design

**Intent:** a second example in "Where it saves you time": a messy downloads folder that AI renames and files into folders. It shows AI reading what a file is, not just moving it.

**Approved by the owner:** shown as a text sketch, with renaming ("rename them too, go").

## Behaviour

- It sits directly under the inbox demo, before the prose and tiles.
- It is the same kind of panel as the inbox demo:
  - pure CSS, a 12 s loop, always running (also under reduced motion: owner's call);
  - a pause checkbox (WCAG 2.2.2);
  - the base styles are the finished still.
- Bar: `downloads (6)` and a status that goes `ai: reading…` → `ai: sorting` → `ai: done · 6 filed` (short enough to stay on one line at 360px).
- Start: three empty folders (`invoices/`, `receipts/`, `photos/`) above six loose files with messy names.
- Reading: AI highlights each file in turn, about 0.9 s apart (same timing as the inbox demo). As it finishes each file:
  - the messy name crossfades to a clear name;
  - a `→ folder/` tag appears.
- Sorting: at the same point as the inbox sort (56.67% to 63.33%):
  - the rows slide (transform only) so each file sits under its folder, indented;
  - the tags fade out;
  - each folder's `empty` crossfades to `2 files`.
- The rows are a fixed height, so the box never changes size.
- Caption: "An example: AI reads each file, gives it a clear name and moves it into the right folder."

## Files (made-up examples)

| Messy name | Clear name | Folder |
|---|---|---|
| scan0003.pdf | rio-catering-mar.pdf | invoices/ |
| IMG_2041.jpg | terrace-sunset.jpg | photos/ |
| receipt.jpg | fuel-2026-03-14.jpg | receipts/ |
| Invoice (1).pdf | fresh-fish-co-apr.pdf | invoices/ |
| IMG_2042.jpg | birthday-setup.jpg | photos/ |
| receipt (2).jpg | ink-2026-03-20.jpg | receipts/ |

## Approaches

1. **Reuse the inbox demo's frame (chosen).**
   - The two demos share the frame, bar, status, caption, pause and reduce-motion rules through selector lists.
   - The files demo gets its own rows and keyframes.
2. **One generic `.demo` component.** It renames the inbox classes and their tests. That is churn for no visible gain.
3. **Script-driven.** The site has no JavaScript. Rejected.

## Left to the builder

Row height, the indent, and the folder and tag colours, within the existing palette.
