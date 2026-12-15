from django.contrib.staticfiles import finders
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from catalog.coffee_guide import COFFEES


class CoffeeGuideTests(SimpleTestCase):
    def test_public_directory_without_database(self):
        response = self.client.get('/coffees/')
        self.assertContains(response, 'به‌زودی')
        self.assertContains(response, 'class="catalog-card"', count=16)
        self.assertEqual(len({coffee.slug for coffee in COFFEES}), 16)
        for coffee in COFFEES:
            with self.subTest(slug=coffee.slug):
                self.assertContains(response, f'<h2>{coffee.fa}</h2>')
                self.assertContains(response, f'>{coffee.en}</bdi>')
                self.assertTrue(finders.find(f'guide/{coffee.slug}.webp'))


class CoffeeBannerTests(TestCase):
    def test_empty_store_still_links_to_guide(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, f'href="{reverse("coffee-guide")}"')
        self.assertTrue(finders.find('guide/banner.webp'))


class CoffeeDetailTests(SimpleTestCase):
    def test_published_profiles_and_navigation(self):
        from catalog.coffee_profiles import PROFILES

        guide = self.client.get(reverse("coffee-guide"))
        self.assertTrue({"mocha", "espresso", "americano", "latte", "cappuccino"} <= PROFILES.keys())
        for coffee in COFFEES:
            url = reverse("coffee-detail", args=[coffee.slug])
            with self.subTest(slug=coffee.slug):
                if coffee.slug not in PROFILES:
                    self.assertNotContains(guide, f'href="{url}"')
                    self.assertEqual(self.client.get(url).status_code, 404)
                    continue
                self.assertContains(guide, f'href="{url}"')
                response = self.client.get(url)
                self.assertContains(response, f"<title>معرفی و طرز تهیه {coffee.fa}")
                self.assertContains(response, 'href="/coffees/"')
                self.assertTrue(finders.find(f"guide/details/{coffee.slug}.webp"))
                profile = PROFILES[coffee.slug]
                self.assertEqual(len(set(profile.related)), 2)
                for other in profile.related:
                    self.assertIn(other, PROFILES)
                    self.assertNotEqual(other, coffee.slug)
                    self.assertContains(response, f'href="/coffees/{other}/"')
                for step in profile.steps:
                    self.assertContains(response, step)

    def test_invalid_slug(self):
        self.assertEqual(self.client.get("/coffees/unknown/").status_code, 404)
