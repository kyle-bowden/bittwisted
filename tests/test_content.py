import sys
import unittest
from pathlib import Path

sys.path.insert(0, "tools")
import check_site  # noqa: E402

BUILT = ["index.html", "desktop-destruction/index.html"]
PENDING = {"/games/", "/art/", "/about/", "/zazoo/"}


def page(path: str) -> str:
    return (Path("site") / path).read_text(encoding="utf-8")


class ContentTest(unittest.TestCase):
    def test_whole_site_checks_clean(self):
        # Links to pages from later tasks are not broken yet; Task 8 removes this filter.
        problems = [
            p for p in check_site.check(Path("site"), BUILT)
            if not (p.startswith("broken-link") and p.rsplit(": ", 1)[1] in PENDING)
        ]
        self.assertEqual(problems, [])

    def test_home_features_desktop_destruction(self):
        html = page("index.html")
        self.assertIn("https://store.steampowered.com/app/5460370", html)
        self.assertIn("/desktop-destruction/", html)
        self.assertIn("coming_soon(steam)", html)

    def test_home_work_section(self):
        html = page("index.html")
        self.assertIn('id="work"', html)
        for href in ("/desktop-destruction/", "/zazoo/", "/games/", "/art/"):
            self.assertIn('href="%s"' % href, html)

    def test_home_proof_strip(self):
        html = page("index.html")
        for name in ("AstraZeneca", "HMRC", "Sky", "The National Archives"):
            self.assertIn(name, html)

    def test_dd_page(self):
        html = page("desktop-destruction/index.html")
        self.assertIn("https://store.steampowered.com/app/5460370", html)
        self.assertIn("https://desktopdestruction.com/", html)
        low = html.lower()
        for material in "glass wood metal paper concrete flesh".split():
            self.assertIn(material, low)
        self.assertIn("Sandbox", html)
        self.assertIn("Challenges", html)
        self.assertGreaterEqual(html.count('<img'), 3)
        self.assertGreaterEqual(len(__import__("re").findall(r'<img[^>]+src="/img/dd/', html)), 3)


if __name__ == "__main__":
    unittest.main()
