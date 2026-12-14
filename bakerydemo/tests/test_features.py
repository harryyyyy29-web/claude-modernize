"""
Features users rely on, pinned to how the 2022 original (Wagtail 2.16, Django 4.0)
behaves. They must pass before AND after every upgrade step.

Expected values come from the original app (see notes/repro-baseline.md), not from
whatever the upgraded code happens to print. Imports are version neutral (models are
looked up through the app registry) so this file does not have to change when
`wagtail.core` becomes `wagtail`.

Run: .\\.venv\\Scripts\\python.exe manage.py test bakerydemo.tests
"""
import os
import re
from datetime import datetime
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase

from . import api_baseline as B


def _model(label):
    return apps.get_model(label)


def _links(html, section):
    """Unique /<section>/<slug>/ links, in page order."""
    seen = []
    for m in re.findall(r'href="(/%s/[^"/]+/)"' % section, html):
        if m not in seen:
            seen.append(m)
    return seen


def _text(html):
    html = re.sub(r'<script[\s\S]*?</script>', ' ', html)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()


def _fake_now(moment):
    class FakeDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment
    return mock.patch('bakerydemo.locations.models.datetime', FakeDatetime)


class SiteTestCase(TestCase):
    """Loads the same example data the original site is built from."""

    @classmethod
    def setUpTestData(cls):
        Site, Page = _model('wagtailcore.Site'), _model('wagtailcore.Page')
        # Same steps as `load_initial_data` minus copying media files.
        Site.objects.filter(hostname='localhost').delete()
        Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
        call_command('loaddata', os.path.join(settings.PROJECT_DIR, 'base', 'fixtures', 'bakerydemo.json'),
                     verbosity=0)
        call_command('update_index', verbosity=0)

    def get(self, path, data=None, **kw):
        return self.client.get(path, data, **kw)


# ---------------------------------------------------------------- F1 menu
class MenuTests(SiteTestCase):
    TOP_LEVEL = ['/breads/', '/locations/', '/blog/', '/gallery/', '/contact-us/', '/about/']

    def test_f1_every_page_is_reachable_and_has_the_menu(self):
        for row in B.PAGES:
            path = row[7]
            response = self.get(path)
            self.assertEqual(response.status_code, 200, path)
            html = response.content.decode()
            self.assertIn('id="main-navigation"', html, path)
            self.assertIn('<a href="/" class="logo">', html, path)

    def test_f1_main_menu_lists_every_top_level_section(self):
        html = self.get('/').content.decode()
        nav = re.search(r'<nav[^>]*id="main-navigation"[\s\S]*?</nav>', html).group(0)
        for path in self.TOP_LEVEL:
            self.assertIn('href="%s"' % path, nav)

    def test_f1_menu_button_is_wired_to_the_menu(self):
        """Narrow screens: the button opens #main-navigation.

        Checks the markup and scripts only. Whether the menu really opens must
        still be checked in a browser (jQuery/Bootstrap behaviour is not run here).
        """
        html = self.get('/blog/').content.decode()
        button = re.search(r'<button[^>]*aria-label="Mobile menu"[^>]*>', html)
        self.assertIsNotNone(button, 'no mobile menu button')
        tag = button.group(0)
        self.assertRegex(tag, r'data-(bs-)?toggle="collapse"')
        self.assertRegex(tag, r'data-(bs-)?target="#main-navigation"')
        self.assertIn('id="main-navigation"', html)
        self.assertRegex(html, r'<script src="[^"]*jquery[^"]*\.js"')
        self.assertRegex(html, r'<script src="[^"]*bootstrap[^"]*\.js"')


# ---------------------------------------------------------------- F2 blog
class BlogTests(SiteTestCase):
    LIST_ORDER = [
        '/blog/icelandic-baking/', '/blog/desserts-benefits/', '/blog/bread-circuses/',
        '/blog/joy-baking-soda/', '/blog/sliced-bread/', '/blog/wild-yeast/',
    ]

    def test_f2_post_list_order(self):
        html = self.get('/blog/').content.decode()
        self.assertEqual(_links(html, 'blog')[:6], self.LIST_ORDER)

    def test_f2_post_list_is_newest_first_by_the_rule(self):
        """Same promise as above, but the order is computed from the data: newest date first."""
        BlogPage = _model('blog.BlogPage')
        posts = list(BlogPage.objects.live())
        dates = [p.date_published for p in posts]
        self.assertEqual(len(dates), len(set(dates)), 'equal dates would make the order ambiguous')
        wanted = ['/blog/%s/' % p.slug for p in sorted(posts, key=lambda p: p.date_published, reverse=True)]
        html = self.get('/blog/').content.decode()
        self.assertEqual(_links(html, 'blog')[:len(wanted)], wanted)

    def test_f2_tag_shows_only_posts_with_that_tag(self):
        expected = {
            'grain': {'/blog/icelandic-baking/', '/blog/joy-baking-soda/'},
            'fermentation': {'/blog/wild-yeast/', '/blog/icelandic-baking/'},
        }
        for tag, slugs in expected.items():
            # The site links to /blog/tags/<tag> without a slash; visitors follow the redirect.
            html = self.get('/blog/tags/%s' % tag, follow=True).content.decode()
            shown = {p for p in _links(html, 'blog') if not p.startswith('/blog/tags/')}
            self.assertEqual(shown, slugs, tag)

    def test_f2_every_tag_matches_the_posts_that_carry_it(self):
        BlogPage = _model('blog.BlogPage')
        Tag = _model('taggit.Tag')
        for tag in Tag.objects.all():
            wanted = {'/blog/%s/' % p.slug for p in BlogPage.objects.live().filter(tags=tag)}
            if not wanted:
                continue
            html = self.get('/blog/tags/%s' % tag.slug, follow=True).content.decode()
            self.assertEqual(set(_links(html, 'blog')), wanted, tag.slug)

    def test_f2_post_shows_its_tags_as_links(self):
        html = self.get('/blog/icelandic-baking/').content.decode()
        self.assertIn('href="/blog/tags/grain"', html)
        self.assertIn('href="/blog/tags/fermentation"', html)

    def test_f2_unknown_tag_goes_back_to_the_blog(self):
        response = self.get('/blog/tags/no-such-tag/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/blog/')


# ---------------------------------------------------------------- F3 breads
class BreadTests(SiteTestCase):
    def test_f3_known_origin_and_type(self):
        for slug, origin, kind in [
            ('anadama-bread', 'United States (New England)', 'Yeast bread'),
            ('anpan', 'Japan', 'Sweet bun'),
        ]:
            text = _text(self.get('/breads/%s/' % slug).content.decode())
            self.assertIn('Origin %s Type %s' % (origin, kind), text, slug)

    def test_f3_every_bread_shows_its_origin_and_type(self):
        BreadPage = _model('breads.BreadPage')
        breads = list(BreadPage.objects.live())
        self.assertEqual(len(breads), 11)
        for bread in breads:
            text = _text(self.get('/breads/%s/' % bread.slug).content.decode())
            # Titles can hold line breaks; the page collapses them to single spaces.
            if bread.origin:
                self.assertIn(re.sub(r'\s+', ' ', bread.origin.title), text, bread.slug)
            if bread.bread_type:
                self.assertIn(re.sub(r'\s+', ' ', bread.bread_type.title), text, bread.slug)


# ---------------------------------------------------------------- F4 locations
class LocationTests(SiteTestCase):
    MONDAY_NOON = datetime(2026, 12, 14, 12, 0)
    FRIDAY_NOON = datetime(2026, 12, 18, 12, 0)
    OPEN = 'This location is currently open'
    CLOSED = 'Sorry, this location is currently closed'

    def test_f4_known_opening_hours(self):
        text = _text(self.get('/locations/london/').content.decode())
        self.assertIn('MON : 6 a.m. - 8 p.m.', text)
        self.assertIn('FRI : Closed', text)

    def test_f4_every_location_shows_every_day_it_has_hours_for(self):
        LocationPage = _model('locations.LocationPage')
        locations = list(LocationPage.objects.live())
        self.assertEqual(len(locations), 6)
        for loc in locations:
            html = self.get('/locations/%s/' % loc.slug).content.decode()
            text = _text(html)
            for hours in loc.hours_of_operation.all():
                if hours.closed:
                    self.assertIn('%s : Closed' % hours.day, text, loc.slug)
                else:
                    self.assertIn('%s : ' % hours.day, text, loc.slug)

    def test_f4_open_status_text(self):
        with _fake_now(self.MONDAY_NOON):
            text = _text(self.get('/locations/london/').content.decode())
        self.assertIn(self.OPEN, text)
        self.assertNotIn(self.CLOSED, text)

    def test_f4_closed_status_text(self):
        # london is closed on Fridays; new-york is open 8-17 that day.
        with _fake_now(self.FRIDAY_NOON):
            london = _text(self.get('/locations/london/').content.decode())
            new_york = _text(self.get('/locations/new-york/').content.decode())
        self.assertIn(self.CLOSED, london)
        self.assertIn(self.OPEN, new_york)


# ---------------------------------------------------------------- F5 search
class SearchTests(SiteTestCase):
    def results(self, query):
        html = self.get('/search/', {'q': query}).content.decode()
        return {p for s in ('blog', 'breads', 'locations') for p in _links(html, s)}

    def test_f5_search_finds_breads_and_posts(self):
        # The 2022 original (Wagtail 2.16) also returned /breads/bagel/ here. That was a
        # false positive: its search ignored the content type, so the IMAGE "Rye Bread"
        # (pk 39) matched the page "Bagel" (also pk 39). Bagel has no "bread" in its
        # title, intro or body. Wagtail 4.1 fixed this; see notes/analysis-2.md.
        self.assertEqual(self.results('bread'), {
            '/breads/black-bread/', '/blog/bread-circuses/',
            '/blog/icelandic-baking/', '/blog/joy-baking-soda/', '/blog/sliced-bread/',
        })

    def test_f5_search_matches_the_words_in_the_pages_by_the_rule(self):
        """A page is found when the word is in its title, address or body text.

        The expected set is computed from the data (whole words, case ignored), not copied
        from what any version printed.
        """
        def strings(value):
            if isinstance(value, str):
                yield value
            elif isinstance(value, dict):
                for item in value.values():
                    yield from strings(item)
            elif isinstance(value, (list, tuple)):
                for item in value:
                    yield from strings(item)

        def words_of(page):
            parts = [page.title, getattr(page, 'address', '') or '']
            for block in page.body.get_prep_value():
                parts.extend(strings(block['value']))
            text = re.sub(r'<[^>]+>', ' ', ' '.join(parts))
            return set(re.findall(r'\w+', text.lower()))

        pages = []
        for label, section in (('blog.BlogPage', 'blog'), ('breads.BreadPage', 'breads'),
                               ('locations.LocationPage', 'locations')):
            pages += [('/%s/%s/' % (section, p.slug), words_of(p)) for p in _model(label).objects.live()]
        self.assertEqual(len(pages), 23)  # 6 posts + 11 breads + 6 locations
        # Plus the first word of every location's address, so locations are exercised too.
        address_words = {re.findall(r'\w+', loc.address.lower())[0]
                         for loc in _model('locations.LocationPage').objects.live()}
        for word in ('bread', 'yeast', 'icelandic', 'london', 'flour') + tuple(sorted(address_words)):
            wanted = {link for link, words in pages if word in words}
            self.assertEqual(self.results(word), wanted, word)

    def test_f5_search_single_result(self):
        self.assertEqual(self.results('icelandic'), {'/blog/icelandic-baking/'})

    def test_f5_search_with_no_match_is_empty_not_an_error(self):
        response = self.get('/search/', {'q': 'london'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.results('london'), set())

    def test_f5_search_without_query_is_empty(self):
        self.assertEqual(self.get('/search/').status_code, 200)

    def test_f5_search_finds_locations(self):
        LocationPage = _model('locations.LocationPage')
        loc = LocationPage.objects.live().get(slug='reykjavik')
        word = loc.address.split(',')[0].split()[0]  # e.g. "Laugavegur"
        self.assertIn('/locations/reykjavik/', self.results(word))


# ---------------------------------------------------------------- F6 contact
class ContactTests(SiteTestCase):
    def valid_post(self):
        FormPage = _model('base.FormPage')
        page = FormPage.objects.get()
        data = {'subject': 'Hello', 'your_name': 'Test Person', 'your_email': 'test@example.com', 'body': 'Hi'}
        purpose = page.form_fields.get(label='Purpose')
        data['purpose'] = purpose.choices.split(',')[0].strip()
        return data

    def test_f6_form_has_the_expected_fields(self):
        html = self.get('/contact-us/').content.decode()
        for name in ('subject', 'your_name', 'your_email', 'purpose', 'body'):
            self.assertRegex(html, r'name="%s"' % name)

    def test_f6_sending_shows_the_thank_you_screen_and_saves_it(self):
        FormSubmission = _model('wagtailforms.FormSubmission')
        before = FormSubmission.objects.count()
        response = self.client.post('/contact-us/', self.valid_post())
        self.assertEqual(response.status_code, 200)
        self.assertIn("We've received your message", _text(response.content.decode()).replace('&#x27;', "'"))
        self.assertEqual(FormSubmission.objects.count(), before + 1)

    def test_f6_invalid_form_is_not_saved(self):
        FormSubmission = _model('wagtailforms.FormSubmission')
        before = FormSubmission.objects.count()
        data = self.valid_post()
        data['your_email'] = 'not-an-email'
        response = self.client.post('/contact-us/', data)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('received your message', response.content.decode())
        self.assertEqual(FormSubmission.objects.count(), before)


# ---------------------------------------------------------------- F7 API
class ApiTests(SiteTestCase):
    def fetch_all(self, endpoint):
        items, offset = [], 0
        while True:
            response = self.get('/api/v2/%s/' % endpoint, {'limit': 20, 'offset': offset})
            self.assertEqual(response.status_code, 200)
            data = response.json()
            items += data['items']
            offset += 20
            if offset >= data['meta']['total_count']:
                return items, data['meta']['total_count']

    @staticmethod
    def path(url):
        return re.sub(r'^https?://[^/]+', '', url)

    def test_f7_pages_names_and_values_are_unchanged(self):
        items, total = self.fetch_all('pages')
        self.assertEqual(total, B.PAGES_TOTAL)
        self.assertEqual(sorted(items[0].keys()), B.PAGE_KEYS)
        self.assertEqual(sorted(items[0]['meta'].keys()), B.PAGE_META_KEYS)
        got = [
            (i['id'], i['meta']['type'], i['meta']['slug'], i['title'], i['meta']['first_published_at'],
             i['meta']['locale'], self.path(i['meta']['detail_url']), self.path(i['meta']['html_url']))
            for i in items
        ]
        self.assertEqual(got, B.PAGES)

    def test_f7_images_names_and_values_are_unchanged(self):
        items, total = self.fetch_all('images')
        self.assertEqual(total, B.IMAGES_TOTAL)
        self.assertEqual(sorted(items[0].keys()), B.IMAGE_KEYS)
        self.assertEqual(sorted(items[0]['meta'].keys()), B.IMAGE_META_KEYS)
        got = [
            (i['id'], i['meta']['type'], i['title'], tuple(i['meta']['tags']),
             i['meta']['download_url'], self.path(i['meta']['detail_url']))
            for i in items
        ]
        self.assertEqual(got, B.IMAGES)


# ---------------------------------------------------------------- F8 data
class DataTests(SiteTestCase):
    def test_f8_pages_and_images_are_all_there(self):
        counts = {
            'wagtailcore.Page': 31,   # root + 30
            'wagtailimages.Image': 37,
            'blog.BlogPage': 6,
            'breads.BreadPage': 11,
            'locations.LocationPage': 6,
            'base.FormPage': 1,
            'base.FormField': 5,
        }
        for label, expected in counts.items():
            self.assertEqual(_model(label).objects.count(), expected, label)

    def test_f8_page_tree_keeps_titles_and_slugs(self):
        Page = _model('wagtailcore.Page')
        live = Page.objects.live().exclude(depth=1).order_by('path')
        self.assertEqual({(p.id, p.slug, p.title) for p in live}, {(r[0], r[2], r[3]) for r in B.PAGES})
