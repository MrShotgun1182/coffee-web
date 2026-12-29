from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.db import IntegrityError, connections, transaction
from django.test import Client, TransactionTestCase
from django.urls import reverse

from accounts.models import UserModel
from back_office.selectors import ListStaffProducts
from catalog.models import CategoryModel, ProductComparisonSuggestion as Link, ProductModel


class ComparisonWrites(TransactionTestCase):
    def setUp(self):
        staff = UserModel.objects.create_user("09121111111")
        staff.is_staff = True
        staff.save()
        self.client.force_login(staff)
        root = CategoryModel.objects.create(name="Drinks")
        leaf = CategoryModel.objects.create(name="Tea", parent=root)
        self.fields = dict(category=leaf, unit="piece", sale_price_toman=300)
        self.a, self.b, self.c = [
            ProductModel.objects.create(name=key, sku=key, **self.fields) for key in "ABC"
        ]
        self.url = reverse("back_office:product_edit", args=[self.a.pk])
        self.data = {
            "category": str(leaf.pk), "sku": "A", "name": "Edited", "unit": "piece",
            "sale_price_toman": 300, "unit_quantity": 1, "min_order_quantity": 1, "quantity_step": 1,
            "images-TOTAL_FORMS": 0, "images-INITIAL_FORMS": 0, "choice": "set", "revision": "empty",
        }

    def test_conflicting_submissions(self):
        ready = Barrier(2)

        def post(target):
            client = Client()
            client.cookies = self.client.cookies.copy()
            try:
                ready.wait(timeout=10)
                return client.post(self.url, {**self.data, "target_id": target.pk}).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(post, (self.b, self.c))), [200, 302])
        self.assertEqual(Link.objects.count(), 1)

    def test_save_rollback_and_stale_target(self):
        data = {**self.data, "target_id": self.b.pk}
        with patch("back_office.product_views.SaveGallery", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.client.post(self.url, data)
        self.assertFalse(Link.objects.exists())
        self.b.is_active = False
        self.b.save()
        self.assertEqual(self.client.post(self.url, data).status_code, 200)
        self.b.delete()
        self.assertEqual(self.client.post(self.url, data).status_code, 200)
        self.a.refresh_from_db()
        self.assertEqual(self.a.name, "A")

    def test_constraints_and_replacement(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Link.objects.create(source=self.a, target=self.a)
        link = Link.objects.create(source=self.a, target=self.b)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Link.objects.create(source=self.a, target=self.c)
        Link.objects.create(source=self.c, target=self.b)
        self.assertEqual(self.client.post(self.url, {
            **self.data, "revision": link.revision, "target_sku": "C",
        }).status_code, 302)
        link.refresh_from_db()
        self.assertEqual(link.target, self.c)
        self.c.delete()
        self.assertFalse(Link.objects.exists())
        self.assertTrue(ProductModel.objects.filter(pk=self.b.pk).exists())

    def test_bounded_lookup_and_list(self):
        ProductModel.objects.bulk_create([
            ProductModel(name="Tea", sku=f"Tea-{i}", **self.fields) for i in range(25)
        ])
        url = reverse("back_office:comparison_candidates")
        self.assertEqual(len(self.client.get(url, {"q": "Tea"}).json()["items"]), 20)
        self.assertEqual(len(self.client.get(url, {"q": "Tea", "page": 2}).json()["items"]), 5)
        Link.objects.create(source=self.a, target=self.b)
        with self.assertNumQueries(1):
            for product in ListStaffProducts("", None):
                if hasattr(product, "suggestion"):
                    self.assertEqual(product.suggestion.status, "فعال")

    def test_lookup_access_and_ranking(self):
        url = reverse("back_office:comparison_candidates")
        self.c.name = "A"
        self.c.save()
        result = self.client.get(url, {"q": "A", "category": self.c.category_id})
        self.assertIn("no-store", result.headers["Cache-Control"])
        self.assertEqual(result.json()["items"][0]["id"], str(self.a.pk))
        self.assertEqual(self.client.post(url).status_code, 405)
        self.assertEqual(self.client.get(url, {"q": "A" * 151}).status_code, 400)
        self.assertEqual(self.client.get(url, {"q": "B", "source": self.b.pk}).json()["items"], [])
        staff = UserModel.objects.get(is_staff=True)
        client = Client(enforce_csrf_checks=True)
        client.force_login(staff)
        self.assertEqual(client.post(self.url, {**self.data, "target_id": self.b.pk}).status_code, 403)
        staff.is_active = False
        staff.save()
        self.assertEqual(self.client.get(url, {"q": "A"}).status_code, 403)
