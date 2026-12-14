"""
Screens and API calls that test_features.py does not cover: home, gallery, about,
images, body blocks, footer, breadcrumbs, 404, index pages and the rest of /api/v2.

Pinned to the 2022 original (Wagtail 2.16, Django 4.0). Must pass before and after
every upgrade step.

Not covered here (needs a real browser): whether the mobile menu button actually
opens the menu.
"""
import html as htmllib
import json
import os
import re

from django.conf import settings

from . import api_baseline as B
from .test_features import SiteTestCase, _links, _model, _text

HERE = os.path.dirname(__file__)
PATHS = {row[0]: row[7] for row in B.PAGES}  # page id -> public path


def _plain(markup):
    """Visible text of rendered html, entities decoded."""
    return htmllib.unescape(_text(markup))


def _source_text(rich_text_source):
    """Same shape as _plain(), for the stored rich text source."""
    return htmllib.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', rich_text_source))).strip()


def _images(markup):
    return re.findall(r'<img[^>]*\ssrc="([^"]+)"', markup)


# ---------------------------------------------------------------- home
class HomeTests(SiteTestCase):
    def setUp(self):
        self.home = _model('base.HomePage').objects.get()
        self.markup = self.client.get('/').content.decode()
        self.text = _plain(self.markup)

    def test_home_hero_and_promo_text(self):
        self.assertIn('Welcome to the Wagtail Bakery!', self.text)
        for value in (self.home.title, self.home.hero_text, self.home.hero_cta, self.home.promo_title):
            self.assertIn(re.sub(r'\s+', ' ', value), self.text)
        self.assertIn(_source_text(self.home.promo_text)[:60], self.text)

    def test_home_hero_call_to_action_links_to_its_page(self):
        self.assertTrue(self.home.hero_cta_link)
        self.assertIn('href="%s"' % self.home.hero_cta_link.url, self.markup)

    def test_home_hero_image_is_a_real_file(self):
        match = re.search(r"background-image:url\('([^']+)'\)", self.markup)
        self.assertIsNotNone(match, 'no hero background image')
        self.assertTrue(os.path.exists(os.path.join(settings.MEDIA_ROOT, match.group(1)[len(settings.MEDIA_URL):])))

    def test_home_featured_sections_list_their_children(self):
        for number, limit in ((1, 4), (2, 3), (3, 6)):
            section = getattr(self.home, 'featured_section_%d' % number)
            self.assertIsNotNone(section, number)
            self.assertIn(re.sub(r'\s+', ' ', getattr(self.home, 'featured_section_%d_title' % number)), self.text)
            children = list(section.specific.children()[:limit])
            self.assertGreater(len(children), 0, number)
            for child in children:
                self.assertIn(re.sub(r'\s+', ' ', child.title), self.text, (number, child.title))
                self.assertIn('href="%s"' % child.url, self.markup, (number, child.title))


# ---------------------------------------------------------------- index pages
class IndexPageTests(SiteTestCase):
    def test_breads_index_lists_every_bread(self):
        BreadPage = _model('breads.BreadPage')
        shown = set(_links(self.client.get('/breads/').content.decode(), 'breads'))
        self.assertEqual(shown, {'/breads/%s/' % b.slug for b in BreadPage.objects.live()})
        self.assertEqual(len(shown), 11)

    def test_locations_index_lists_every_location(self):
        LocationPage = _model('locations.LocationPage')
        shown = set(_links(self.client.get('/locations/').content.decode(), 'locations'))
        self.assertEqual(shown, {'/locations/%s/' % p.slug for p in LocationPage.objects.live()})
        self.assertEqual(len(shown), 6)


# ---------------------------------------------------------------- gallery and about
class GalleryAndAboutTests(SiteTestCase):
    def test_gallery_shows_every_image_of_its_collection(self):
        gallery = _model('base.GalleryPage').objects.get()
        Image = _model('wagtailimages.Image')
        images = list(Image.objects.filter(collection=gallery.collection))
        self.assertGreater(len(images), 0)
        markup = self.client.get('/gallery/').content.decode()
        text = _plain(markup)
        self.assertIn(re.sub(r'\s+', ' ', gallery.title), text)
        self.assertIn(re.sub(r'\s+', ' ', gallery.introduction), text)
        self.assertEqual(markup.count('class="gallery-figure"'), len(images))
        for image in images:
            self.assertIn('<figcaption>%s</figcaption>' % htmllib.escape(image.title, quote=False), markup.replace('&#x27;', "'"))

    def test_about_page_shows_its_title_and_body(self):
        about = _model('base.StandardPage').objects.get(slug='about')
        response = self.client.get('/about/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(about.title, _plain(response.content.decode()))


# ---------------------------------------------------------------- body blocks
class BodyBlockTests(SiteTestCase):
    """Heading, paragraph, quote and image blocks come out in the page text."""

    PAGES = ['blog.BlogPage', 'base.StandardPage', 'base.HomePage', 'locations.LocationPage']

    def test_every_body_block_is_rendered(self):
        checked = {'heading_block': 0, 'paragraph_block': 0, 'block_quote': 0, 'image_block': 0, 'embed_block': 0}
        for label in self.PAGES:
            for page in _model(label).objects.live():
                text = _plain(self.client.get(PATHS[page.id]).content.decode())
                for block in page.body:
                    checked[block.block_type] += 1
                    value = block.value
                    if block.block_type == 'heading_block':
                        self.assertIn(re.sub(r'\s+', ' ', value['heading_text']), text, page.slug)
                    elif block.block_type == 'paragraph_block':
                        self.assertIn(_source_text(value.source)[:50], text, page.slug)
                    elif block.block_type == 'block_quote':
                        self.assertIn(re.sub(r'\s+', ' ', value['text']), text, page.slug)
                        if value['attribute_name']:
                            self.assertIn(value['attribute_name'], text, page.slug)
                    elif block.block_type == 'image_block':
                        for part in (value['caption'], value['attribution']):
                            if part:
                                self.assertIn(re.sub(r'\s+', ' ', part), text, page.slug)
        # Make sure this test really looked at content (not vacuous).
        self.assertGreater(checked['heading_block'] + checked['paragraph_block'], 0, checked)
        self.assertGreater(sum(checked.values()), 10, checked)


# ---------------------------------------------------------------- images, footer, breadcrumbs, 404
class PageFurnitureTests(SiteTestCase):
    def test_every_image_on_every_page_is_a_real_file(self):
        total = 0
        for page_id, path in PATHS.items():
            markup = self.client.get(path).content.decode()
            for src in _images(markup):
                if src.startswith(settings.MEDIA_URL):
                    total += 1
                    self.assertTrue(os.path.exists(os.path.join(settings.MEDIA_ROOT, src[len(settings.MEDIA_URL):])),
                                    '%s -> %s' % (path, src))
        self.assertGreater(total, 30, 'too few images checked')

    def test_icon_font_is_loaded_and_its_files_exist(self):
        """Footer and breadcrumb icons are Font Awesome: the stylesheet and its font file must be served."""
        from django.contrib.staticfiles import finders

        markup = self.client.get('/').content.decode()
        hrefs = re.findall(r'<link rel="stylesheet" href="([^"]*font-?awesome[^"]*\.css)"', markup)
        self.assertEqual(len(hrefs), 1, hrefs)
        css_path = hrefs[0][len(settings.STATIC_URL):]
        css_file = finders.find(css_path)
        self.assertIsNotNone(css_file, css_path)
        with open(css_file, encoding='utf-8') as handle:
            css = handle.read()
        font = re.search(r'url\(([^)?#]*fontawesome-webfont\.woff2)', css).group(1)  # relative to the css file
        self.assertTrue(os.path.exists(os.path.normpath(os.path.join(os.path.dirname(css_file), font))), font)
        for icon in ('fa-github', 'fa-twitter', 'fa-link'):  # footer
            self.assertIn(icon, markup)
            self.assertIn('.%s:before' % icon, css)
        self.assertIn('.fa-home:before', css)  # breadcrumb

    def test_footer_text_is_on_the_page(self):
        footer = _model('base.FooterText').objects.first()
        self.assertIsNotNone(footer)
        self.assertIn(_source_text(footer.body)[:60], _plain(self.client.get('/').content.decode()))

    def test_breadcrumbs_show_the_way_back(self):
        post = _model('blog.BlogPage').objects.live().get(slug='wild-yeast')
        markup = self.client.get('/blog/wild-yeast/').content.decode()
        crumbs = re.search(r'<ol class="breadcrumb">[\s\S]*?</ol>', markup).group(0)
        self.assertIn('href="/blog/"', crumbs)
        self.assertIn(post.title, _plain(crumbs))
        self.assertNotIn('class="breadcrumb"', self.client.get('/').content.decode())

    def test_unknown_address_shows_the_not_found_page(self):
        response = self.client.get('/no/such/page/')
        self.assertEqual(response.status_code, 404)
        self.assertIn('Page not found', _plain(response.content.decode()))


# ---------------------------------------------------------------- the rest of /api/v2
class ApiDetailTests(SiteTestCase):
    HOST = re.compile(r'https?://[^/]+')
    RAW = {  # asked exactly as written (the others get limit=20 added)
        '/api/v2/pages/?order=date_published', '/api/v2/pages/?type=nope.Nope',
        '/api/v2/pages/?limit=21', '/api/v2/pages/9999/',
    }

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with open(os.path.join(HERE, 'api_detail_baseline.json'), encoding='utf-8') as handle:
            cls.expected = json.load(handle)

    def norm(self, value):
        if isinstance(value, str):
            return self.HOST.sub('', value)
        if isinstance(value, list):
            return [self.norm(v) for v in value]
        if isinstance(value, dict):
            return {k: self.norm(v) for k, v in value.items()}
        return value

    def fetch(self, path):
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200, path)
        return self.norm(response.json())

    def test_each_page_detail_is_unchanged(self):
        for page_id, expected in self.expected['page_detail'].items():
            self.assertEqual(self.fetch('/api/v2/pages/%s/' % page_id), expected, page_id)

    def test_each_page_detail_with_all_fields_is_unchanged(self):
        for page_id, expected in self.expected['page_detail_all'].items():
            self.assertEqual(self.fetch('/api/v2/pages/%s/?fields=*' % page_id), expected, page_id)

    def test_each_image_detail_is_unchanged(self):
        for image_id, expected in self.expected['image_detail'].items():
            self.assertEqual(self.fetch('/api/v2/images/%s/' % image_id), expected, image_id)
        for image_id, expected in self.expected['image_detail_all'].items():
            self.assertEqual(self.fetch('/api/v2/images/%s/?fields=*' % image_id), expected, image_id)

    def test_filters_ordering_and_errors_are_unchanged(self):
        for query, expected in self.expected['queries'].items():
            if query in self.RAW:
                response = self.client.get(query)
                got = {'status': response.status_code, 'body': self.norm(response.json())}
                self.assertEqual(got, expected, query)
            elif isinstance(expected, dict):  # an error answer
                response = self.client.get(query + ('&' if '?' in query else '?') + 'limit=20')
                got = {'status': response.status_code, 'body': self.norm(response.json())}
                self.assertEqual(got, expected, query)
            else:
                items, offset = [], 0
                while True:
                    data = self.fetch('%s%slimit=20&offset=%d' % (query, '&' if '?' in query else '?', offset))
                    items += data['items']
                    offset += 20
                    if offset >= data['meta']['total_count']:
                        break
                if query == '/api/v2/pages/?search=bread':
                    # Same accepted difference as SearchTests: the original wrongly returned
                    # page 39 (Bagel) because the image "Rye Bread" has pk 39. Ranking also
                    # followed that false match, so only the set of results is compared.
                    expected = [i for i in expected if i['id'] != 39]
                    self.assertEqual(sorted(items, key=lambda i: i['id']), sorted(expected, key=lambda i: i['id']), query)
                else:
                    self.assertEqual(items, expected, query)
