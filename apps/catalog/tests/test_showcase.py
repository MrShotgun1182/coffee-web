from collections import Counter
from io import StringIO
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from PIL import Image

from catalog.models import CategoryModel, OriginModel, ProductModel


class ShowcaseTests(TestCase):
    def test_requires_development_settings(self):
        with self.settings(DEBUG=False), self.assertRaises(CommandError):
            call_command("seed_showcase")

    def test_photo_refresh_requires_development_settings(self):
        with self.settings(DEBUG=False), self.assertRaises(CommandError):
            call_command("refresh_demo_photos")

    def test_refresh_only_original_seed_paths(self):
        with TemporaryDirectory() as media, self.settings(DEBUG=True, MEDIA_ROOT=media, RECEIPT_ROOT=media):
            call_command("seed_demo", catalog_only=True, stdout=StringIO())
            beans = ProductModel.objects.get(sku="DEMO-BEANS")
            photo = beans.images.get(is_primary=True)
            expected = f"products/demo/photos/{beans.pk}.webp"
            self.assertEqual(photo.image.name, expected)
            beans.images.update(image=f"products/demo/{beans.pk}.webp")
            milk = ProductModel.objects.get(sku="DEMO-MILK")
            milk.images.update(image="products/custom.webp")
            for _ in range(2):
                call_command("refresh_demo_photos", stdout=StringIO())
                photo.refresh_from_db()
                self.assertEqual(photo.image.name, expected)
                self.assertEqual(milk.images.get(is_primary=True).image.name, "products/custom.webp")

    def test_complete_catalog_alongside_existing_demo(self):
        with TemporaryDirectory() as media, self.settings(DEBUG=True, MEDIA_ROOT=media, RECEIPT_ROOT=media):
            call_command("seed_demo", catalog_only=True, stdout=StringIO())
            previous = set(ProductModel.objects.values_list("pk", "name"))
            call_command("seed_showcase", stdout=StringIO())
            products = ProductModel.objects.filter(sku__startswith="SHOW-").select_related(
                "category__parent",
            ).prefetch_related("images", "origins")
            leaves = CategoryModel.objects.filter(parent__is_active=True, is_active=True)
            self.assertEqual(leaves.count(), 27)
            self.assertEqual(Counter(p.category_id for p in products), {leaf.pk: 3 for leaf in leaves})
            self.assertEqual(len({p.name for p in products}), 81)
            self.assertEqual(len({p.category.parent_id for p in products}), 10)
            files = set()
            for item in products:
                self.assertTrue(item.brand and item.description and item.can_order and item.custom_attributes)
                self.assertGreater(item.sale_price_toman, 0)
                self.assertTrue(item.accepts_quantity(item.min_order_quantity))
                self.assertEqual(set(item.attribute_values), {f["id"] for f in item.category.effective_fields})
                self.assertTrue(all(k and v for k, v in item.specifications))
                self.assertEqual(item.category.parent.name == "قهوه", bool(item.origins.all()))
                image, = item.images.all()
                self.assertTrue(image.is_primary and image.alt_text)
                files.add(image.image.name)
                with Image.open(image.image.path) as photo:
                    self.assertEqual(photo.size, (800, 560))
                    photo.verify()
            self.assertEqual(len(files), 81)
            self.assertGreaterEqual(sum("/photos/" in name for name in files), 9)
            for origin in OriginModel.objects.all():
                self.assertTrue(origin.products.exists())
            self.assertTrue(previous.issubset(ProductModel.objects.values_list("pk", "name")))
            edited = products[0]
            from catalog.models import ProductComparisonSuggestion
            pair = ProductComparisonSuggestion.objects.create(source=edited, target=products[1])
            edited.name = "ویرایش مدیر"
            edited.save()
            call_command("seed_showcase", stdout=StringIO())
            edited.refresh_from_db()
            pair.refresh_from_db()
            self.assertEqual(pair.target_id, products[1].pk)
            self.assertEqual(edited.name, "ویرایش مدیر")
            self.assertEqual(ProductModel.objects.count(), 81 + len(previous))

    def test_compact_showcase_on_fresh_database(self):
        from accounts.models import CafeProfileModel, ProductSuggestionModel, PurchaseFeedbackModel
        from cart.models import CartLineModel
        from catalog.models import Favorite, ProductOffer
        from loyalty.models import Contribution, Enrollment, RewardEntry
        from orders.models import InvoiceModel, OrderModel, ReceiptModel
        from orders.receipt_storage import GetReceiptStorage

        leaf = CategoryModel.objects.get(name="دانه قهوه")
        leaf.name = "دانه اسپرسو"
        leaf.attribute_fields = [{"id": "extra", "label": "ویژگی جدید"}]
        leaf.save()
        with TemporaryDirectory() as media, self.settings(DEBUG=True, MEDIA_ROOT=media, RECEIPT_ROOT=media):
            call_command("seed_showcase", catalog_only=True, stdout=StringIO())
            self.assertFalse(CafeProfileModel.objects.exists())
            self.assertEqual(leaf.products.count(), 3)
            for _ in range(2):
                call_command("seed_showcase", replace=True, stdout=StringIO())
            self.assertEqual(ProductModel.objects.count(), 81)
            with self.settings(STOREFRONT_OFFERS=True):
                home = self.client.get("/")
                self.assertContains(home, 'data-limit="', count=3)
                self.assertContains(home, 'id="homepage-deals"')
            with self.settings(STOREFRONT_OFFERS=False):
                self.assertNotContains(self.client.get("/"), 'id="homepage-deals"')
            self.assertEqual(Favorite.objects.count(), 9)
            self.assertEqual(CartLineModel.objects.count(), 9)
            for model in (ProductOffer, CafeProfileModel, ProductSuggestionModel, PurchaseFeedbackModel,
                          OrderModel, InvoiceModel, ReceiptModel, Enrollment, Contribution, RewardEntry):
                self.assertEqual(model.objects.count(), 3, model.__name__)
            for receipt in ReceiptModel.objects.all():
                self.assertTrue(GetReceiptStorage().exists(receipt.image_key))

    def test_replace_only_removes_matching_unused_variants(self):
        from pathlib import Path
        from catalog.management.legacy_showcase import fingerprint, prune_showcase
        from catalog.management.showcase_activity import showcase_id
        from catalog.models import ProductOffer

        leaf = CategoryModel.objects.get(name="شیر")
        samples = []
        for sku in ("SHOW-unused", "SHOW-edited", "SHOW-linked", "SHOW-source", "SHOW-target"):
            samples.append(ProductModel.objects.create(
                pk=showcase_id(sku), category=leaf, sku=sku, name=sku,
                unit="liter", sale_price_toman=100000,
            ))
        with TemporaryDirectory() as directory:
            data = Path(directory)
            for product in samples:
                product.refresh_from_db()
            (data / "legacy.sha256").write_text("\n".join(fingerprint(p) for p in samples))
            samples[1].name = "ویرایش مدیر"
            samples[1].save()
            from catalog.models import ProductComparisonSuggestion
            ProductComparisonSuggestion.objects.create(source=samples[3], target=samples[4])
            ProductOffer.objects.create(product=samples[2], percent=10, quota=10)
            self.assertEqual(prune_showcase(data, set()), 1)
            self.assertEqual(set(ProductModel.objects.all()), set(samples[1:]))
