from datetime import datetime, time, timedelta
from io import StringIO
from unittest.mock import patch
from uuid import uuid4

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from orders.models import OrderModel
from orders.services.delivery_service import TEHRAN


class DashboardTests(TestCase):
    def setUp(self):
        self.customer = UserModel.objects.create_user("09121111111")
        self.staff = UserModel.objects.create_user("09122222222", full_name="سارا احمدی")
        self.staff.is_staff = True
        self.staff.save(update_fields=["is_staff"])
        self.url = reverse("back_office:dashboard")

    def test_existing_login_returns_staff_to_dashboard(self):
        self.staff.set_password("local-test-pass")
        self.staff.save(update_fields=["password"])
        login = reverse("accounts:login")
        self.assertRedirects(self.client.get(self.url), f"{login}?next={self.url}")
        self.assertRedirects(self.client.post(login, {
            "username": self.staff.mobile, "password": "local-test-pass", "next": self.url,
        }), self.url)
        response = self.client.get(self.url)
        self.assertContains(response, "سارا احمدی")
        self.assertContains(response, "هنوز سفارشی ثبت نشده است.")
        self.assertEqual(len(response.context["charts"][0][2]), 7)
        self.assertTrue(all(point["height"] == 0 for point in response.context["charts"][0][2]))

    def test_customer_and_deactivated_staff_receive_403(self):
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.staff)
        self.staff.is_active = False
        self.staff.save(update_fields=["is_active"])
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_tehran_days_and_five_latest_orders(self):
        self.client.force_login(self.staff)
        midnight = datetime(2026, 12, 7, tzinfo=TEHRAN)
        for index, timestamp in enumerate((
            midnight - timedelta(days=8),
            midnight - timedelta(minutes=1),
            midnight,
            midnight + timedelta(minutes=1),
            midnight + timedelta(minutes=2),
            midnight + timedelta(minutes=2),
        )):
            order = OrderModel.objects.create(
                number=f"TEST-{index}", customer=self.customer, checkout_attempt=uuid4(),
                delivery_address="Tehran", delivery_date=midnight.date(),
                delivery_window_label="Morning", delivery_window_start=time(8),
                delivery_window_end=time(10), total_toman=(index + 1) * 1000,
            )
            OrderModel.objects.filter(pk=order.pk).update(created_at=timestamp)

        with patch("back_office.selectors.timezone.now", return_value=midnight + timedelta(hours=1)):
            response = self.client.get(self.url)

        summaries = response.context["summaries"]
        self.assertEqual([row[1] for row in summaries], ["۴", "۱۸٬۰۰۰", "۶"])
        self.assertEqual([point["value"] for point in response.context["charts"][0][2]], [
            "۰", "۰", "۰", "۰", "۰", "۱", "۴",
        ])
        self.assertEqual([point["value"] for point in response.context["charts"][1][2]], [
            "۰", "۰", "۰", "۰", "۰", "۲٬۰۰۰", "۱۸٬۰۰۰",
        ])
        expected_order = list(OrderModel.objects.order_by("-created_at", "-pk")
                              .values_list("number", flat=True)[:5])
        self.assertEqual([row["number"] for row in response.context["recent_orders"]], expected_order)
        self.assertEqual(response.context["recent_orders"][0]["customer"], "—")


class DevelopmentStaffTests(TestCase):
    def test_seed_is_opt_in_and_preserves_existing_account(self):
        environment = {
            "DEV_STAFF_ENABLED": "0", "DEV_STAFF_MOBILE": "09120000000",
            "DEV_STAFF_NAME": "staff", "DEV_STAFF_PASSWORD": "first-local-test-password",
        }
        with patch.dict("os.environ", environment):
            call_command("seed_development_staff", stdout=StringIO())
        self.assertFalse(UserModel.objects.exists())

        with patch.dict("os.environ", {**environment, "DEV_STAFF_ENABLED": "1"}):
            call_command("seed_development_staff", stdout=StringIO())
        user = UserModel.objects.get()
        self.assertTrue(user.is_active and user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password(environment["DEV_STAFF_PASSWORD"]))

        user.is_staff = False
        user.save(update_fields=["is_staff"])
        with patch.dict("os.environ", {
            **environment, "DEV_STAFF_ENABLED": "1", "DEV_STAFF_PASSWORD": "new-local-password",
        }):
            call_command("seed_development_staff", stdout=StringIO())
        user.refresh_from_db()
        self.assertEqual(UserModel.objects.count(), 1)
        self.assertFalse(user.is_staff)
        self.assertTrue(user.check_password(environment["DEV_STAFF_PASSWORD"]))
