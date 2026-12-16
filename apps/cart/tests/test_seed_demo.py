from io import StringIO
from tempfile import TemporaryDirectory

from django.core.management import CommandError, call_command
from django.db import connection
from django.db.migrations.recorder import MigrationRecorder
from django.test import TestCase

from accounts import models as accounts_models
from cart import actions as cart_actions
from cart import models as cart_models
from catalog import models as catalog_models


class SeedDemoTests(TestCase):
    def setUp(self):
        self.initial_count = catalog_models.CategoryModel.objects.count()

    def test_seed_creates_useful_carts_and_preserves_existing_changes(self) -> None:
        with TemporaryDirectory() as media, self.settings(DEBUG=True, MEDIA_ROOT=media):
            first_output = StringIO()
            call_command("seed_demo", stdout=first_output)
            customer = accounts_models.UserModel.objects.get(mobile="+989000000001")
            review = accounts_models.UserModel.objects.get(mobile="+989000000002")
            self.assertTrue(cart_actions.ViewCartAction(customer.pk).is_ready)
            self.assertFalse(cart_actions.ViewCartAction(review.pk).is_ready)
            self.assertTrue(any(row.price_changed for row in cart_actions.ViewCartAction(review.pk).rows))
            self.assertTrue(any(not row.quantity_valid for row in cart_actions.ViewCartAction(review.pk).rows))
            self.assertFalse(customer.is_staff)
            for image in catalog_models.ProductImageModel.objects.all():
                self.assertTrue(image.image.storage.exists(image.image.name))

            password_hash = customer.password
            product = catalog_models.ProductModel.objects.get(sku="DEMO-BEANS")
            product.sale_price_toman = 1
            product.save(update_fields=["sale_price_toman"])
            cart_models.CartLineModel.objects.filter(cart__customer=customer).delete()
            cart_models.CartSettingsModel.objects.update(minimum_order_amount=0)

            second_output = StringIO()
            call_command("seed_demo", stdout=second_output)
            customer.refresh_from_db()
            product.refresh_from_db()
            self.assertEqual(customer.password, password_hash)
            self.assertEqual(product.sale_price_toman, 1)
            self.assertFalse(cart_models.CartLineModel.objects.filter(cart__customer=customer).exists())
            self.assertEqual(cart_models.CartSettingsModel.objects.get().minimum_order_amount, 0)
            self.assertEqual(catalog_models.CategoryModel.objects.count(), self.initial_count + 1)
            self.assertEqual(catalog_models.ProductModel.objects.count(), 15)
            self.assertEqual(len(self.client.get("/products/").context["filters"]), 10)
            self.assertEqual(catalog_models.ProductImageModel.objects.count(), 13)
            self.assertEqual(accounts_models.UserModel.objects.count(), 2)
            self.assertIn("generated password", first_output.getvalue())
            self.assertNotIn("generated password", second_output.getvalue())

    def test_catalog_only_and_development_guard(self) -> None:
        with self.settings(DEBUG=False), self.assertRaises(CommandError):
            call_command("seed_demo", stdout=StringIO())
        with TemporaryDirectory() as media, self.settings(DEBUG=True, MEDIA_ROOT=media):
            call_command("seed_demo", catalog_only=True, stdout=StringIO())
            self.assertEqual(catalog_models.ProductModel.objects.count(), 15)
            self.assertEqual(len(self.client.get("/products/").context["filters"]), 10)
            self.assertFalse(accounts_models.UserModel.objects.exists())
            self.assertFalse(cart_models.CartSettingsModel.objects.exists())

    def test_pending_migrations_stop_seed_before_writes(self) -> None:
        MigrationRecorder(connection).record_unapplied("cart", "0002_cartsettingsmodel")
        with self.settings(DEBUG=True), self.assertRaisesMessage(CommandError, "Apply pending migrations"):
            call_command("seed_demo", stdout=StringIO())
        self.assertEqual(catalog_models.CategoryModel.objects.count(), self.initial_count)

    def test_seed_specs_cover_all_samples_and_keep_staff_edits(self):
        with TemporaryDirectory() as media, self.settings(DEBUG=True, MEDIA_ROOT=media):
            def seed():
                call_command("seed_demo", catalog_only=True, stdout=StringIO())

            seed()
            products = catalog_models.ProductModel.objects
            for sample in products.all():
                with self.subTest(sku=sample.sku):
                    self.assertTrue(sample.attribute_values)
                    self.assertTrue(sample.custom_attributes)
                    self.assertEqual(len(sample.specifications), len(dict(sample.specifications)))
                    if sample.category.parent_id:
                        for node in (sample.category.parent, sample.category):
                            self.assertTrue(any(f["id"] in sample.attribute_values for f in node.attribute_fields))

            vanilla = products.get(sku="DEMO-SYRUP")
            caramel = products.get(sku="DEMO-CARAMEL")
            self.assertEqual(dict(vanilla.specifications)["طعم"], "وانیل")
            self.assertEqual(dict(caramel.specifications)["طعم"], "کارامل")
            self.assertNotEqual(vanilla.custom_attributes, caramel.custom_attributes)
            root = vanilla.category.parent
            volume = next(f for f in root.attribute_fields if f["label"] == "حجم")
            volume["label"] = "حجم بطری"
            root.save()
            vanilla.attribute_values[volume["id"]] = "۷۵۰ میلی‌لیتر"
            vanilla.custom_attributes[0]["value"] = "لاته"
            vanilla.save()
            expected = vanilla.specifications
            # Simulate a pre-attributes demo product upgraded by migration 0004.
            products.filter(pk=caramel.pk).update(attribute_values={}, custom_attributes=[])
            seed()
            seed()
            vanilla.refresh_from_db()
            caramel.refresh_from_db()
            self.assertEqual(vanilla.specifications, expected)
            self.assertEqual(dict(caramel.specifications)["حجم بطری"], "۱ لیتر")
            self.assertEqual(dict(caramel.specifications)["رنگ سیروپ"], "کهربایی")
            self.assertEqual(len(caramel.specifications), 5)
