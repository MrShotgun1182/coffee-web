from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from catalog.models import ProductModel, ProductOffer, CategoryModel


class OfferPanelTests(TestCase):
    def setUp(self):
        self.staff = UserModel.objects.create_superuser("09120000000")
        self.product = ProductModel.objects.create(
            category=CategoryModel.objects.create(name="Coffee"),
            name="Beans", sku="beans", unit="kg", sale_price_toman=72000,
        )
        self.client.force_login(self.staff)
        self.create = reverse("back_office:offers")
        self.data = dict(product=self.product.pk, percent="20", quota="5", customer_limit="2",
                         starts_at="۱۴۰۵/۰۱/۰۱ ۱۰:۰۰", ends_at="۱۴۰۶/۰۱/۰۱ ۱۰:۰۰")

    def test_staff_versioned_edits_copy_and_report(self):
        response = self.client.post(self.create, self.data)
        offer = ProductOffer.objects.get()
        edit = reverse("back_office:offer_edit", args=[offer.pk])
        self.assertRedirects(response, edit)
        self.assertEqual(offer.starts_at.hour, 6)
        self.assertEqual(offer.starts_at.minute, 30)
        self.assertContains(self.client.post(self.create, self.data), "هم‌پوشانی")
        self.assertRedirects(self.client.post(edit, dict(self.data, version=1, paused="on")), edit)
        self.assertContains(self.client.post(edit, dict(self.data, version=1)), "تازه کنید")
        self.assertEqual(offer.revisions.count(), 2)
        copy = reverse("back_office:offer_copy", args=[offer.pk])
        self.assertEqual(self.client.post(copy, dict(self.data, version=2)).status_code, 200)
        self.assertEqual(ProductOffer.objects.count(), 1)
        self.assertEqual(self.client.post(copy, dict(self.data, version=2, confirm="on")).status_code, 302)
        self.assertEqual(ProductOffer.objects.count(), 2)
        report = reverse("back_office:offer_report", args=[offer.pk])
        self.assertContains(self.client.get(report), "متوقف")
        self.client.force_login(UserModel.objects.create_user("09121111111"))
        for path in [self.create, edit, copy, report]:
            self.assertEqual(self.client.get(path).status_code, 403)
            self.assertEqual(self.client.post(path, self.data).status_code, 403)
        self.assertEqual(offer.revisions.count(), 2)

    def test_invalid_time_and_zero_quota(self):
        for fields in [dict(starts_at="bad"), dict(quota=0), dict(percent=100)]:
            response = self.client.post(self.create, dict(self.data, **fields))
            self.assertTrue(response.context["form"].errors)
        self.assertFalse(ProductOffer.objects.exists())
