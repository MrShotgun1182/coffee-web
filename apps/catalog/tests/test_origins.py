from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from catalog.models import CategoryModel, OriginModel, ProductModel


class OriginTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.et = OriginModel.objects.get(code="ET")
        cls.br = OriginModel.objects.get(code="BR")
        cls.parent = CategoryModel.objects.create(name="Parent")
        cls.category = CategoryModel.objects.create(name="Child", parent=cls.parent)
        cls.blend = cls.product("Blend")

    @classmethod
    def product(cls, name):
        return ProductModel.objects.create(
            name=name, sku=name, category=cls.category, unit="kg", sale_price_toman=300,
        )

    def page(self, code="ET"):
        return self.client.get(reverse("coffee-origins"), {"country": code})

    def test_published_selection_and_missing_photo(self):
        self.assertEqual(self.client.get(reverse("coffee-origins")).context["selected"], self.et)
        self.assertEqual(self.page("invalid").context["selected"], self.et)
        self.et.photo = "origins/not-found.jpg"
        self.et.save()
        self.assertContains(self.page(), "origins/ET.webp")
        OriginModel.objects.exclude(code="BR").update(is_published=False)
        self.assertEqual(self.page().context["selected"], self.br)
        OriginModel.objects.update(is_published=False)
        self.assertContains(self.page(), "در دسترس نیست")

    def test_blend_preview_and_visibility(self):
        self.assertContains(self.page(), "برای سفارش موجود نیست")
        self.blend.origins.add(self.et, self.br)
        for code in ("ET", "BR"):
            self.assertEqual(list(self.page(code).context["products"]), [self.blend])
        other = self.product("Second")
        self.et.products.add(other)
        response = self.page()
        self.assertContains(response, "<details>")
        self.assertContains(response, 'class="origin-product"', count=2)
        self.assertLess(response.content.index(b"</article>"), response.content.index(b"<details>"))
        for product in (self.blend, other):
            self.assertContains(response, reverse("catalog:product-detail", args=[product.pk]))
        for obj, flag in ((self.blend, "is_active"), (self.blend, "is_orderable"),
                          (self.parent, "is_active"), (self.category, "is_active")):
            setattr(obj, flag, False)
            obj.save()
            response = self.page("BR")
            self.assertContains(response, "برای سفارش موجود نیست")
            self.assertNotContains(response, str(self.blend.pk))
            setattr(obj, flag, True)
            obj.save()

    def test_elevation_validation(self):
        for low, high in ((-1, 200), (200, 100), (1, -2)):
            self.et.elevation_min, self.et.elevation_max = low, high
            with self.assertRaises(ValidationError):
                self.et.full_clean()

    def test_home_and_access(self):
        customer = UserModel.objects.create_user("09121112233", "Sample-pass-24!")
        for signed_in in (False, True):
            if signed_in:
                self.client.force_login(customer)
            for active in (True, False):
                ProductModel.objects.update(is_active=active)
                home = self.client.get(reverse("home"))
                self.assertContains(home, 'href="/coffee-origins/"')
                self.assertContains(home, "قهوه‌ت از کجا میاد؟")
                self.assertContains(home, 'class="origin-pin ', count=4)
                self.assertNotContains(home, "explorer.js")
                self.assertLess(home.content.index(b'guide-title'), home.content.index(b'origin-title'))
                self.assertContains(self.page(), "Ethiopia")
        customer.is_staff = True
        customer.save()
        url = reverse("admin:catalog_originmodel_change", args=[self.et.pk])
        self.assertEqual(self.client.post(url, {}).status_code, 403)
