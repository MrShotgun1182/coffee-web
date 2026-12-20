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
        with TemporaryDirectory() as media, self.settings(DEBUG=True, MEDIA_ROOT=media):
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
        with TemporaryDirectory() as media, self.settings(DEBUG=True, MEDIA_ROOT=media):
            call_command("seed_demo", catalog_only=True, stdout=StringIO())
            previous = set(ProductModel.objects.values_list("pk", "name"))
            call_command("seed_showcase", stdout=StringIO())
            products = ProductModel.objects.filter(sku__startswith="SHOW-").select_related(
                "category__parent",
            ).prefetch_related("images", "origins")
            leaves = CategoryModel.objects.filter(parent__is_active=True, is_active=True)
            self.assertEqual(leaves.count(), 27)
            self.assertEqual(Counter(p.category_id for p in products), {leaf.pk: 24 for leaf in leaves})
            self.assertEqual(len({p.name for p in products}), 648)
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
            self.assertEqual(len(files), 648)
            self.assertGreaterEqual(sum("/photos/" in name for name in files), 72)
            for origin in OriginModel.objects.all():
                self.assertTrue(origin.products.exists())
            self.assertTrue(previous.issubset(ProductModel.objects.values_list("pk", "name")))
            edited = products[0]
            edited.name = "ویرایش مدیر"
            edited.save()
            call_command("seed_showcase", stdout=StringIO())
            edited.refresh_from_db()
            self.assertEqual(edited.name, "ویرایش مدیر")
            self.assertEqual(ProductModel.objects.count(), 648 + len(previous))
