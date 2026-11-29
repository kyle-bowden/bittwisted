import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, "tools")
import check_site  # noqa: E402

PAGES = ["index.html", "games/index.html"]

META = {
    "description": '<meta name="description" content="d">',
    "og:title": '<meta property="og:title" content="t">',
    "og:description": '<meta property="og:description" content="d">',
    "og:image": '<meta property="og:image" content="/img/og.png">',
    "twitter:card": '<meta name="twitter:card" content="summary_large_image">',
    "canonical": '<link rel="canonical" href="https://bittwisted.co.uk/">',
    "og:url": '<meta property="og:url" content="https://bittwisted.co.uk/">',
}


def page(head_extra="", body_extra="", meta=None, h1="<h1>Hi</h1>", nav=None, skip=True):
    meta = META if meta is None else meta
    nav = check_site.NAV if nav is None else nav
    links = "".join('<a href="%s">x</a>' % href for href in nav)
    skip_link = '<a href="#main">Skip</a>' if skip else ""
    return (
        '<!doctype html><html lang="en"><head><title>T</title>'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        + "".join(meta.values())
        + head_extra
        + "</head><body>"
        + skip_link
        + "<nav>%s</nav>" % links
        + '<main id="main">%s%s</main></body></html>' % (h1, body_extra)
    )


class CheckSiteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.site = Path(self.tmp)
        (self.site / "img").mkdir()
        (self.site / "css").mkdir()
        (self.site / "img" / "og.png").write_bytes(b"x" * 100)
        self.write_pages()
        for extra in ("ai", "art", "about"):  # (nav targets outside the 2-page list)
            (self.site / extra).mkdir()
            (self.site / extra / "index.html").write_text("", encoding="utf-8")

    def write_pages(self, **kwargs):
        for name in PAGES:
            target = self.site / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page(**kwargs), encoding="utf-8")

    def problems(self):
        return check_site.check(self.site, PAGES)

    def assertRule(self, rule):
        found = self.problems()
        self.assertTrue(any(p.startswith(rule + ": ") for p in found), "%s not in %s" % (rule, found))

    def test_valid_site_passes(self):
        self.assertEqual(self.problems(), [])

    def test_problem_format(self):
        (self.site / "games" / "index.html").unlink()
        self.assertIn("missing-page: games/index.html: not found", self.problems())

    def test_missing_page(self):
        (self.site / "games" / "index.html").unlink()
        self.assertRule("missing-page")

    def test_broken_internal_link_or_image(self):
        self.write_pages(body_extra='<a href="/nope/">n</a>')
        self.assertRule("broken-link")
        self.write_pages(body_extra='<img src="/img/nope.webp" alt="" width="1" height="1">')
        self.assertRule("broken-link")

    def test_root_relative_dir_link_resolves_to_index(self):
        self.write_pages(body_extra='<a href="/games/">g</a><a href="/games/#x?y=1">g</a>')
        self.assertEqual(self.problems(), [])

    def test_external_load(self):
        for extra in (
            '<img src="https://x.com/a.png" alt="" width="1" height="1">',
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css?family=X">',
            '<script src="//cdn.example.com/a.js" defer></script>',
        ):
            self.write_pages(head_extra=extra)
            self.assertRule("external-load")
        self.write_pages()
        (self.site / "css" / "style.css").write_text("a{background:url(https://x.com/a.png)}")
        self.assertRule("external-load")

    def test_external_anchor_ok(self):
        self.write_pages(body_extra='<a href="https://store.steampowered.com/app/5460370">s</a>')
        self.assertEqual(self.problems(), [])

    def test_missing_meta(self):
        for key in META:
            meta = {k: v for k, v in META.items() if k != key}
            self.write_pages(meta=meta)
            self.assertRule("missing-meta")

    def test_404_exempt_from_canonical_and_og_url(self):
        meta = {k: v for k, v in META.items() if k not in ("canonical", "og:url")}
        (self.site / "404.html").write_text(page(meta=meta), encoding="utf-8")
        self.assertEqual(check_site.check(self.site, ["404.html"]), [])
        self.write_pages(meta=meta)  # other pages are not exempt
        self.assertIn("missing-meta: index.html: canonical", self.problems())
        self.assertIn("missing-meta: index.html: og:url", self.problems())
        for key in ("description", "og:title", "og:description", "og:image", "twitter:card"):
            rest = {k: v for k, v in meta.items() if k != key}
            (self.site / "404.html").write_text(page(meta=rest), encoding="utf-8")
            self.assertIn("missing-meta: 404.html: %s" % key, check_site.check(self.site, ["404.html"]))

    def test_og_image_must_exist(self):
        (self.site / "img" / "og.png").unlink()
        self.assertRule("broken-link")

    def test_og_image_absolute_host_is_internal(self):
        meta = dict(META, **{"og:image": '<meta property="og:image" content="https://bittwisted.co.uk/img/og.png">'})
        self.write_pages(meta=meta)
        self.assertEqual(self.problems(), [])

    def test_img_needs_alt_and_size(self):
        for tag in ('<img src="/img/og.png" width="1" height="1">',
                    '<img src="/img/og.png" alt="" height="1">',
                    '<img src="/img/og.png" alt="" width="1">'):
            self.write_pages(body_extra=tag)
            self.assertRule("img-attrs")

    def test_one_h1(self):
        self.write_pages(h1="")
        self.assertRule("h1-count")
        self.write_pages(h1="<h1>a</h1><h1>b</h1>")
        self.assertRule("h1-count")

    def test_nav_incomplete(self):
        self.write_pages(nav=check_site.NAV[:-1])
        self.assertRule("nav-incomplete")

    def test_missing_skip_link(self):
        self.write_pages(skip=False)
        self.assertRule("missing-skip-link")

    def test_image_too_heavy(self):
        (self.site / "img" / "big.webp").write_bytes(b"x" * 400 * 1024)
        self.write_pages(body_extra='<img src="/img/big.webp" alt="" width="1" height="1">')
        self.assertRule("image-too-heavy")

    def test_heavy_og_image_and_css_image(self):
        (self.site / "img" / "og.png").write_bytes(b"x" * 400 * 1024)
        self.assertRule("image-too-heavy")
        (self.site / "img" / "og.png").write_bytes(b"x")
        (self.site / "img" / "bg.jpg").write_bytes(b"x" * 400 * 1024)
        (self.site / "css" / "style.css").write_text("a{background:url(../img/bg.jpg)}")
        self.assertRule("image-too-heavy")

    def gif_page(self, size):
        (self.site / "img" / "a.gif").write_bytes(b"x" * size)
        still = '<source media="(prefers-reduced-motion: reduce)" srcset="/img/og.png">'
        self.write_pages(body_extra='<picture>%s<img src="/img/a.gif" alt="" width="1" height="1"></picture>' % still)

    def test_gif_limit(self):
        self.gif_page(2 * 1024 * 1024)
        self.assertEqual(self.problems(), [])
        self.gif_page(4 * 1024 * 1024)
        self.assertRule("image-too-heavy")

    def webp(self, size, animated):
        """A WebP of `size` bytes whose VP8X header does (or not) flag animation."""
        flags = b"\x02" if animated else b"\x00"
        head = b"RIFF" + (size - 8).to_bytes(4, "little") + b"WEBP" + b"VP8X" + (10).to_bytes(4, "little") + flags
        (self.site / "img" / "a.webp").write_bytes(head + b"x" * (size - len(head)))
        self.write_pages(body_extra='<picture><source type="image/webp" srcset="/img/a.webp">'
                                    '<img src="/img/og.png" alt="" width="1" height="1"></picture>')

    def test_animated_webp_gets_gif_limit(self):
        self.webp(2 * 1024 * 1024, animated=True)
        self.assertEqual(self.problems(), [])
        self.webp(4 * 1024 * 1024, animated=True)
        self.assertRule("image-too-heavy")
        self.webp(400 * 1024, animated=False)
        self.assertRule("image-too-heavy")

    def test_gif_needs_still(self):
        (self.site / "img" / "a.gif").write_bytes(b"x")
        self.write_pages(body_extra='<img src="/img/a.gif" alt="" width="1" height="1">')
        self.assertRule("gif-needs-still")
        self.write_pages(body_extra='<picture><source media="(min-width: 10px)" srcset="/img/og.png">'
                                    '<img src="/img/a.gif" alt="" width="1" height="1"></picture>')
        self.assertRule("gif-needs-still")
        self.write_pages(body_extra='<picture><source media="(prefers-reduced-motion: no-preference)" srcset="/img/og.png">'
                                    '<img src="/img/a.gif" alt="" width="1" height="1"></picture>')
        self.assertRule("gif-needs-still")

    def test_script_must_defer(self):
        (self.site / "js").mkdir()
        (self.site / "js" / "a.js").write_text("")
        self.write_pages(head_extra='<script src="/js/a.js"></script>')
        self.assertRule("script-not-deferred")
        self.write_pages(head_extra='<script src="/js/a.js" defer></script>')
        self.assertEqual(self.problems(), [])

    def test_main_returns_exit_codes(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(check_site.main(["check_site.py", str(self.site)]), 1)  # default PAGES missing
        self.assertIn("missing-page: zazoo/index.html: not found", out.getvalue())
        for name in check_site.PAGES:
            target = self.site / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page(), encoding="utf-8")
        with contextlib.redirect_stdout(out):
            self.assertEqual(check_site.main(["check_site.py", str(self.site)]), 0)


if __name__ == "__main__":
    unittest.main()
