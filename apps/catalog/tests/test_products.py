from decimal import Decimal
from io import BytesIO
from tempfile import TemporaryDirectory
from uuid import uuid4

from PIL import Image
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from accounts import models as accounts_models
from catalog import actions as catalog_actions
from catalog import models as catalog_models


def create_category(name: str, parent: catalog_models.CategoryModel | None = None) -> catalog_models.CategoryModel:
    category = catalog_models.CategoryModel(name=name, parent=parent)
    catalog_actions.SaveCategoryAction(category)
    return category


def image_upload(name: str) -> SimpleUploadedFile:
    stream = BytesIO()
    Image.new("RGB", (4, 4), "brown").save(stream, "PNG")
    return SimpleUploadedFile(name, stream.getvalue(), content_type="image/png")


class ProductTests(TestCase):
    def test_quick_add_and_switch_from_child_to_another_root(self):
        from cart.repositories import ListCartLinesRepository

        customer = accounts_models.UserModel.objects.create_user("09121112233", "Sample-pass-24!")
        self.client.force_login(customer)
        beans = self.product(min_order_quantity=Decimal("0.5"), quantity_step=Decimal("0.25"))
        dairy = create_category("Dairy")
        milk = self.product(name="Milk", category=create_category("Whole milk", dairy))
        url = reverse("catalog:product-list")
        response = self.client.get(url, {"category_id": self.category.pk})
        self.assertContains(response, f"category_id={dairy.pk}")
        self.assertContains(response, 'aria-current="page"', count=3)
        for product in (beans, beans, milk):
            response = self.client.post(reverse("cart:add", args=[product.pk]), {"quick": "1"},
                                        headers={"Accept": "application/json"})
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 2)
        response = self.client.get(url, {"category_id": dairy.pk})
        self.assertContains(response, str(self.root.pk))
        self.assertNotContains(response, str(self.category.pk))
        self.assertEqual({line.product_id: line.quantity for line in ListCartLinesRepository(customer.pk)},
                         {beans.pk: Decimal("2"), milk.pk: Decimal("1")})

    def test_card_changes_one_step_and_removes_only_at_minimum(self):
        from cart.repositories import ListCartLinesRepository

        customer = accounts_models.UserModel.objects.create_user("09121112233", "Sample-pass-24!")
        self.client.force_login(customer)
        for product in (self.product(), self.product(name="Beans", min_order_quantity=Decimal("0.5"),
                                                     quantity_step=Decimal("0.25"))):
            url = reverse("cart:add", args=[product.pk])
            minimum = Decimal(1)
            for change, expected in (("add", minimum), ("add", minimum + 1),
                                     ("decrease", minimum), ("decrease", 0), ("decrease", 0)):
                response = self.client.post(url, {"quick": "1", "change": change},
                                            headers={"Accept": "application/json"})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(Decimal(response.json()["quantity"]), expected)
                self.assertEqual(response.json()["count"], int(bool(expected)))
                lines = ListCartLinesRepository(customer.pk)
                self.assertEqual([line.quantity for line in lines], [expected] if expected else [])

    def test_weighted_product_detail_starts_at_one_whole_unit(self):
        product = self.product(min_order_quantity=Decimal("0.5"), quantity_step=Decimal("0.25"))
        response = self.client.get(reverse("catalog:product-detail", args=[product.pk]))
        self.assertContains(response, 'min="1" step="1" value="1"')
        self.assertEqual(response.context["initial_amount"], product.sale_price_toman)

    def test_directory_defaults_and_hidden_branches(self):
        self.product()
        empty = create_category("Empty", self.root)
        directory = reverse("catalog:categories")
        response = self.client.get(directory)
        self.assertContains(response, 'class="collection"', count=1)
        self.assertNotContains(response, "سیروپ")
        self.assertNotContains(response, str(empty.pk))
        self.assertNotContains(self.client.get(reverse("catalog:product-list"), {"category_id": self.root.pk}), str(empty.pk))
        self.assertContains(response, f"category_id={self.category.pk}")
        self.assertContains(self.client.get(reverse("home")), f"category_id={self.root.pk}")
        self.root.is_active = False
        catalog_actions.SaveCategoryAction(self.root)
        self.assertNotContains(self.client.get(directory), str(self.category.pk))
        url = reverse("catalog:product-list")
        self.assertEqual(self.client.get(url, {"category_id": self.category.pk}).status_code, 404)

    def test_category_uuid_and_search_isolate_duplicate_labels(self):
        self.product(name="First roast")
        other = create_category("Beans", create_category("Other"))
        self.product(category=other, name="Second roast")
        url = reverse("catalog:product-list")
        for node in (self.root, self.category):
            response = self.client.get(url, {"category_id": node.pk, "q": "roast"})
            self.assertContains(response, "First roast")
            self.assertNotContains(response, "Second roast")
        self.assertContains(self.client.get(url, {"q": "Other"}), "Second roast")

    def setUp(self) -> None:
        self.root = create_category("Coffee")
        self.category = create_category("Beans", self.root)

    def product(self, **fields: object) -> catalog_models.ProductModel:
        attributes = {
            "sku": uuid4().hex,
            "name": "Roasted beans",
            "category": self.category,
            "unit": "kg",
            "sale_price_toman": 72000,
            **fields,
        }
        product = catalog_models.ProductModel(**attributes)
        catalog_actions.SaveProductAction(product)
        return product

    def test_assignment_protects_the_leaf_in_both_directions(self) -> None:
        with self.assertRaisesMessage(ValidationError, "Choose a category without children."):
            self.product(category=self.root)
        product = self.product()
        occupied_root = create_category("Filters")
        product.category = occupied_root
        catalog_actions.SaveProductAction(product)
        with self.assertRaisesMessage(ValidationError, "Move this category's products"):
            create_category("Paper filters", occupied_root)

    def test_quantity_rules_and_database_constraints(self) -> None:
        product = self.product(sku="COFFEE", min_order_quantity=Decimal("0.500"), quantity_step=Decimal("0.250"))
        for raw in ("0.500", "0.750", "1.000"):
            self.assertTrue(product.accepts_quantity(Decimal(raw)))
        for raw in ("0.250", "0.600", "NaN"):
            self.assertFalse(product.accepts_quantity(Decimal(raw)))
        pack = self.product(unit="pack", unit_quantity=Decimal("12"))
        self.assertFalse(pack.accepts_quantity(Decimal("1.5")))
        with self.assertRaises(ValidationError):
            self.product(unit="pack", quantity_step=Decimal("0.5"))
        for invalid in ({"sku": "COFFEE"}, {"sale_price_toman": -1}, {"quantity_step": 0}):
            with self.assertRaises(IntegrityError), transaction.atomic():
                self.product(**invalid)

    def test_public_availability_and_category_visibility(self) -> None:
        product_list = reverse("catalog:product-list")
        for active, orderable in ((True, True), (True, False), (False, True), (False, False)):
            product = self.product(is_active=active, is_orderable=orderable)
            detail = reverse("catalog:product-detail", args=[product.pk])
            response = self.client.get(detail)
            self.assertContains(response, "۷۲٬۰۰۰")
            if active and orderable:
                self.assertNotContains(response, "در دسترس نیست")
            else:
                self.assertContains(response, "در دسترس نیست")
            self.assertContains(self.client.get(product_list), detail)
        for category in (self.category, self.root):
            category.is_active = False
            catalog_actions.SaveCategoryAction(category)
            self.assertNotContains(self.client.get(product_list), "Roasted beans")
            self.assertEqual(self.client.get(detail).status_code, 404)
            category.is_active = True
            catalog_actions.SaveCategoryAction(category)


    def test_catalog_distinguishes_missing_photos_from_unavailable_products(self) -> None:
        available = self.product(name="Paper cups", unit="pack", unit_quantity=Decimal("50"))
        unavailable = self.product(name="Cup lids", unit="pack", is_orderable=False)
        response = self.client.get(reverse("catalog:product-list"), {"category": self.root.name})

        self.assertContains(response, "تصویری ثبت نشده", count=2)
        self.assertContains(response, "ناموجود", count=1)
        self.assertContains(response, "۷۲٬۰۰۰")
        self.assertContains(response, "بستهٔ ۵۰ عددی")
        self.assertContains(response, reverse("catalog:product-detail", args=[unavailable.pk]))
        self.assertEqual(response.context["products"], [available, unavailable])
        self.assertEqual(response.context["selected"], self.root)

    def test_product_detail_gallery_starts_with_primary_and_handles_missing_photos(self) -> None:
        product = self.product()
        url = reverse("catalog:product-detail", args=[product.pk])
        self.assertContains(self.client.get(url), "تصویری ثبت نشده")
        with TemporaryDirectory() as media, self.settings(MEDIA_ROOT=media):
            for index in range(3):
                catalog_models.ProductImageModel.objects.create(
                    product=product,
                    image=image_upload(f"view-{index}.png"),
                    alt_text=f"Photo {index}",
                    sort_order=index,
                    is_primary=index == 2,
                )
            response = self.client.get(url)
            self.assertEqual(len(response.context["product"].gallery), 3)
            self.assertContains(response, 'data-gallery-alt="Photo 2"')
            self.assertContains(response, 'aria-pressed="true"', count=1)
            self.assertContains(response, 'class="detail-thumbnail"', count=3)
            self.assertContains(response, 'alt="Photo 2"')
            self.assertLess(response.content.index(b'Photo 2'), response.content.index(b'Photo 0'))

    def test_homepage_previews_at_most_four_visible_orderable_products(self) -> None:
        self.product(name="A hidden product", is_orderable=False)
        self.product(name="B inactive product", is_active=False)
        hidden_category = create_category("Hidden category")
        hidden_category.is_active = False
        catalog_actions.SaveCategoryAction(hidden_category)
        self.product(name="C hidden category product", category=hidden_category)

        url = reverse("home")
        self.assertNotContains(self.client.get(url), 'id="homepage-products"')

        products = [self.product(name=f"Product {index}") for index in range(5)]
        response = self.client.get(url)

        self.assertEqual(response.context["products"], products[:4])
        self.assertContains(response, reverse("catalog:product-detail", args=[products[0].pk]))
        self.assertContains(response, "تصویری ثبت نشده", count=4)
        self.assertNotContains(response, products[4].name)

    def test_public_category_filter_includes_visible_descendants_only(self) -> None:
        in_category = self.product(name="Roasted beans")
        other = self.product(name="Tea leaves", category=create_category("Tea"))
        self.category.is_active = False
        hidden = self.product(name="Hidden beans")
        self.category.is_active = True
        catalog_actions.SaveCategoryAction(self.category)
        hidden_category = create_category("Decaf", self.root)
        hidden_category.is_active = False
        catalog_actions.SaveCategoryAction(hidden_category)
        hidden.category = hidden_category
        catalog_actions.SaveProductAction(hidden)
        response = self.client.get(reverse("catalog:product-list"), {"category": self.root.name})
        self.assertContains(response, in_category.name)
        self.assertNotContains(response, other.name)
        self.assertNotContains(response, hidden.name)


class ProductAdminTests(TestCase):
    def setUp(self) -> None:
        self.category = create_category("Coffee")
        self.client.force_login(accounts_models.UserModel.objects.create_superuser("09123456789", "Sample-pass-24!"))
        self.add_url = reverse("admin:catalog_productmodel_add")

    def payload(self, total: int, initial: int = 0) -> dict[str, object]:
        return {
            "sku": "BEANS", "name": "Beans", "category": self.category.pk, "unit": "pack",
            "unit_quantity": "12", "min_order_quantity": "1", "quantity_step": "1", "sale_price_toman": "72000",
            "is_active": "on", "is_orderable": "on", "images-TOTAL_FORMS": total, "images-INITIAL_FORMS": initial,
        }

    def test_empty_gallery_is_allowed(self) -> None:
        self.assertEqual(self.client.post(self.add_url, self.payload(0)).status_code, 302)
        product = catalog_models.ProductModel.objects.get()
        self.assertContains(self.client.get(reverse("catalog:product-detail", args=[product.pk])), "تصویری ثبت نشده")

    def test_nonempty_gallery_requires_one_primary(self) -> None:
        for selected in (False, True):
            payload = self.payload(2)
            for index in range(2):
                payload[f"images-{index}-image"] = image_upload(f"{index}.png")
                payload[f"images-{index}-sort_order"] = index
                if selected:
                    payload[f"images-{index}-is_primary"] = "on"
            self.assertContains(self.client.post(self.add_url, payload), "Choose exactly one primary image")
        self.assertFalse(catalog_models.ProductModel.objects.exists())

    def test_primary_replacement_is_saved_and_displayed(self) -> None:
        with TemporaryDirectory() as media, self.settings(MEDIA_ROOT=media):
            payload = self.payload(2)
            for index in range(2):
                payload[f"images-{index}-image"] = image_upload(f"{index}.png")
                payload[f"images-{index}-sort_order"] = index
            payload["images-1-is_primary"] = "on"
            response = self.client.post(self.add_url, payload)
            self.assertEqual(response.status_code, 302)
            product = catalog_models.ProductModel.objects.get()
            first, second = product.images.all()
            self.assertTrue(second.is_primary)
            self.assertTrue(second.image.storage.exists(second.image.name))
            payload = self.payload(2, 2)
            for index, image in enumerate((first, second)):
                payload[f"images-{index}-id"] = image.pk
                payload[f"images-{index}-sort_order"] = index
            payload["images-0-is_primary"] = "on"
            response = self.client.post(reverse("admin:catalog_productmodel_change", args=[product.pk]), payload)
            self.assertEqual(response.status_code, 302)
            self.assertEqual(product.images.get(is_primary=True), first)
            with self.assertRaises(IntegrityError), transaction.atomic():
                product.images.exclude(pk=first.pk).update(is_primary=True)
            response = self.client.get(reverse("catalog:product-list"))
            self.assertContains(response, first.image.url)
            self.assertNotContains(response, second.image.url)


class StorefrontHeaderTests(TestCase):
    def test_shared_header_navigation_and_search(self):
        for route in ("home", "catalog:product-list", "catalog:categories"):
            page = self.client.get(reverse(route))
            header = page.content.decode().split('<header class="storefront-header">')[1].split('</header>')[0]
            self.assertIn(f'href="{reverse("home")}" class="storefront-brand"', header)
            self.assertIn('branding/logo.webp', header)
            self.assertIn(f'action="{reverse("catalog:product-list")}"', header)
            self.assertIn('name="q"', header)
            self.assertIn('>محصولات</a>', header)
            for label in ("خانه", "دسته‌بندی‌ها", "پیشنهاد ویژه"):
                self.assertNotIn(f">{label}</a>", header)
            self.assertContains(page, "landing/header.js", count=1)


class HeroGalleryTests(TestCase):
    def test_gallery_preserves_product_links_without_direction_buttons(self):
        category = catalog_models.CategoryModel.objects.get(name="دانه قهوه")
        catalog_models.ProductModel.objects.create(
            category=category, sku="HERO", name="قهوه", unit="kg", sale_price_toman=500000,
        )
        page = self.client.get(reverse("home"))
        gallery = page.content.decode().split('class="hero-gallery"')[1].split('</section>')[0]
        self.assertIn('class="hero-playback"', gallery)
        self.assertIn('class="hero-slide"', gallery)
        self.assertIn(reverse("catalog:product-list") + "?category_id=", gallery)
        for control in ("data-prev", "data-next", "hero-controls"):
            self.assertNotIn(control, gallery)
