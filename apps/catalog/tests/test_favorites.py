from django.db import IntegrityError, transaction
from django.test import TestCase

from accounts.models import UserModel
from catalog.models import CategoryModel, Favorite, ProductModel


class FavoriteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = UserModel.objects.create_user("09121112233", "Sample-pass-24!")
        cls.product = ProductModel.objects.create(
            category=CategoryModel.objects.create(name="Coffee"),
            name="Beans", sku="beans", unit="kg", sale_price_toman=72000,
        )

    def test_unique_and_cascade(self):
        Favorite.objects.create(owner=self.owner, product=self.product)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Favorite.objects.create(owner=self.owner, product=self.product)
        self.product.delete()
        self.assertFalse(Favorite.objects.exists())
