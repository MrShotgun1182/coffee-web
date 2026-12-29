from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import UserModel
from catalog.models import CategoryModel, Favorite, ProductModel, ProductOffer, OriginModel


class FavoriteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = UserModel.objects.create_user("09121112233", "Sample-pass-24!")
        cls.product = ProductModel.objects.create(
            category=CategoryModel.objects.create(name="Coffee"),
            name="Beans", sku="beans", unit="kg", sale_price_toman=72000,
        )

    def test_same_offer_on_every_product_card(self):
        self.client.force_login(self.owner)
        Favorite.objects.create(owner=self.owner, product=self.product)
        self.product.origins.add(OriginModel.objects.get(code="ET"))
        other = ProductModel.objects.create(
            category=self.product.category, name="Tea", sku="tea", unit="kg", sale_price_toman=30000,
        )
        from catalog.models import ProductComparisonSuggestion
        ProductComparisonSuggestion.objects.create(source=self.product, target=other)
        ProductOffer.objects.create(product=self.product, percent=10, quota=10)
        with self.settings(STOREFRONT_OFFERS=True):
            for url in (
                "/", reverse("catalog:product-list"), reverse("coffee-origins") + "?country=ET",
                reverse("accounts:profile") + "?tab=favorites",
                reverse("catalog:compare", args=[self.product.pk, other.pk]),
            ):
                with self.subTest(url=url):
                    response = self.client.get(url)
                    self.assertTemplateUsed(response, "catalog/product_card.html")
                    self.assertContains(response, reverse("cart:add", args=[self.product.pk]))
                    self.assertNotContains(response, 'class="compare-link"')
                    self.assertContains(response, "<b>۶۴٬۸۰۰</b>", count=1)
                    self.assertContains(response, reverse("catalog:favorite-remove", args=[self.product.pk]))

    def test_unique_and_cascade(self):
        Favorite.objects.create(owner=self.owner, product=self.product)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Favorite.objects.create(owner=self.owner, product=self.product)
        self.product.delete()
        self.assertFalse(Favorite.objects.exists())

    def test_owner_only_retries_and_return(self):
        save = reverse("catalog:favorite-save", args=[self.product.pk])
        remove = reverse("catalog:favorite-remove", args=[self.product.pk])
        target = "/products/?page=2&q=coffee"
        self.assertTrue(self.client.post(save).url.startswith(reverse("accounts:login")))
        self.assertFalse(Favorite.objects.exists())
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(save).status_code, 405)
        for _ in range(2):
            self.assertEqual(self.client.post(save, {"next": target}).url, target)
        self.assertEqual(Favorite.objects.count(), 1)
        other = UserModel.objects.create_user("09121112234", "Sample-pass-24!")
        self.client.force_login(other)
        self.assertEqual(self.client.post(remove, {"next": "//example.org"}).url,
                         reverse("catalog:product-list"))
        self.assertTrue(Favorite.objects.filter(owner=self.owner).exists())
        self.client.force_login(self.owner)
        for _ in range(2):
            self.client.post(remove)
        self.assertFalse(Favorite.objects.exists())

    def test_visibility_and_csrf(self):
        url = reverse("catalog:favorite-save", args=[self.product.pk])
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.owner)
        self.assertEqual(client.post(url).status_code, 403)
        self.client.force_login(self.owner)
        CategoryModel.objects.update(is_active=False)
        self.assertEqual(self.client.post(url).status_code, 404)
        self.assertFalse(Favorite.objects.exists())

    def test_scoped_batched_membership_and_newest_first(self):
        from catalog.repositories.product_repository import favorite_page, mark_favorites

        other = UserModel.objects.create_user("09121112234", "Sample-pass-24!")
        products = [self.product]
        for i in range(12):
            products.append(ProductModel.objects.create(
                category=self.product.category, sku=str(i), name=str(i), unit="kg", sale_price_toman=72000,
            ))
        for product in products:
            Favorite.objects.create(owner=self.owner, product=product)
        with self.assertNumQueries(1):
            self.assertFalse(any(p.is_favorite for p in mark_favorites(other, products)))
        with self.assertNumQueries(3):
            self.assertEqual(list(favorite_page(self.owner, 1)), products[:0:-1])
        self.assertEqual(list(favorite_page(self.owner, 2)), [self.product])
        CategoryModel.objects.update(is_active=False)
        self.assertFalse(list(favorite_page(self.owner, 1)))

    def test_guest_login_returns_without_saving(self):
        from urllib.parse import quote

        login = reverse("accounts:login")
        for target in (
            reverse("catalog:product-list") + "?q=Beans&page=1",
            reverse("catalog:product-detail", args=[self.product.pk]),
        ):
            self.client.logout()
            link = login + "?next=" + quote(target, safe="")
            self.assertContains(self.client.get(target), link)
            self.assertEqual(self.client.get(link).context["return_to"], target)
            self.assertFalse(Favorite.objects.exists())
            response = self.client.post(login, {
                "username": "09121112233", "password": "Sample-pass-24!", "next": target,
            })
            self.assertEqual(response.url, target)
            self.assertFalse(Favorite.objects.exists())
        self.client.logout()
        self.assertEqual(self.client.get(login, {"next": "https://example.org"}).context["return_to"], "")

    def test_gallery_and_controls_across_sessions(self):
        listing = reverse("catalog:product-list") + "?q=Beans&page=1"
        detail = reverse("catalog:product-detail", args=[self.product.pk])
        gallery = reverse("accounts:profile") + "?tab=favorites"
        save = reverse("catalog:favorite-save", args=[self.product.pk])
        remove = reverse("catalog:favorite-remove", args=[self.product.pk])
        self.assertEqual(self.client.get(gallery).status_code, 302)
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(gallery), "favorite-empty")
        self.product.is_orderable = False
        self.product.save()
        self.assertRedirects(self.client.post(save, {"next": listing}), listing)
        self.client.logout()
        self.client.force_login(self.owner)
        for url in (listing, detail, gallery):
            self.assertContains(self.client.get(url), 'aria-pressed="true"')
        self.assertContains(self.client.get(gallery), "ناموجود")
        self.assertRedirects(self.client.post(remove, {"next": detail}), detail)
        self.assertContains(self.client.get(listing), 'aria-pressed="false"')
        self.client.post(save, {"next": detail})
        self.assertContains(self.client.get(listing), 'aria-pressed="true"')
        self.assertRedirects(self.client.post(remove, {"next": gallery}), gallery)
        self.assertContains(self.client.get(gallery), "favorite-empty")
