from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from cart.models import CartLineModel
from catalog.models import CategoryModel, ProductModel, ProductComparisonSuggestion as Link


class ComparisonTests(TestCase):
    def setUp(self):
        category = CategoryModel.objects.create(name="سیروپ")
        common = dict(category=category, unit="piece", sale_price_toman=750000)
        self.first = ProductModel.objects.create(
            name="وانیل", sku="A", brand="مونین", description="مناسب لاته", min_order_quantity=2, **common,
        )
        self.second = ProductModel.objects.create(name="کارامل", sku="B", is_orderable=True, **common)
        self.url = reverse("catalog:compare", args=[self.first.pk, self.second.pk])

        self.detail = reverse("catalog:product-detail", args=[self.first.pk])
        self.link = Link.objects.create(source=self.first, target=self.second)

    def test_legacy_selection(self):
        listing = self.client.get(reverse("catalog:product-list"), {
            "compare": ["bad", self.first.pk], "q": "کارامل", "discounted": "1",
        })
        self.assertRedirects(listing, "/products/?q=کارامل&discounted=1", fetch_redirect_response=False)

    def test_unavailable_source(self):
        self.first.is_orderable = False
        self.first.save()
        self.assertContains(self.client.get(self.detail), self.url)
        page = self.client.get(self.url)
        self.assertContains(page, "برند:", count=1)
        self.assertContains(page, "مناسب لاته", count=1)
        self.assertContains(page, "ناموجود")
        self.assertNotContains(page, reverse("cart:add", args=[self.first.pk]))
        self.assertContains(page, reverse("cart:add", args=[self.second.pk]))
        self.assertEqual(page.context["products"], [self.first, self.second])

    def test_distinct_public_products_required(self):
        same = reverse("catalog:compare", args=[self.first.pk, self.first.pk])
        self.assertEqual(self.client.get(same).status_code, 404)
        CategoryModel.objects.filter(pk=self.first.category_id).update(is_active=False)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_each_form_adds_its_own_minimum(self):
        self.second.is_orderable = True
        self.second.save()
        self.client.force_login(UserModel.objects.create_user("09123456789", "Example-pass-123!"))
        page = self.client.get(self.url)
        for product in (self.first, self.second):
            url = reverse("cart:add", args=[product.pk])
            self.assertContains(page, url)
            self.assertRedirects(self.client.post(url, {"quick": "1"}), reverse("cart:detail"))
            self.assertEqual(CartLineModel.objects.get(product=product).quantity, product.min_order_quantity)

    def test_current_direction_and_lifecycle(self):
        reverse_url = reverse("catalog:compare", args=[self.second.pk, self.first.pk])
        self.assertEqual(self.client.head(reverse_url).status_code, 302)
        self.assertEqual(self.client.head(self.url).status_code, 200)
        self.second.is_active = False
        self.second.save()
        self.assertNotContains(self.client.get(self.detail), self.second.name)
        self.assertRedirects(self.client.get(self.url), self.detail)
        self.second.is_active = True
        self.second.save()
        self.assertContains(self.client.get(self.detail), self.url)
        Link.objects.create(source=self.second, target=self.first)
        self.assertContains(self.client.get(reverse_url), "پیشنهاد فروشگاه")
        self.link.delete()
        stale = self.client.get(self.url, follow=True)
        self.assertContains(stale, "این مقایسه دیگر در دسترس نیست.")
        self.assertNotContains(self.client.get(self.detail), "این مقایسه دیگر در دسترس نیست.")
        self.second.delete()
        self.assertTrue(ProductModel.objects.filter(pk=self.first.pk).exists())
        self.assertFalse(Link.objects.exists())
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_hidden_parent_and_replacement(self):
        parent = CategoryModel.objects.create(name="Hidden", is_active=False)
        self.second.category = CategoryModel.objects.create(name="Leaf", parent=parent)
        self.second.save()
        self.assertNotContains(self.client.get(self.detail), self.second.name)
        self.assertEqual(self.client.head(self.url).status_code, 404)
        parent.is_active = True
        parent.save()
        self.assertContains(self.client.get(self.detail), self.url)
        third = ProductModel.objects.create(
            name="Third", sku="C", category=self.first.category, unit="kg", sale_price_toman=300,
        )
        self.link.target = third
        self.link.save()
        self.assertRedirects(self.client.get(self.url), self.detail)
        self.assertContains(self.client.get(self.detail), reverse("catalog:compare", args=[self.first.pk, third.pk]))

    def test_expired_offer_and_product_lifecycle(self):
        from django.db.models import ProtectedError
        from django.utils import timezone
        from catalog.models import ProductOffer

        self.second.sku = "NEW"
        self.second.save()
        ProductOffer.objects.create(product=self.second, percent=10, quota=10, ends_at=timezone.now())
        page = self.client.get(self.url)
        self.assertContains(page, self.second.name)
        self.assertNotContains(page, "data-limit=")
        self.assertIn("no-store", page.headers["Cache-Control"])
        with self.assertRaises(ProtectedError):
            self.second.delete()
        self.assertTrue(Link.objects.exists())

    def test_recreation_does_not_restore_pair(self):
        self.second.delete()
        ProductModel.objects.create(name="B", sku="B", unit="kg", category=self.first.category, sale_price_toman=10)
        self.assertNotContains(self.client.get(self.detail), 'class="compare-link"')
