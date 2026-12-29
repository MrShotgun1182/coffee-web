from datetime import date, time
from uuid import uuid4

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import CafeProfileModel, UserModel
from orders.models import (
    DeliveryCoordinationModel, OrderItemModel, OrderModel, PurchaseMark,
    ShortageLineModel, ShortageResolutionModel,
)


class ShoppingTests(TestCase):
    def setUp(self):
        self.url = reverse("back_office:shopping")
        self.staff = UserModel.objects.create_user("09121111111", full_name="سارا احمدی")
        self.staff.is_staff = True
        self.staff.save()
        self.client.force_login(self.staff)
        self.users = []
        for i, cafe in enumerate(("نارون", "باران", "سپید")):
            user = UserModel.objects.create_user(f"0912222222{i}")
            CafeProfileModel.objects.create(user=user, name="کافه " + cafe)
            self.users.append(user)

    def item(self, i, quantity, day=1, **fields):
        order = OrderModel.objects.create(
            customer=self.users[i], checkout_attempt=uuid4(), delivery_address="تهران",
            delivery_date=date(2027, 1, day), delivery_window_label="صبح",
            delivery_window_start=time(8), delivery_window_end=time(10), total_toman=1000,
            status=fields.get("status", "sourcing"), payment_status=fields.get("payment", "paid"),
        )
        return OrderItemModel.objects.create(
            order=order, sku="BEANS", product_name="دانه قهوه اسپرسو", quantity=quantity,
            unit="kg", unit_quantity=fields.get("size", 1), unit_price_toman=100, amount_toman=1000,
        )

    def rows(self, query=""):
        return self.client.get(self.url + query).context["rows"]

    def test_staff_boundary(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.client.force_login(self.users[0])
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url).status_code, 403)

    def test_grouping_and_scope(self):
        self.item(0, 2, status="ready_for_sourcing")
        self.item(1, 3)
        self.item(2, 5)
        for state in ("delivered", "out_for_delivery", "needs_coordination", "awaiting_payment"):
            self.item(0, 9, status=state)
        self.item(1, 9, payment="pending")
        row, = self.rows()
        self.assertEqual((row.total, row.cafe_count), (10, 3))
        self.item(1, "1.25", size="0.5")
        self.assertEqual(sorted(r.total for r in self.rows()), [1.25, 10])

    def test_persistent_marks_and_stale_group(self):
        self.item(0, 2)
        token = self.rows()[0].token
        self.item(1, 3, 2)
        self.assertEqual(self.client.post(self.url, {"checked": "1", "token": token}).status_code, 409)
        self.assertFalse(PurchaseMark.objects.exists())
        day = "?date=2027-01-01"
        response = self.client.post(self.url + day, {"checked": "1", "token": self.rows(day)[0].token})
        self.assertRedirects(response, self.url + day)
        other = self.users[2]
        other.is_staff = True
        other.save()
        self.client.force_login(other)
        row, = self.rows()
        self.assertEqual(row.remaining, 3)
        self.assertContains(self.client.get(self.url), 'aria-checked="mixed"')
        self.client.post(self.url, {"checked": "1", "token": row.token})
        self.assertEqual(self.rows()[0].remaining, 0)
        self.assertContains(self.client.get(self.url + "?left=1"), "خرید کامل شد")
        self.client.post(self.url, {"checked": "0", "token": self.rows()[0].token})
        self.assertFalse(PurchaseMark.objects.exists())

    def test_revised_delivery_and_shortages(self):
        item = self.item(0, 5)
        DeliveryCoordinationModel.objects.create(
            order=item.order, delivery_date=date(2027, 1, 3), delivery_window_label="صبح",
            delivery_window_start=time(8), delivery_window_end=time(10), coordinated_by=self.staff,
            coordinated_at=timezone.now(), note="اصلاح",
        )
        self.assertFalse(self.rows("?date=2027-01-01"))
        self.assertEqual(self.rows("?date=2027-01-03")[0].total, 5)
        self.assertEqual(self.client.get(self.url + "?date=bad").status_code, 400)
        for outcome in ("partial", "substituted", "cancelled"):
            resolution = ShortageResolutionModel.objects.create(
                order=item.order, outcome=outcome, fulfillment_status="sourcing", actor=self.staff,
                phone_agreement="توافق", final_total_toman=100,
            )
            if outcome == "cancelled":
                self.assertFalse(self.rows())
                break
            sub = outcome == "substituted"
            ShortageLineModel.objects.create(
                resolution=resolution, original_item=item, unavailable_quantity=2, final_quantity=3,
                final_amount_toman=100, substitute_quantity=1 if sub else 0,
                substitute_name="عربیکا", substitute_unit="بسته", replaced_quantity=2 if sub else 0,
            )
            self.assertEqual(sorted(r.total for r in self.rows()), [1, 3] if sub else [3])
