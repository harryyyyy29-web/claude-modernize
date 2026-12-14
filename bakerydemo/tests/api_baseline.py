"""Expected /api/v2 responses of the 2022 original (Wagtail 2.16), generated from
the original app's data. URL host is dropped: only the path is compared.
Do not edit by hand."""

PAGES_TOTAL = 30
IMAGES_TOTAL = 37

PAGE_KEYS = ['id', 'meta', 'title']
PAGE_META_KEYS = ['detail_url', 'first_published_at', 'html_url', 'locale', 'slug', 'type']
IMAGE_KEYS = ['id', 'meta', 'title']
IMAGE_META_KEYS = ['detail_url', 'download_url', 'tags', 'type']

# (id, type, slug, title, first_published_at, locale, detail_url path, html_url path)
PAGES = [
    (60, 'base.HomePage', 'home', 'Welcome to the Wagtail Bakery!', '2019-02-10T16:24:31.388000Z', 'en', '/api/v2/pages/60/', '/'),
    (3, 'breads.BreadsIndexPage', 'breads', 'Breads', '2019-02-10T11:34:11.560000Z', 'en', '/api/v2/pages/3/', '/breads/'),
    (34, 'breads.BreadPage', 'anadama-bread', 'Anadama', '2019-02-10T13:00:21.882000Z', 'en', '/api/v2/pages/34/', '/breads/anadama-bread/'),
    (35, 'breads.BreadPage', 'anpan', 'Anpan', '2019-02-10T13:00:21.931000Z', 'en', '/api/v2/pages/35/', '/breads/anpan/'),
    (36, 'breads.BreadPage', 'appam-hoppers', 'Appam', '2019-02-10T13:00:21.980000Z', 'en', '/api/v2/pages/36/', '/breads/appam-hoppers/'),
    (37, 'breads.BreadPage', 'arepa', 'Arepa', '2019-02-10T13:00:22.029000Z', 'en', '/api/v2/pages/37/', '/breads/arepa/'),
    (39, 'breads.BreadPage', 'bagel', 'Bagel', '2019-02-10T13:00:22.127000Z', 'en', '/api/v2/pages/39/', '/breads/bagel/'),
    (40, 'breads.BreadPage', 'baguette-french-stick-french-bread', 'Baguette', '2019-02-10T13:00:22.180000Z', 'en', '/api/v2/pages/40/', '/breads/baguette-french-stick-french-bread/'),
    (42, 'breads.BreadPage', 'bammy', 'Bammy', '2019-02-10T13:00:22.274000Z', 'en', '/api/v2/pages/42/', '/breads/bammy/'),
    (49, 'breads.BreadPage', 'bazin', 'Bazin', '2019-02-10T13:00:22.655000Z', 'en', '/api/v2/pages/49/', '/breads/bazin/'),
    (53, 'breads.BreadPage', 'bhakri', 'Bhakri', '2019-02-10T13:00:22.866000Z', 'en', '/api/v2/pages/53/', '/breads/bhakri/'),
    (57, 'breads.BreadPage', 'black-bread', 'Black bread', '2019-02-10T13:00:23.065000Z', 'en', '/api/v2/pages/57/', '/breads/black-bread/'),
    (59, 'breads.BreadPage', 'bolani', 'Bolani', '2019-02-10T13:00:23.169000Z', 'en', '/api/v2/pages/59/', '/breads/bolani/'),
    (63, 'locations.LocationsIndexPage', 'locations', 'Locations', '2019-02-10T16:39:04.527000Z', 'en', '/api/v2/pages/63/', '/locations/'),
    (64, 'locations.LocationPage', 'new-york', 'Hof', '2019-02-10T16:39:55.909000Z', 'en', '/api/v2/pages/64/', '/locations/new-york/'),
    (65, 'locations.LocationPage', 'reykjavik', 'Reykjavik', '2019-02-11T23:10:22.386000Z', 'en', '/api/v2/pages/65/', '/locations/reykjavik/'),
    (66, 'locations.LocationPage', 'london', 'Vik', '2019-02-11T23:13:20.488000Z', 'en', '/api/v2/pages/66/', '/locations/london/'),
    (67, 'locations.LocationPage', 'wellington', 'Selfoss', '2019-02-11T23:15:58.149000Z', 'en', '/api/v2/pages/67/', '/locations/wellington/'),
    (78, 'locations.LocationPage', 'hofn', 'Höfn', '2019-02-11T23:10:22.386000Z', 'en', '/api/v2/pages/78/', '/locations/hofn/'),
    (79, 'locations.LocationPage', 'akranes', 'Akranes', '2019-02-11T23:10:22.386000Z', 'en', '/api/v2/pages/79/', '/locations/akranes/'),
    (61, 'blog.BlogIndexPage', 'blog', 'Blog', '2019-02-10T16:25:47.179000Z', 'en', '/api/v2/pages/61/', '/blog/'),
    (62, 'blog.BlogPage', 'wild-yeast', 'Tracking Wild Yeast', '2019-02-10T16:26:58.040000Z', 'en', '/api/v2/pages/62/', '/blog/wild-yeast/'),
    (68, 'blog.BlogPage', 'bread-circuses', 'Bread and Circuses', '2019-02-15T07:42:52.978000Z', 'en', '/api/v2/pages/68/', '/blog/bread-circuses/'),
    (72, 'blog.BlogPage', 'icelandic-baking', 'The Great Icelandic Baking Show', '2019-02-21T08:07:11.832000Z', 'en', '/api/v2/pages/72/', '/blog/icelandic-baking/'),
    (73, 'blog.BlogPage', 'joy-baking-soda', 'The Joy of (Baking) Soda', '2019-02-21T08:12:04.176000Z', 'en', '/api/v2/pages/73/', '/blog/joy-baking-soda/'),
    (74, 'blog.BlogPage', 'sliced-bread', 'The Greatest Thing Since Sliced Bread', '2019-02-21T08:17:21.604000Z', 'en', '/api/v2/pages/74/', '/blog/sliced-bread/'),
    (77, 'blog.BlogPage', 'desserts-benefits', 'Desserts with Benefits', '2019-03-22T06:31:05.324000Z', 'en', '/api/v2/pages/77/', '/blog/desserts-benefits/'),
    (70, 'base.GalleryPage', 'gallery', 'Gallery', '2019-02-17T07:51:47.230000Z', 'en', '/api/v2/pages/70/', '/gallery/'),
    (69, 'base.FormPage', 'contact-us', 'Contact Us', '2019-02-15T16:55:56.085000Z', 'en', '/api/v2/pages/69/', '/contact-us/'),
    (76, 'base.StandardPage', 'about', 'About', '2019-03-17T07:03:16.637000Z', 'en', '/api/v2/pages/76/', '/about/'),
]

# (id, type, title, tags, download_url, detail_url path)
IMAGES = [
    (8, 'wagtailimages.Image', 'Roberta Johnson', (), '/media/original_images/roberta_johnson.jpeg', '/api/v2/images/8/'),
    (9, 'wagtailimages.Image', 'Breads 1', (), '/media/original_images/breads1.jpg', '/api/v2/images/9/'),
    (10, 'wagtailimages.Image', 'Breads 2', (), '/media/original_images/breads2.jpg', '/api/v2/images/10/'),
    (11, 'wagtailimages.Image', 'Breads 3', (), '/media/original_images/breads3.jpg', '/api/v2/images/11/'),
    (12, 'wagtailimages.Image', 'Breads 4', (), '/media/original_images/breads4.jpg', '/api/v2/images/12/'),
    (14, 'wagtailimages.Image', 'Breads 5', (), '/media/original_images/bread5.jpg', '/api/v2/images/14/'),
    (15, 'wagtailimages.Image', 'Breads 6', (), '/media/original_images/bread6.jpg', '/api/v2/images/15/'),
    (21, 'wagtailimages.Image', 'Yeast', (), '/media/original_images/yeast.jpg', '/api/v2/images/21/'),
    (22, 'wagtailimages.Image', 'Bedouins', (), '/media/original_images/Bedouins_making_bread.jpg', '/api/v2/images/22/'),
    (23, 'wagtailimages.Image', 'Ølandshvedebrød', (), '/media/original_images/Olandshvedebrod_6082070226.jpg', '/api/v2/images/23/'),
    (24, 'wagtailimages.Image', 'Soda Bread', (), '/media/original_images/soda_bread.jpg', '/api/v2/images/24/'),
    (25, 'wagtailimages.Image', 'Sandwich Bread', (), '/media/original_images/sliced.jpg', '/api/v2/images/25/'),
    (26, 'wagtailimages.Image', 'Anadama_bread', (), '/media/original_images/Anadama_bread_1.jpg', '/api/v2/images/26/'),
    (28, 'wagtailimages.Image', 'Appam', (), '/media/original_images/Appam_served_with_Coconut_Milk_in_Tamil_Nadu.JPG', '/api/v2/images/28/'),
    (29, 'wagtailimages.Image', 'Arepa', (), '/media/original_images/Arepa_asada.JPG', '/api/v2/images/29/'),
    (30, 'wagtailimages.Image', 'Bagel', (), '/media/original_images/Bagel.jpg', '/api/v2/images/30/'),
    (31, 'wagtailimages.Image', 'Baguette', (), '/media/original_images/Baguette_de_pain_WikiCheese_Lausanne.jpg', '/api/v2/images/31/'),
    (32, 'wagtailimages.Image', 'Bammies', (), '/media/original_images/Bammies.jpg', '/api/v2/images/32/'),
    (33, 'wagtailimages.Image', 'Bazin', (), '/media/original_images/Bazin.jpg', '/api/v2/images/33/'),
    (34, 'wagtailimages.Image', 'Bunanpankatori', (), '/media/original_images/Bean-jam-bunanpankatori-cityjapan.JPG', '/api/v2/images/34/'),
    (35, 'wagtailimages.Image', 'Belgian Waffle', (), '/media/original_images/Belgische_waffeln.jpg', '/api/v2/images/35/'),
    (36, 'wagtailimages.Image', 'Afghan Bolani', (), '/media/original_images/Bolani_Afghan_bread_01.jpg', '/api/v2/images/36/'),
    (37, 'wagtailimages.Image', 'Misc Breads', (), '/media/original_images/Breads_1.jpg', '/api/v2/images/37/'),
    (39, 'wagtailimages.Image', 'Rye Bread', (), '/media/original_images/Sourdough_rye_with_walnuts.jpg', '/api/v2/images/39/'),
    (40, 'wagtailimages.Image', 'Bhakri', (), '/media/original_images/Bhakri_1.jpg', '/api/v2/images/40/'),
    (41, 'wagtailimages.Image', 'Sprint Crew', (), '/media/original_images/sprint_crew.jpg', '/api/v2/images/41/'),
    (42, 'wagtailimages.Image', 'Baking Soda', (), '/media/original_images/bakingsoda.jpg', '/api/v2/images/42/'),
    (43, 'wagtailimages.Image', 'Boston Cream Pie', (), '/media/original_images/bostoncream.jpg', '/api/v2/images/43/'),
    (44, 'wagtailimages.Image', 'Image by Ævar Guðmundsson', (), '/media/original_images/aevar-gudmundsson-selfoss.jpg', '/api/v2/images/44/'),
    (45, 'wagtailimages.Image', 'Image by Sverrir Thorolfsson', (), '/media/original_images/reykjavik-sverrir-thorolfsson.jpg', '/api/v2/images/45/'),
    (46, 'wagtailimages.Image', 'Glacier descending near Hof', (), '/media/original_images/hof-cornell-university-filter.jpg', '/api/v2/images/46/'),
    (47, 'wagtailimages.Image', 'Old buildings above Vik', (), '/media/original_images/vik.jpg', '/api/v2/images/47/'),
    (48, 'wagtailimages.Image', 'Höfn from above', (), '/media/original_images/Hofn.jpg', '/api/v2/images/48/'),
    (49, 'wagtailimages.Image', 'Akranes', (), '/media/original_images/Akranes.jpg', '/api/v2/images/49/'),
    (51, 'wagtailimages.Image', 'Muddy Waters', (), '/media/original_images/muddy_waters_hUPkmSW.jpg', '/api/v2/images/51/'),
    (52, 'wagtailimages.Image', 'Olivia Ava', (), '/media/original_images/olivia_ava.jpeg', '/api/v2/images/52/'),
    (53, 'wagtailimages.Image', "Lightnin' Hopkins", (), '/media/original_images/lightnin_hopkins.jpg', '/api/v2/images/53/'),
]
