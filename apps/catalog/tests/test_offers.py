from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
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

    def test_home_offer_links_and_cart_limit(self):
        self.offer(customer_limit=2)
        response = self.client.get("/")
        self.assertContains(response, f'href="{reverse("catalog:product-detail", args=[self.product.pk])}"')
        self.assertContains(response, 'data-limit="2000"')
        self.assertNotContains(response, "سهم شما")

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

    def test_staff_copy_pause_resume_and_history(self):
        from django.core.exceptions import PermissionDenied
        from accounts.models import UserModel
        from catalog.services.offers import copy_offer, create_offer, edit_offer

        actor = UserModel.objects.create_user("09121112233")
        now = timezone.now()
        terms = dict(product=self.product, percent=15, quota=10, starts_at=None, ends_at=None)
        with self.assertRaises(PermissionDenied):
            create_offer(actor, **terms)
        with self.assertRaises(PermissionDenied):
            edit_offer(actor, 999, version=1, paused=True)
        actor.is_staff = True
        actor.save()
        original = create_offer(actor, **terms)
        edit_offer(actor, original.pk, version=1, paused=True)
        with self.assertRaises(ValidationError):
            copy_offer(actor, original.pk, version=1, quota=3, starts_at=now, ends_at=None)
        clone = copy_offer(actor, original.pk, version=2, quota=Decimal("3.5"), starts_at=now, ends_at=None)
        self.assertEqual(clone.revisions.get().copied_from, original.revisions.get(version=2))
        self.assertFalse(clone.events.exists())
        self.assertEqual(clone.quota, Decimal("3.5"))
        with self.assertRaises(ValidationError):
            edit_offer(actor, original.pk, version=2, paused=False)
        self.assertEqual(original.revisions.count(), 2)
        edit_offer(actor, clone.pk, version=1, paused=True)
        resumed = edit_offer(actor, original.pk, version=2, paused=False, ends_at=now)
        self.assertTrue(resumed.scheduled_at(now - timedelta(microseconds=1)))
        self.assertFalse(resumed.scheduled_at(now))
        self.assertEqual(resumed.revisions.get(version=3).actor, actor)
        resumed.percent = 20
        with self.assertRaises(ValidationError):
            resumed.save()
        self.assertEqual(original.revisions.count(), 3)

    def test_storefront_filter_and_price(self):
        from django.urls import reverse

        offer = self.offer(customer_limit=Decimal("2.5"), ends_at=timezone.now() + timedelta(days=1))
        listing = reverse("catalog:product-list") + "?discounted=1"
        detail = reverse("catalog:product-detail", args=[self.product.pk])
        with self.settings(STOREFRONT_OFFERS=False):
            self.assertNotContains(self.client.get(listing), 'class="sale"')
        with self.settings(STOREFRONT_OFFERS=True):
            for url in (reverse("catalog:product-list"), listing):
                self.assertNotContains(self.client.get(url), "فقط تخفیف‌دارها")
            self.assertContains(self.client.get(listing), "همهٔ محصولات")
            for url in (listing, detail):
                page = self.client.get(url)
                self.assertContains(page, "۱۲٫۵٪ تخفیف")
                self.assertContains(page, "۶۳٬۰۰۰")
                self.assertContains(page, "۲٫۵ کیلوگرم")
            offer.paused = True
            offer.save()
            self.assertNotContains(self.client.get(listing), 'class="catalog-card"')
            self.assertNotContains(self.client.get(detail), 'class="sale"')
