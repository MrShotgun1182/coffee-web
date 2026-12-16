from django.contrib.staticfiles import finders
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from catalog.coffee_guide import COFFEES


class CoffeeGuideTests(SimpleTestCase):
    def test_public_directory_without_database(self):
        response = self.client.get('/coffees/')
        self.assertContains(response, reverse("coffee-quiz"))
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
        self.assertEqual(set(PROFILES), {coffee.slug for coffee in COFFEES})
        for coffee in COFFEES:
            url = reverse("coffee-detail", args=[coffee.slug])
            with self.subTest(slug=coffee.slug):
                self.assertContains(guide, f'href="{url}"')
                response = self.client.get(url)
                self.assertContains(response, f"<title>معرفی و طرز تهیه {coffee.fa}")
                self.assertContains(response, 'href="/coffees/"')
                self.assertTrue(finders.find(f"guide/details/{coffee.slug}.webp"))
                profile = PROFILES[coffee.slug]
                cold = coffee.slug.startswith("iced-") or coffee.slug == "cold-brew"
                self.assertEqual(profile.temperature, "سرد" if cold else "گرم")
                self.assertContains(response, profile.temperature)
                self.assertEqual(len(set(profile.related)), 2)
                for other in profile.related:
                    self.assertIn(other, PROFILES)
                    self.assertNotEqual(other, coffee.slug)
                    self.assertContains(response, f'href="/coffees/{other}/"')
                for step in profile.steps:
                    self.assertContains(response, step)

    def test_invalid_slug(self):
        self.assertEqual(self.client.get("/coffees/unknown/").status_code, 404)


class CoffeeDiscoveryTests(SimpleTestCase):
    def test_metadata_and_serving_data(self):
        from catalog.coffee_profiles import PROFILES

        titles, descriptions = set(), set()
        for slug, profile in PROFILES.items():
            with self.subTest(slug=slug):
                response = self.client.get(reverse("coffee-detail", args=[slug]))
                html = response.content.decode()
                titles.add(html.split("<title>")[1].split("</title>")[0])
                descriptions.add(html.split('<meta name="description" content="')[1].split('"')[0])
                self.assertEqual(len(profile.flavors), 5)
                for name, value in profile.flavors:
                    self.assertTrue(0 <= value <= 10)
                    self.assertContains(response, name)
                    self.assertContains(response, f"--score: {value}")
                for low, high in (profile.caffeine_mg, profile.energy_kcal):
                    self.assertTrue(0 < low < high)
                self.assertContains(response, profile.prep_time)
                self.assertContains(response, "میلی‌گرم")
                self.assertContains(response, "کیلوکالری")
                self.assertEqual(profile.chocolate, "mocha" in slug)
                self.assertEqual(profile.milk, any("شیر" in item for item, _ in profile.ingredients))
        self.assertEqual(len(titles), 16)
        self.assertEqual(len(descriptions), 16)
        self.assertIn("ساعت", PROFILES["cold-brew"].prep_time)
        self.assertGreater(PROFILES["double-espresso"].caffeine_mg[0], PROFILES["espresso"].caffeine_mg[1])

    def test_filter_attributes_match_profiles(self):
        from catalog.coffee_profiles import PROFILES

        response = self.client.get(reverse("coffee-guide"))
        for temperature in ("سرد", "گرم"):
            for milk in (False, True):
                count = sum(p.temperature == temperature and p.milk == milk for p in PROFILES.values())
                key = "yes" if milk else "no"
                self.assertContains(response, f'data-temperature="{temperature}" data-milk="{key}"', count=count)


class TasteQuizTests(SimpleTestCase):
    def test_quiz_is_public_and_shares_profiles_with_results(self):
        quiz = self.client.get(reverse("coffee-quiz"))
        self.assertContains(quiz, 'id="quiz-drinks"')
        self.assertContains(quiz, "guide/coffee-quiz.js")
        self.assertContains(quiz, "id=\"quiz-loading\"")
        self.assertTrue(finders.find("guide/coffee-quiz.js"))
        self.assertTrue(finders.find("guide/match.js"))
        drinks = quiz.context["quiz_drinks"]
        self.assertEqual(len(drinks), 16)
        self.assertEqual(len({d["caption"] for d in drinks}), 16)
        self.assertEqual({d["slug"] for d in drinks}, {c.slug for c in COFFEES})
        for drink in drinks:
            with self.subTest(slug=drink["slug"]):
                response = self.client.get(drink["url"])
                self.assertEqual(response.context["quiz_drinks"], drinks)
                self.assertTrue(response.context["result_copy"])
                self.assertContains(response, 'id="recipe"')
                self.assertContains(response, "<h1>", count=1)
                self.assertTrue(finders.find("guide/" + drink["slug"] + ".webp"))
                self.assertContains(response, f'data-slug="{drink["slug"]}" hidden')
                self.assertTrue(all(0 <= n <= 10 for n in drink["ratings"]))
                if "caramel" in drink["slug"]:
                    self.assertEqual(drink["flavor"], "caramel")

    def test_guide_fallback(self):
        response = self.client.get(reverse("coffee-guide"))
        self.assertContains(response, 'id="quiz-link" hidden')
        self.assertContains(response, "<noscript>")
        self.assertNotContains(response, "به‌زودی")
