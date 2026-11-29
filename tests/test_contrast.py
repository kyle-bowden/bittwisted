import re
import unittest
from pathlib import Path

STYLE = Path("site/css/style.css")

PAIRS = [
    ("--text", "--bg"),
    ("--muted", "--bg"),
    ("--accent", "--bg"),
    ("--text", "--panel"),
    ("--muted", "--panel"),
    ("--accent", "--panel"),
    ("--blue", "--panel"),
]


def root_vars(css):
    """Custom properties declared in the first `:root { ... }` block of `css`."""
    block = re.search(r":root\s*\{([^}]*)\}", css)
    if not block:
        return {}
    return dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+?)\s*;", block.group(1)))


def luminance(hex_colour):
    """WCAG relative luminance of a `#rrggbb` colour."""
    h = hex_colour.lstrip("#")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


class ContrastTest(unittest.TestCase):
    def test_helpers(self):
        self.assertAlmostEqual(ratio("#000000", "#ffffff"), 21.0, places=2)
        self.assertEqual(
            root_vars(":root { --a: #101418; --b:#fff ; }"), {"--a": "#101418", "--b": "#fff"}
        )

    def test_palette_pairs_meet_aa(self):
        palette = root_vars(STYLE.read_text())
        for fg, bg in PAIRS:
            with self.subTest(fg=fg, bg=bg):
                self.assertIn(fg, palette)
                self.assertIn(bg, palette)
                self.assertRegex(palette[fg], r"^#[0-9a-fA-F]{6}$")
                self.assertRegex(palette[bg], r"^#[0-9a-fA-F]{6}$")
                r = ratio(palette[fg], palette[bg])
                self.assertGreaterEqual(r, 4.5, "%s on %s is %.2f:1" % (fg, bg, r))


if __name__ == "__main__":
    unittest.main()
