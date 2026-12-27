from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from catalog.models import CategoryModel, ProductModel, ProductOffer


class OfferTests(TestCase):
    def setUp(self):
        self.product = ProductModel.objects.create(
            category=CategoryModel.objects.create(name="Coffee"),
            name="Beans", sku="beans", unit="kg", sale_price_toman=72000, quantity_step=Decimal(".5"),
        )

    def offer(self, **fields):
        return ProductOffer.objects.create(product=self.product, percent=Decimal("12.5"), quota=20, **fields)

    def test_adjacent_windows_and_resume(self):
        now = timezone.now()
        old = self.offer(ends_at=now)
        new = self.offer(starts_at=now)
        self.assertFalse(old.scheduled_at(now))
        self.assertTrue(new.scheduled_at(now))
        paused = self.offer(starts_at=now - timedelta(seconds=1), paused=True)
        paused.paused = False
        with self.assertRaises(ValidationError):
            paused.save()

    def test_fractional_limits_and_stale_edits(self):
        with self.assertRaises(ValidationError):
            self.offer(customer_limit=Decimal(".25"))
        offer = self.offer(customer_limit=Decimal("2.5"))
        stale = ProductOffer.objects.get(pk=offer.pk)
        offer.paused = True
        offer.save()
        self.assertEqual(offer.version, 2)
        with self.assertRaises(ValidationError):
            stale.save()
