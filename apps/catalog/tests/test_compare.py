from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from cart.models import CartLineModel
from catalog.models import CategoryModel, ProductModel


class ComparisonTests(TestCase):
    def setUp(self):
        category = CategoryModel.objects.create(name="سیروپ")
        common = dict(category=category, unit="piece", sale_price_toman=750000)
        self.first = ProductModel.objects.create(
            name="وانیل", sku="A", brand="مونین", description="مناسب لاته", min_order_quantity=2, **common,
        )
        self.second = ProductModel.objects.create(name="کارامل", sku="B", is_orderable=False, **common)
        self.url = reverse("catalog:compare", args=[self.first.pk, self.second.pk])

    def test_select_through_search_and_render_independent_cards(self):
        listing = self.client.get(reverse("catalog:product-list"), {"compare": self.first.pk, "q": "کارامل"})
        self.assertContains(listing, self.url)
        self.assertNotContains(listing, 'class="compare-link"')
        page = self.client.get(self.url)
        self.assertContains(page, "برند:", count=1)
        self.assertContains(page, "مناسب لاته", count=1)
        self.assertContains(page, "ناموجود")
        self.assertContains(page, reverse("cart:add", args=[self.first.pk]))
        self.assertNotContains(page, reverse("cart:add", args=[self.second.pk]))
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
