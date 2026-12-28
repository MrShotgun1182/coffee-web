from decimal import Decimal
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from catalog.models import ProductOffer
from orders.models import OrderItemModel, PriceAllocation
from orders.services.allocation import balances, record_transition, remaining
from orders.tests.fixtures import ADDRESS, NOW, CreateCheckoutFixture


class AllocationTests(TestCase):
    @patch("orders.views.timezone.now", return_value=NOW)
    def setUp(self, clock):
        customer, product, _, slot = CreateCheckoutFixture()
        self.client.force_login(customer)
        url = reverse("orders:checkout")
        review = self.client.get(url).context["form"].initial["review"]
        self.client.post(url, {"review": review, "slot": slot.pk, "address": ADDRESS})
        self.item = OrderItemModel.objects.get()
        self.assertFalse(self.item.portions.exists())
        self.offer = ProductOffer.objects.create(product=product, quota=20, customer_limit=3, percent=10)
        self.customer = customer

    def test_quota_and_retries(self):
        amount = Decimal(".5")
        portion = PriceAllocation.objects.create(
            item=self.item, offer=self.offer, offer_version=1, percent=10, source="offer",
            unit="kg", quantity=amount, base_price=25001, gross=12501, discount=1250, net=11251,
        )
        with self.assertRaises(ValueError):
            portion.save()
        for transition in ("hold", "consume"):
            for _ in range(2):
                record_transition(portion, "checkout", transition, amount)
            self.assertEqual(remaining(self.offer, self.customer.pk), (Decimal("19.5"), Decimal("2.5")))
        self.assertEqual(balances(self.offer.events), (0, amount))
        with self.assertRaises(ValidationError):
            record_transition(portion, "timeout", "release", amount)
        for _ in range(2):
            record_transition(portion, "cancel", "reverse", amount)
        self.assertEqual(remaining(self.offer, self.customer.pk), (20, 3))

    def test_held_and_sold_floors_and_reversal(self):
        portion = PriceAllocation.objects.create(
            item=self.item, offer=self.offer, offer_version=1, percent=10, source="offer",
            unit="kg", quantity=Decimal("2.5"), base_price=100, gross=250, discount=25, net=225,
        )
        record_transition(portion, "checkout", "hold", Decimal("2.5"))
        self.assertEqual(remaining(self.offer, self.customer.pk), (Decimal("17.5"), Decimal(".5")))
        record_transition(portion, "payment", "consume", Decimal("2"))
        self.offer.quota = 2
        with self.assertRaises(ValidationError):
            self.offer.save()
        self.offer.quota = Decimal("2.5")
        self.offer.customer_limit = 2
        with self.assertRaises(ValidationError):
            self.offer.save()
        self.offer.customer_limit = Decimal("2.5")
        self.offer.save()
        self.assertEqual(remaining(self.offer, self.customer.pk), (0, 0))
        record_transition(portion, "cancel", "reverse", Decimal("1"))
        self.offer.quota = Decimal("1.5")
        self.offer.save()
        self.assertEqual(remaining(self.offer, self.customer.pk), (0, 1))

    def test_paused_offer_rejects_new_holds(self):
        self.offer.paused = True
        self.offer.save()
        portion = PriceAllocation.objects.create(
            item=self.item, offer=self.offer, offer_version=self.offer.version, percent=10, source="offer",
            unit="kg", quantity=Decimal(".5"), base_price=100, gross=50, discount=5, net=45,
        )
        with self.assertRaises(ValidationError):
            record_transition(portion, "checkout", "hold", portion.quantity)
        self.assertFalse(self.offer.events.exists())
