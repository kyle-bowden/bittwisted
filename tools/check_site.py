"""The site's gate: every page there, every link and picture inside the site
found, nothing loaded from another host, pages carrying their meta, nav and
skip link, pictures sized and light, animated GIFs given a still, scripts
deferred.

Usage: python3 tools/check_site.py [site_dir]  (exit 1: the problems, a line each)
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

PAGES = [
    "index.html",
    "ai/index.html",
    "desktop-destruction/index.html",
    "zazoo/index.html",
    "games/index.html",
    "art/index.html",
    "about/index.html",
    "404.html",
]
NAV = ["/#work", "/ai/", "/games/", "/art/", "/about/", "mailto:kyle.bowden@bittwisted.co.uk"]

HOST = "bittwisted.co.uk"
MAX_IMAGE = 350 * 1024
MAX_GIF = 3 * 1024 * 1024  # animated pictures: GIF, animated WebP
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".svg"}
CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]+?)['\"]?\s*\)")
NON_FILE = ("mailto:", "tel:", "data:", "javascript:")
REDUCED_MOTION = re.compile(r"prefers-reduced-motion\s*:\s*reduce\b")
META_KEYS = ("description", "og:title", "og:description", "og:image", "twitter:card", "canonical", "og:url")
NOT_FOUND = "404.html"  # never indexed or shared: no canonical, no og:url


class _Page(HTMLParser):
    """What a page links to, loads and declares."""

    def __init__(self):
        super().__init__()
        self.links = []  # <a href>: may lead out
        self.loads = []  # what the page loads: must stay inside
        self.images = []  # pictures it uses, for their weight
        self.meta = set()
        self.nav = []
        self.styles = []
        self.h1 = 0
        self.title = False
        self.skip_link = False
        self.main = False
        self.problems = []  # (rule, detail)
        self._nav = 0
        self._title = False
        self._style = False
        self._pictures = []  # per open <picture>: has a reduced-motion source

    def _srcset(self, value):
        return [c.split()[0] for c in (value or "").split(",") if c.strip()]

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "nav":
            self._nav += 1
        elif tag == "title":
            self._title = True
        elif tag == "style":
            self._style = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "main" and a.get("id") == "main":
            self.main = True
        elif tag == "picture":
            self._pictures.append(False)
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key and a.get("content"):
                self.meta.add(key)
            if key == "og:image" and a.get("content"):
                self.loads.append(a["content"])
                self.images.append(a["content"])
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
            if a["href"] == "#main":
                self.skip_link = True
            if self._nav:
                self.nav.append(a["href"])
        elif tag == "link" and a.get("href"):
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.meta.add("canonical")
            else:
                self.loads.append(a["href"])
                if "icon" in rel and Path(urlparse(a["href"]).path).suffix.lower() in IMAGE_EXTS:
                    self.images.append(a["href"])
        elif tag == "script" and a.get("src"):
            self.loads.append(a["src"])
            if "defer" not in a and a.get("type") != "module":
                self.problems.append(("script-not-deferred", a["src"]))
        elif tag == "source":
            if a.get("src"):
                self.loads.append(a["src"])
                self.images.append(a["src"])
            for url in self._srcset(a.get("srcset")):
                self.loads.append(url)
                self.images.append(url)
            if self._pictures and REDUCED_MOTION.search(a.get("media", "")):
                self._pictures[-1] = True
        elif tag == "img":
            self._img(a)
        elif tag in ("video", "audio", "iframe", "embed", "input", "track") and a.get("src"):
            self.loads.append(a["src"])
        if a.get("style"):
            self.styles.append(a["style"])

    def _img(self, a):
        src = a.get("src", "")
        if "alt" not in a or not a.get("width") or not a.get("height"):
            self.problems.append(("img-attrs", src or "<img>"))
        urls = ([src] if src else []) + self._srcset(a.get("srcset"))
        self.loads.extend(urls)
        self.images.extend(urls)
        if Path(urlparse(src).path).suffix.lower() == ".gif" and not (self._pictures and self._pictures[-1]):
            self.problems.append(("gif-needs-still", src))

    def handle_endtag(self, tag):
        if tag == "nav":
            self._nav -= 1
        elif tag == "title":
            self._title = False
        elif tag == "style":
            self._style = False
        elif tag == "picture" and self._pictures:
            self._pictures.pop()

    def handle_data(self, data):
        if self._style:
            self.styles.append(data)
        if self._title and data.strip():
            self.title = True


def _outside(url):
    """Whether `url` leaves the site (the site's own host counts as inside)."""
    if url.startswith("//"):
        return urlparse("https:" + url).hostname != HOST
    parsed = urlparse(url)
    return bool(parsed.scheme) and not (parsed.scheme in ("http", "https") and parsed.hostname == HOST)


def _resolve(site, base, url):
    """The file in `site` that `url`, used from file `base`, points to."""
    parsed = urlparse(url)
    path = unquote(parsed.path)
    if parsed.hostname == HOST or url.startswith("//"):
        base_dir = site
        path = path or "/"
    elif path.startswith("/"):
        base_dir = site
    else:
        base_dir = base.parent
    target = base_dir / path.lstrip("/")
    if path.endswith("/") or not path:
        target = target / "index.html"
    return target


def _exists(site, base, url):
    target = _resolve(site, base, url).resolve()
    return target.is_file() and site.resolve() in target.parents


def _animated(path):
    """Whether the picture at `path` moves: a GIF, or a WebP flagged as animated."""
    suffix = path.suffix.lower()
    if suffix == ".gif":
        return True
    if suffix != ".webp":
        return False
    with path.open("rb") as f:
        head = f.read(21)
    return len(head) == 21 and head[12:16] == b"VP8X" and bool(head[20] & 0x02)


def _weight(site, base, url):
    """(rule, detail) if the picture `url` is too heavy on disk, else None."""
    path = _resolve(site, base, url)
    if path.suffix.lower() not in IMAGE_EXTS or not path.is_file():
        return None
    size = path.stat().st_size
    limit = MAX_GIF if _animated(path) else MAX_IMAGE
    if size > limit:
        return ("image-too-heavy", "%s is %d KB, limit %d KB" % (url, size // 1024, limit // 1024))
    return None


def _checks(site, name, base, loads, images, links=()):
    """Problems for what `base` (shown as `name`) loads, shows and links to."""
    problems = []
    for url in loads:
        if url.startswith(NON_FILE):
            continue
        if _outside(url):
            problems.append("external-load: %s: %s" % (name, url))
        elif not _exists(site, base, url):
            problems.append("broken-link: %s: %s" % (name, url))
    for url in links:
        if url.startswith(NON_FILE) or url.startswith("#") or _outside(url):
            continue
        if not _exists(site, base, url):
            problems.append("broken-link: %s: %s" % (name, url))
    for url in dict.fromkeys(images):
        if url.startswith(NON_FILE) or _outside(url):
            continue
        heavy = _weight(site, base, url)
        if heavy:
            problems.append("%s: %s: %s" % (heavy[0], name, heavy[1]))
    return problems


def _css(text):
    return [u for u in CSS_URL.findall(text) if not u.startswith("data:")]


def check(site, pages=PAGES):
    """The problems with the site in `site` (empty: none)."""
    site = Path(site)
    problems = []
    for name in pages:
        base = site / name
        if not base.is_file():
            problems.append("missing-page: %s: not found" % name)
            continue
        page = _Page()
        page.feed(base.read_text(encoding="utf-8"))
        for rule, detail in page.problems:
            problems.append("%s: %s: %s" % (rule, name, detail))
        if not page.title:
            problems.append("missing-meta: %s: title" % name)
        if "viewport" not in page.meta:
            problems.append("missing-meta: %s: viewport" % name)
        for key in META_KEYS:
            if Path(name).name == NOT_FOUND and key in ("canonical", "og:url"):
                continue
            if key not in page.meta:
                problems.append("missing-meta: %s: %s" % (name, key))
        if page.h1 != 1:
            problems.append("h1-count: %s: %d <h1> (want 1)" % (name, page.h1))
        for href in NAV:
            if href not in page.nav:
                problems.append("nav-incomplete: %s: no %s" % (name, href))
        if not (page.skip_link and page.main):
            problems.append('missing-skip-link: %s: needs <a href="#main"> and <main id="main">' % name)
        css = _css("\n".join(page.styles))
        problems += _checks(site, name, base, page.loads + css, page.images + css, page.links)
    for sheet in sorted((site / "css").glob("*.css")):
        urls = _css(sheet.read_text(encoding="utf-8"))
        problems += _checks(site, sheet.relative_to(site).as_posix(), sheet, urls, urls)
    return problems


def main(argv):
    site = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parents[1] / "site"
    problems = check(site)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
