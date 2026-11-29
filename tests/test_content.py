import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, "tools")
import check_site  # noqa: E402


# "free" as in no charge; "gluten-free" in the inbox example is not an offer.
FREE = r"(?<!gluten-)\bfree\b"


def page(path: str) -> str:
    return (Path("site") / path).read_text(encoding="utf-8")


class ContentTest(unittest.TestCase):
    def test_whole_site_checks_clean(self):
        self.assertEqual(check_site.check(Path("site")), [])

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

    def test_home_links_ai_training(self):
        html = page("index.html")
        self.assertIn('id="ai"', html)
        section = html.split('id="ai"')[1].split("</section>")[0]
        self.assertIn('href="/ai/"', section)
        self.assertIn("Algarve", section)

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
        self.assertGreaterEqual(len(re.findall(r'<img[^>]+src="/img/dd/', html)), 3)

    def test_zazoo_page(self):
        html = page("zazoo/index.html")
        for needle in ("1,700+", "4.98", "43", "86%", "Almancil", "https://zazoo.fun/software",
                       "Aug\u2013Nov 2026, from Zazoo's own venue"):
            self.assertIn(needle, html)
        self.assertGreaterEqual(len(re.findall(r'<img[^>]+src="/img/zazoo/', html)), 3)

    def test_games_page(self):
        html = page("games/index.html")
        self.assertIn("/desktop-destruction/", html)
        self.assertIn("https://kyle-bowden.github.io/pyramid_builder/", html)
        self.assertIn("20 years", html)
        self.assertIn('<ol class="timeline">', html)

    def test_a_game_every_year_desktop_destruction_first_release(self):
        games = page("games/index.html")
        self.assertIn("a game every year", games)
        self.assertIn("Desktop Destruction is the first I am releasing", games)
        self.assertIn("A game a year for 20 years", page("index.html"))
        creative = page("about/index.html").split("/creative")[1].split("</section>")[0]
        self.assertIn("every year", creative)

    def test_art_page(self):
        html = page("art/index.html")
        self.assertEqual(html.count("<figure"), 3)
        self.assertEqual(html.count("<figcaption>"), 3)
        self.assertEqual(
            re.findall(r"<figcaption>(.*?)</figcaption>", html),
            ["Character study, polymer clay, painted",
             "Vulture, polymer clay, painted",
             "Minion (fan art), polymer clay, painted"],
        )

    def test_about_page(self):
        html = page("about/index.html")
        self.assertIn('Software engineer by mind, <span class="hl">artist at heart</span>', html)
        for needle in ("South Africa", "London", "Equal Experts"):
            self.assertIn(needle, html)
        self.assertNotIn("Senior System Developer", html)
        for path in ("about/index.html", "art/index.html"):
            self.assertNotIn("by mind,", page(path).replace("engineer by mind,", ""))
            self.assertNotIn("engineer at heart", page(path))
        self.assertIn("I have been developing software for 20+ years", html)

    def section(self, html, label):
        return html.split('<p class="label">%s</p>' % label)[1].split("</section>")[0]

    def test_about_page_reads_in_order(self):
        html = page("about/index.html")
        labels = re.findall(r'<p class="label">(/[a-z_]+)</p>', html)
        self.assertEqual(labels, ["/story", "/career", "/creative", "/contact"])
        story = self.section(html, "/story")
        for needle in ("first console when I was four", "building my own PCs",
                       "paying me to fix their computers", "Turbo Pascal", "three weeks",
                       "my friends and my teacher", "head of department",
                       "fixed it right there while she watched",
                       "one of the most important skills in software development",
                       "helping the matric (final-year) students", "a year below them",
                       "matric computer science exam twice", "no one else had had the chance"):
            self.assertIn(needle, story)
        career = self.section(html, "/career")
        for needle in ("South Africa in 2008", "London in 2015", "Equal Experts",
                       "work directly with clients", "AstraZeneca", "HMRC", "Sky",
                       "The National Archives", "My wife and I opened",
                       "family restaurant and soft-play venue in the Algarve",
                       'href="/zazoo/"'):
            self.assertIn(needle, career)
        creative = self.section(html, "/creative")
        for needle in ("grandmother", 'href="/art/"', 'href="/games/"', 'taught myself to <a href="/art/">sculpt</a>',
                       "writing the code to making the art and sound",
                       "a game every year since I started working as a developer",
                       "the first one I'm putting out into the world"):
            self.assertIn(needle, creative)

    def test_coding_is_20_plus_years_20_professionally(self):
        # Coding for longer than 20 years; 20 of them professionally.
        for path in ("index.html", "about/index.html", "ai/index.html"):
            html = page(path)
            with self.subTest(path=path):
                self.assertIn("20+ years", html)
                # A game a year for the 20 professional years is not a coding claim.
                coding = re.sub(r"a game a year for 20 years", "", html, flags=re.I)
                self.assertNotRegex(coding, r"(?<![\w+])20 years")
        for path in ("about/index.html", "ai/index.html"):
            self.assertRegex(page(path), r"20 (of them )?professionally")

    def test_ai_page_offer(self):
        html = page("ai/index.html")
        for needle in ("Algarve", "remote", "one-to-one", "workshop", "/zazoo/", "20+ years"):
            self.assertIn(needle, html)
        steps = html.split('<ol class="timeline">')[1].split("</ol>")[0]
        self.assertEqual(len(re.findall(r"<li", steps)), 3)

    def test_ai_page_paid_not_free(self):
        html = page("ai/index.html")
        self.assertIn("get in touch for a price", html.lower())
        self.assertIsNone(re.search(FREE, html, re.I))
        self.assertNotRegex(html, r"[£€$]\s?\d")

    def test_free_check_still_catches_free_training(self):
        self.assertIsNotNone(re.search(FREE, "Free training for all", re.I))
        self.assertIsNone(re.search(FREE, "Is the menu gluten-free?", re.I))

    def test_ai_inbox_demo_emails(self):
        ex = page("ai/index.html").split("/examples")[1].split("</section>")[0]
        self.assertIn('class="inbox-demo"', ex)
        self.assertLess(ex.index('class="inbox-demo"'), ex.index('class="prose"'))
        rows = ex.split('<ol class="inbox-demo__rows">')[1].split("</ol>")[0]
        self.assertEqual(len(re.findall(r"<li", rows)), 6)
        senders = re.findall(r'class="inbox-demo__from">([^<]+)<', rows)
        self.assertEqual(senders, ["Maria S.", "Tom", "Rio Catering", "Jo", "Ana R.", "Sam"])
        tags = re.findall(r'class="tag[^"]*">([^<]+)<', rows)
        self.assertEqual(tags, ["lead", "enquiry"] * 3)
        self.assertEqual(rows.count("<mark>"), 9)
        self.assertRegex(ex, r'class="inbox-demo__bar" aria-hidden="true"')
        self.assertRegex(ex, r'class="inbox-demo__divider[^"]*" aria-hidden="true"')
        cap = ex.split("<figcaption>")[1].split("</figcaption>")[0].lower()
        self.assertIn("example", cap)
        self.assertNotIn("made up", cap)

    def test_ai_files_demo(self):
        ex = page("ai/index.html").split("/examples")[1].split("</section>")[0]
        self.assertIn('class="files-demo"', ex)
        self.assertLess(ex.index('class="inbox-demo"'), ex.index('class="files-demo"'))
        self.assertLess(ex.index('class="files-demo"'), ex.index('class="prose"'))
        fig = ex.split('<figure class="files-demo">')[1].split("</figure>")[0]
        rows = fig.split('<ol class="files-demo__rows">')[1].split("</ol>")[0]
        self.assertEqual(len(re.findall(r"<li", rows)), 9)
        self.assertEqual(re.findall(r'class="files-demo__folder">([^<]+)<', rows),
                         ["invoices/", "receipts/", "photos/"])
        self.assertEqual(re.findall(r'class="files-demo__old">([^<]+)<', rows),
                         ["scan0003.pdf", "IMG_2041.jpg", "receipt.jpg",
                          "Invoice (1).pdf", "IMG_2042.jpg", "receipt (2).jpg"])
        self.assertEqual(re.findall(r'class="files-demo__new">([^<]+)<', rows),
                         ["rio-catering-mar.pdf", "terrace-sunset.jpg", "fuel-2026-03-14.jpg",
                          "fresh-fish-co-apr.pdf", "birthday-setup.jpg", "ink-2026-03-20.jpg"])
        self.assertEqual(re.findall(r'class="tag files-demo__to">([^<]+)<', rows),
                         ["invoices/", "photos/", "receipts/"] * 2)
        # The empty-folder text is only for the start of the loop.
        self.assertEqual(len(re.findall(r'<span aria-hidden="true">empty</span><span>2 files</span>', rows)), 3)
        self.assertRegex(fig, r'class="files-demo__bar" aria-hidden="true"')
        # The final status stays short: longer text wraps the bar at 360px.
        self.assertEqual(re.findall(r'<span class="tag">(ai: [^<]+)<', fig),
                         ["ai: reading…", "ai: sorting", "ai: done · 6 filed"])
        cap = fig.split("<figcaption>")[1].split("</figcaption>")[0]
        self.assertIn("An example: AI reads each file, gives it a clear name and moves it into the right folder.", cap)
        self.assertRegex(cap, r'<label class="files-demo__pause tag"><input type="checkbox"> pause'
                              r'<span class="visually-hidden"> files demo</span></label>')

    def test_ai_inbox_demo_can_be_paused(self):
        # WCAG 2.2.2: the loop runs past 5 s, so visitors need a pause.
        fig = page("ai/index.html").split('<figure class="inbox-demo">')[1].split("</figure>")[0]
        cap = fig.split("<figcaption>")[1].split("</figcaption>")[0]
        # Two demos, two pause boxes: the hidden text tells them apart for screen readers.
        self.assertRegex(cap, r'<label class="inbox-demo__pause[^"]*"><input type="checkbox"> pause'
                              r'<span class="visually-hidden"> inbox demo</span></label>')
        self.assertNotIn("aria-hidden", cap)

    def test_ai_page_ai_works_alongside_people(self):
        # The pitch is working alongside AI as a tool, not replacing people with it.
        html = page("ai/index.html")
        hero = html.split('class="hero"')[1].split("</section>")[0]
        self.assertIn("work alongside it", hero)
        labels = re.findall(r'<p class="label">(/[a-z_]+)</p>', html)
        self.assertEqual(labels[:2], ["/how", "/approach"])
        approach = html.split('<p class="label">/approach</p>')[1].split("</section>")[0]
        for needle in ("alongside your team, not instead of it",
                       "not here to help you replace people", "as a tool", "final say"):
            self.assertIn(needle, approach)

    def test_ai_page_no_third_party_brands(self):
        low = page("ai/index.html").lower()
        for name in ("openai", "openworks", "chatgpt"):
            self.assertNotIn(name, low)

    def test_ai_page_why_me_shows_ai_work(self):
        why = page("ai/index.html").split("/why_me")[1].split("</section>")[0]
        for needle in ("AstraZeneca", "Parloa", "agentic", "every day", "Navigator",
                       "AI copilot", "accept or reject", "improve my own workflows",
                       'href="https://www.linkedin.com/in/kyle-bowden-761b366b/" rel="noopener"'):
            self.assertIn(needle, why)
        # The Parloa product is Navigator; "I build agentic AI" was wrong.
        self.assertNotIn("At Parloa I build agentic AI", why)

    def test_ai_page_examples_are_everyday_work_not_marketing(self):
        ex = page("ai/index.html").split("/examples")[1].split("</section>")[0].lower()
        for word in ("customer", "outreach", "ad campaign", "marketing"):
            self.assertNotIn(word, ex)
        for needle in ("time", "money", "admin", "email"):
            self.assertIn(needle, ex)

    def test_ai_page_cta(self):
        self.assertIn('href="mailto:kyle.bowden@bittwisted.co.uk?subject=AI%20training"',
                      page("ai/index.html"))

    def test_sitemap_lists_every_page(self):
        xml = page("sitemap.xml")
        for name in check_site.PAGES:
            if name == "404.html":
                continue
            url = "https://bittwisted.co.uk/" + name.removesuffix("index.html")
            self.assertIn("<loc>%s</loc>" % url, xml)
        self.assertNotIn("404", xml)

    def test_robots_points_to_sitemap(self):
        txt = page("robots.txt")
        self.assertIn("Sitemap: https://bittwisted.co.uk/sitemap.xml", txt)
        self.assertIn("Allow: /", txt)

    def test_404_page(self):
        html = page("404.html")
        self.assertIn("&gt; 404: nothing built here yet", html)
        self.assertIn('href="/"', html)


if __name__ == "__main__":
    unittest.main()
