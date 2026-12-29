from datetime import date, time
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from PIL import Image

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import UserModel
from catalog.models import CategoryModel, ProductImageModel, ProductModel
from catalog.repositories import GetOrderableProductRepository
from orders.models import OrderItemModel, OrderModel


def UploadImage(name):
    buffer = BytesIO()
    Image.new("RGB", (4, 4), "brown").save(buffer, "PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


class ProductManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = UserModel.objects.create_user("09121111111")
        cls.staff.is_staff = True
        cls.staff.save(update_fields=["is_staff"])
        cls.customer = UserModel.objects.create_user("09122222222")
        cls.parent = CategoryModel.objects.create(name="نوشیدنی")
        cls.category = CategoryModel.objects.create(name="قهوه", parent=cls.parent)
        cls.hidden = CategoryModel.objects.create(name="پنهان", is_active=False)
        cls.product = ProductModel.objects.create(
            name="قهوه دمی", sku="BREW-1", category=cls.category, unit="kg", sale_price_toman=45000,
        )

    def setUp(self):
        media = self.enterContext(TemporaryDirectory())
        self.enterContext(self.settings(MEDIA_ROOT=media))
        self.media = Path(media)
        self.client.force_login(self.staff)
        self.list_url = reverse("back_office:products")
        self.create_url = reverse("back_office:product_create")
        self.edit_url = reverse("back_office:product_edit", args=[self.product.pk])

    def details(self, **changes):
        return {
            "sku": "BREW-2", "name": "قهوه تازه", "category": str(self.category.pk),
            "brand": "", "description": "", "unit": "kg",
            "unit_quantity": "1", "min_order_quantity": "0.5",
            "quantity_step": "0.5", "sale_price_toman": "45000",
            "is_active": "on", "images-TOTAL_FORMS": "0", "images-INITIAL_FORMS": "0",
            **changes,
        }

    def test_staff_access_and_current_navigation(self):
        self.client.logout()
        login = reverse("accounts:login")
        for url in (self.list_url, self.create_url, self.edit_url):
            self.assertRedirects(self.client.get(url), f"{login}?next={url}")
        for user in (self.customer, self.staff):
            self.client.force_login(user)
            if user.is_staff:
                user.is_active = False
                user.save(update_fields=["is_active"])
            for url in (self.list_url, self.create_url, self.edit_url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url, self.details()).status_code, 403)
        self.assertEqual(ProductModel.objects.count(), 1)
        self.staff.is_active = True
        self.staff.save(update_fields=["is_active"])
        self.client.force_login(self.staff)
        for url in (self.list_url, self.create_url, self.edit_url):
            response = self.client.get(url)
            self.assertEqual(response.context["current_section"], "products")
            self.assertContains(response, 'aria-current="page"', count=2)
        dashboard = self.client.get(reverse("back_office:dashboard"))
        self.assertContains(dashboard, f'href="{self.list_url}"')
        self.assertEqual(dashboard.context["current_section"], "dashboard")

    def test_csrf_required_for_staff_submission(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.staff)
        self.assertEqual(client.post(self.create_url, self.details()).status_code, 403)

    def test_list_search_and_filter_use_the_full_catalog(self):
        hidden = ProductModel.objects.create(
            name="قهوه آزمایشی", sku="BREW-3", category=self.hidden, unit="kg",
            sale_price_toman=12000, is_active=False, is_orderable=False,
        )
        response = self.client.get(self.list_url)
        self.assertEqual(set(response.context["products"]), {self.product, hidden})
        for label in ("قهوه آزمایشی", "BREW-3", "پنهان", "۱۲٬۰۰۰", "غیرفعال", "غیرقابل سفارش", "ویرایش"):
            self.assertContains(response, label)
        for query in ("brew", "قهوه"):
            response = self.client.get(self.list_url, {"q": query, "category": self.hidden.pk})
            self.assertEqual(list(response.context["products"]), [hidden])
        response = self.client.get(self.list_url, {"q": "BREW-3", "category": self.category.pk})
        self.assertContains(response, "محصولی یافت نشد.")
        self.assertEqual(self.client.get(self.list_url, {"category": "invalid"}).status_code, 200)

    def test_invalid_product_details_keep_existing_values(self):
        for field, value, error_field in (
            ("category", self.parent.pk, "category"),
            ("sale_price_toman", "-1", "sale_price_toman"),
            ("sale_price_toman", "1.5", "sale_price_toman"),
            ("unit_quantity", "0", "unit_quantity"),
            ("min_order_quantity", "-1", "min_order_quantity"),
            ("quantity_step", "0", "quantity_step"),
            ("unit", "invalid", "unit"),
            ("unit", "piece", "min_order_quantity"),
        ):
            with self.subTest(field=field, value=value):
                response = self.client.post(self.edit_url, self.details(**{field: value}))
                self.assertTrue(response.context["form"].has_error(error_field))
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, "قهوه دمی")
        response = self.client.post(self.create_url, self.details(sku=self.product.sku))
        self.assertContains(response, "محصولی با این کد کالا وجود دارد.")
        self.assertEqual(ProductModel.objects.count(), 1)

    def test_create_defaults_and_edit_keep_order_snapshot(self):
        form = self.client.get(self.create_url).context["form"]
        self.assertTrue(form["is_active"].value())
        self.assertFalse(form["is_orderable"].value())
        self.assertRedirects(self.client.post(self.create_url, self.details()), self.list_url)
        product = ProductModel.objects.get(sku="BREW-2")
        self.assertTrue(product.is_active)
        self.assertFalse(product.is_orderable)
        self.assertFalse(product.images.exists())
        self.assertIsNone(GetOrderableProductRepository(product.pk))
        url = reverse("catalog:product-detail", args=[product.pk])
        self.assertContains(self.client.get(url), product.name)
        order = OrderModel.objects.create(
            customer=self.customer, checkout_attempt=uuid4(), delivery_address="Tehran",
            delivery_date=date(2026, 12, 8), delivery_window_label="Morning",
            delivery_window_start=time(8), delivery_window_end=time(10), total_toman=45000,
        )
        item = OrderItemModel.objects.create(
            order=order, product=product, product_name=product.name, sku=product.sku, unit=product.unit,
            unit_quantity=1, quantity=1, unit_price_toman=45000, amount_toman=45000,
        )
        edit = reverse("back_office:product_edit", args=[product.pk])
        self.assertRedirects(
            self.client.post(edit, self.details(sale_price_toman="79000", is_orderable="on")), self.list_url,
        )
        form = self.client.get(edit).context["form"]
        self.assertTrue(form["is_orderable"].value())
        self.assertEqual(GetOrderableProductRepository(product.pk).sale_price_toman, 79000)
        item.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual(item.unit_price_toman, 45000)
        self.assertEqual(order.total_toman, 45000)

    def test_invalid_galleries_do_not_save_product_or_files(self):
        for case in ("invalid upload", "no primary", "two primaries"):
            with self.subTest(case=case):
                data = self.details(**{
                    "images-TOTAL_FORMS": "2",
                    "images-0-image": UploadImage("first.png"), "images-0-sort_order": "0",
                    "images-1-image": UploadImage("second.png"), "images-1-sort_order": "1",
                })
                if case != "no primary":
                    data["images-0-is_primary"] = "on"
                if case == "invalid upload":
                    data["images-1-image"] = SimpleUploadedFile("bad.png", b"invalid")
                if case == "two primaries":
                    data["images-1-is_primary"] = "on"
                response = self.client.post(self.edit_url, data)
                self.assertGreater(response.context["gallery"].total_error_count(), 0)
                self.product.refresh_from_db()
                self.assertEqual(self.product.sku, "BREW-1")
                self.assertFalse(ProductImageModel.objects.exists())
                self.assertFalse(list(self.media.rglob("*.png")))

    def test_primary_replacement_order_and_file_removal(self):
        self.assertRedirects(self.client.post(self.edit_url, self.details(**{
            "images-TOTAL_FORMS": "2",
            "images-0-image": UploadImage("first.png"), "images-0-sort_order": "0",
            "images-0-is_primary": "on",
            "images-1-image": UploadImage("second.png"), "images-1-sort_order": "1",
        })), self.list_url)
        first, second = self.product.images.all()
        first_path = first.image.path
        second_path = second.image.path
        with self.captureOnCommitCallbacks(execute=True):
            self.assertRedirects(self.client.post(self.edit_url, self.details(**{
                "images-TOTAL_FORMS": "2", "images-INITIAL_FORMS": "2",
                "images-0-id": first.pk, "images-0-sort_order": "8",
                "images-1-id": second.pk, "images-1-sort_order": "2", "images-1-is_primary": "on",
                "images-1-image": UploadImage("replacement.png"),
            })), self.list_url)
        gallery = list(self.product.images.all())
        self.assertEqual([image.pk for image in gallery], [second.pk, first.pk])
        self.assertEqual([image.is_primary for image in gallery], [True, False])
        self.assertTrue(Path(first_path).exists())
        self.assertFalse(Path(second_path).exists())
        ProductImageModel.objects.filter(pk=first.pk).update(image=gallery[0].image.name)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertRedirects(self.client.post(self.edit_url, self.details(**{
                "images-TOTAL_FORMS": "2", "images-INITIAL_FORMS": "2",
                "images-0-id": second.pk, "images-0-DELETE": "on",
                "images-1-id": first.pk, "images-1-sort_order": "0", "images-1-is_primary": "on",
            })), self.list_url)
        self.assertTrue(Path(gallery[0].image.path).exists())
        self.assertEqual(self.product.images.get().pk, first.pk)

    def test_failed_image_database_save_rolls_back_product_and_upload(self):
        with patch.object(ProductImageModel, "save", side_effect=RuntimeError("simulated failure")):
            with self.assertRaises(RuntimeError):
                self.client.post(self.edit_url, self.details(**{
                    "images-TOTAL_FORMS": "1", "images-0-image": UploadImage("primary.png"),
                    "images-0-sort_order": "0", "images-0-is_primary": "on",
                }))
        self.product.refresh_from_db()
        self.assertEqual(self.product.sku, "BREW-1")
        self.assertFalse(self.product.images.exists())
        self.assertFalse(list(self.media.rglob("*.png")))

    def test_inherited_and_custom_attributes(self):
        for node, label in [(self.parent, "حجم"), (self.category, "طعم")]:
            response = self.client.post(reverse("back_office:category_edit", args=[node.pk]), {
                "name": node.name, "parent": node.parent_id or "", "sort_order": 0, "is_active": "on",
                "attribute_label": [label], "attribute_id": [""],
            })
            self.assertRedirects(response, reverse("back_office:categories"))
        product = ProductModel.objects.get(pk=self.product.pk)
        volume, flavor = product.category.effective_fields
        data = self.details(attribute_label=["بسته‌بندی"], attribute_value=["شیشه‌ای"])
        data["spec_" + volume["id"]] = "۷۰۰ میلی‌لیتر"
        data["spec_" + flavor["id"]] = "وانیل"
        self.assertRedirects(self.client.post(self.edit_url, data), self.list_url)
        product.refresh_from_db()
        self.assertEqual(product.specifications, [
            ("حجم", "۷۰۰ میلی‌لیتر"), ("طعم", "وانیل"), ("بسته‌بندی", "شیشه‌ای"),
        ])
        other = ProductModel.objects.create(
            name="دوم", sku="B", category=self.category, unit="piece", sale_price_toman=10,
        )
        from catalog.models import ProductComparisonSuggestion
        ProductComparisonSuggestion.objects.create(source=product, target=other)
        for url in (reverse("catalog:product-detail", args=[product.pk]),
                    reverse("catalog:compare", args=[product.pk, other.pk])):
            page = self.client.get(url)
            for _, value in product.specifications:
                self.assertContains(page, value, count=1)
        self.client.post(reverse("back_office:category_edit", args=[self.parent.pk]), {
            "name": self.parent.name, "sort_order": 0, "is_active": "on",
            "attribute_label": ["حجم بطری"], "attribute_id": [volume["id"]],
        })
        product.refresh_from_db()
        self.assertEqual(product.specifications[0], ("حجم بطری", "۷۰۰ میلی‌لیتر"))
        product.category = self.hidden
        self.assertEqual(product.specifications, [("بسته‌بندی", "شیشه‌ای")])

    def test_incomplete_or_duplicate_attributes_are_rejected(self):
        for values in (["یک", ""], ["یک", "دو"]):
            response = self.client.post(self.edit_url, self.details(
                attribute_label=["رنگ", "رنگ"], attribute_value=values,
            ))
            self.assertTrue(response.context["form"].non_field_errors())
        self.product.refresh_from_db()
        self.assertEqual(self.product.custom_attributes, [])

    def test_move_then_clear_last_custom_pair(self):
        self.parent.attribute_fields = [{"id": "volume", "label": "حجم"}]
        self.parent.save()
        self.category.attribute_fields = [{"id": "flavor", "label": "طعم"}]
        self.category.save()
        sibling = CategoryModel.objects.create(name="آب", parent=self.parent)
        self.product.attribute_values = {"volume": "۵۰۰", "flavor": "وانیل"}
        self.product.save()
        data = self.details(category=str(sibling.pk), attribute_label=["رنگ"], attribute_value=["آبی"])
        self.assertRedirects(self.client.post(self.edit_url, data), self.list_url)
        self.product.refresh_from_db()
        self.assertEqual(self.product.specifications, [("حجم", "۵۰۰"), ("رنگ", "آبی")])
        data.update(attribute_label=[""], attribute_value=[""], spec_volume="")
        self.assertRedirects(self.client.post(self.edit_url, data), self.list_url)
        self.product.refresh_from_db()
        self.assertEqual(self.product.specifications, [])

    def test_comparison_editor(self):
        from catalog.models import ProductComparisonSuggestion as Link
        lookup = reverse("back_office:comparison_candidates")
        self.assertEqual(Client().get(lookup, {"q": "BREW"}).status_code, 302)
        visitor = Client()
        visitor.force_login(self.customer)
        self.assertEqual(visitor.get(lookup, {"q": "BREW"}).status_code, 403)
        self.assertEqual(self.client.get(lookup, {"page": -1, "q": "test"}).status_code, 400)
        params = {"q": "BREW", "category": self.category.pk}
        self.assertEqual(self.client.get(lookup, params).json()["items"][0]["id"], str(self.product.pk))
        data = self.details(choice="set", revision="empty", target_id=self.product.pk)
        self.assertRedirects(self.client.post(self.create_url, data), self.list_url)
        link = Link.objects.get()
        url = reverse("back_office:product_edit", args=[link.source_id])
        self.assertContains(self.client.get(url), str(link.revision))
        self.assertEqual(self.client.post(url, self.details(choice="clear", revision="empty")).status_code, 200)
        for key in ["bad", link.source_id, uuid4(), [self.product.pk, self.product.pk]]:
            response = self.client.post(url, self.details(choice="set", revision=link.revision, target_id=key))
            self.assertTrue(response.context["form"].non_field_errors())
        self.product.is_active = False
        self.product.save()
        self.assertContains(self.client.get(url), "توقف نمایش")
        self.assertRedirects(self.client.post(url, self.details()), self.list_url)
        self.assertTrue(Link.objects.exists())
        self.assertRedirects(self.client.post(url, self.details(choice="clear", revision=link.revision)), self.list_url)
        self.assertFalse(Link.objects.exists())
