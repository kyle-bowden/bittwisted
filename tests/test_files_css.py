import re
import unittest
from pathlib import Path

from test_inbox_css import ANIMATION, CSS, rule, split_motion

HTML = Path("site/ai/index.html").read_text(encoding="utf-8")


def rows():
    """[(folder name or None, destination tag or None)] in DOM order."""
    ol = HTML.split('<ol class="files-demo__rows">')[1].split("</ol>")[0]
    out = []
    for li in re.findall(r"<li.*?</li>", ol):
        folder = re.search(r'class="files-demo__folder">([^<]+)<', li)
        to = re.search(r'class="tag files-demo__to">([^<]+)<', li)
        out.append((folder and folder.group(1), to and to.group(1)))
    return out


def shifts():
    found = dict(re.findall(r"\.files-demo__row:nth-child\((\d+)\)\s*\{\s*--shift:\s*(-?\d+);", CSS))
    return [int(found.get(str(n), "nan")) for n in range(1, len(rows()) + 1)]


class FilesCssTest(unittest.TestCase):
    def setUp(self):
        self.still, self.motion = split_motion(CSS)

    def test_files_demo_shifts_file_each_under_its_folder(self):
        r, s = rows(), shifts()
        final = [i + d for i, d in enumerate(s)]
        self.assertEqual(sorted(final), list(range(len(r))))
        for i, (folder, _) in enumerate(r):
            if folder:
                under = sorted(final[j] for j, (_, to) in enumerate(r) if to == folder)
                self.assertEqual(under, [final[i] + 1, final[i] + 2], folder)

    def test_files_keyframes_defined(self):
        used = set()
        for decl in ANIMATION.findall(CSS):
            used.update(re.findall(r"(?<![\w-])files-[\w-]+", decl))
        self.assertIn("files-sort", used)
        for name in used:
            self.assertRegex(CSS, r"@keyframes\s+%s\s*\{" % re.escape(name))

    def test_files_rows_read_on_the_inbox_timing(self):
        # Folders only sort; file N reads on the inbox's row-N timing.
        for n in range(1, 4):
            self.assertRegex(CSS, r"\.files-demo__row:nth-child\(%d\)\s*\{\s*animation-name:\s*files-sort;" % n)
        for n in range(4, 10):
            self.assertRegex(CSS, r"\.files-demo__row:nth-child\(%d\)\s*\{\s*animation-name:\s*inbox-row-%d,\s*files-sort;"
                             % (n, n - 3))

    def test_files_loop_is_12s(self):
        self.assertRegex(CSS, r"--files-loop:\s*12s;")

    def test_files_sort_uses_transform(self):
        body = CSS.split("@keyframes files-sort")[1].split("@keyframes")[0]
        self.assertIn("transform", body)
        self.assertIn("--sorted", body)
        self.assertNotIn("top:", body)

    def test_files_demo_animates_under_reduced_motion(self):
        self.assertNotIn("files-", self.motion)
        self.assertRegex(self.still, r"animation[^;]*\bfiles-sort\b")
        reduce = CSS.split("@media (prefers-reduced-motion: reduce)")[1]
        self.assertIn(":not(.files-demo *)", reduce.split("{")[1])

    def test_files_pause_stops_every_animation(self):
        self.assertRegex(CSS, r"\.files-demo:has\(\.files-demo__pause :checked\) \*\s*\{"
                              r"[^}]*animation-play-state:\s*paused")

    def test_paused_rows_stay_visible(self):
        # Pausing inside the loop-boundary fade must not leave a blank panel.
        # !important beats the running animation but keeps it in sync on resume.
        for demo in ("inbox", "files"):
            self.assertRegex(CSS, r"\.%s-demo:has\(\.%s-demo__pause :checked\) \.%s-demo__rows\s*\{"
                                  r"[^}]*opacity:\s*1 !important" % (demo, demo, demo))

    def test_visually_hidden_helper(self):
        body = rule(CSS, ".visually-hidden")
        for decl in ("position: absolute", "width: 1px", "height: 1px", "overflow: hidden",
                     "clip-path: inset(50%)", "white-space: nowrap"):
            self.assertIn(decl, body)

    def test_files_finished_still(self):
        row = rule(self.still, ".files-demo__row")
        self.assertRegex(row, r"--read:\s*0;")
        self.assertRegex(row, r"--done:\s*1;")
        self.assertRegex(row, r"--sorted:\s*1;")
        self.assertRegex(row, r"transform:[^;]*var\(--shift\)")
        self.assertRegex(CSS, r"@property --sorted\s*\{[^}]*initial-value:\s*1;")

    def test_files_names_truncate(self):
        # Fixed-height rows: a wrapped name spills into the next row.
        names = rule(CSS, ".files-demo__folder,\n.files-demo__old,\n.files-demo__new")
        for decl in ("text-overflow: ellipsis", "white-space: nowrap", "overflow: hidden"):
            self.assertIn(decl, names)

    def test_files_rows_are_opaque(self):
        self.assertRegex(rule(self.still, ".files-demo__row"),
                         r"background-color:[^;]*var\(--panel\)\)")


if __name__ == "__main__":
    unittest.main()
