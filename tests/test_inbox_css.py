import re
import unittest
from pathlib import Path

CSS = Path("site/css/style.css").read_text(encoding="utf-8")
MOTION = "@media (prefers-reduced-motion: no-preference)"


def split_motion(css):
    """(css without the no-preference motion blocks, the text of those blocks)."""
    rest, blocks, i = [], [], 0
    while True:
        start = css.find(MOTION, i)
        if start < 0:
            rest.append(css[i:])
            return "".join(rest), "".join(blocks)
        rest.append(css[i:start])
        depth, j = 0, css.index("{", start)
        while True:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        blocks.append(css[start:j + 1])
        i = j + 1


def rule(css, selector):
    """Body of the first rule whose selector list is exactly `selector`."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    m = re.search(r"(?:\A|\})\s*" + re.escape(selector) + r"\s*\{([^}]*)\}", css)
    return m.group(1) if m else ""


ANIMATION = re.compile(r"animation(?:-name)?\s*:([^;]*);")


class InboxCssTest(unittest.TestCase):
    def setUp(self):
        self.still, self.motion = split_motion(CSS)

    def test_inbox_animates_even_with_reduced_motion(self):
        # Owner's call: the demo always loops. Its animations sit outside any
        # motion query, and the site-wide reduce rule skips the demo.
        self.assertNotIn("inbox-", self.motion)
        for name in ["inbox-sort", "inbox-fade"] + ["inbox-row-%d" % n for n in range(1, 7)]:
            self.assertRegex(self.still, r"animation[^;]*\b%s\b" % name)
        reduce = CSS.split("@media (prefers-reduced-motion: reduce)")[1]
        selector = reduce.split("{")[1]
        self.assertIn(":not(.inbox-demo *)", selector)

    def test_inbox_keyframes_defined(self):
        used = set()
        for decl in ANIMATION.findall(CSS):
            used.update(re.findall(r"(?<![\w-])inbox-[\w-]+", decl))
        self.assertTrue(used)
        for name in used:
            self.assertRegex(CSS, r"@keyframes\s+%s\s*\{" % re.escape(name))

    def test_inbox_loop_is_12s(self):
        self.assertRegex(CSS, r"--inbox-loop:\s*12s;")

    def test_inbox_sort_uses_transform(self):
        body = CSS.split("@keyframes inbox-sort")[1].split("@keyframes")[0]
        self.assertIn("transform", body)
        self.assertNotIn("top:", body)

    def test_inbox_still_shows_finished_state(self):
        row = rule(self.still, ".inbox-demo__row")
        self.assertRegex(row, r"--done:\s*1;")
        self.assertRegex(row, r"--mark:\s*1;")
        self.assertRegex(row, r"transform:[^;]*var\(--shift\)")

    def test_inbox_subjects_truncate(self):
        subj = rule(CSS, ".inbox-demo__subj")
        for decl in ("text-overflow: ellipsis", "white-space: nowrap", "overflow: hidden"):
            self.assertIn(decl, subj)

    def test_inbox_divider_paints_above_rows(self):
        # Rows are transformed, so a plain <p> divider paints under their borders.
        div = rule(CSS, ".inbox-demo__divider")
        self.assertIn("position: relative", div)
        self.assertRegex(div, r"z-index:\s*[1-9]")

    def test_inbox_rows_are_opaque(self):
        # Rows cross while sorting; see-through rows print text over text.
        self.assertRegex(rule(self.still, ".inbox-demo__row"),
                         r"background-color:[^;]*var\(--panel\)\)")

    def test_inbox_senders_truncate(self):
        # Rows have a fixed height; a wrapped sender spills into the next row.
        sender = rule(CSS, ".inbox-demo__from")
        for decl in ("text-overflow: ellipsis", "white-space: nowrap", "overflow: hidden"):
            self.assertIn(decl, sender)

    def test_inbox_pause_stops_every_animation(self):
        self.assertRegex(CSS, r"\.inbox-demo:has\(\.inbox-demo__pause :checked\) \*\s*\{"
                              r"[^}]*animation-play-state:\s*paused")


if __name__ == "__main__":
    unittest.main()
