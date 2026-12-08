from datetime import date, datetime, time, timedelta, timezone

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from orders.models import DeliveryClosureModel, DeliveryPolicyModel, DeliverySlotModel
from orders.services.delivery_service import GetDeliveryOptionsService, TEHRAN
from orders.tests.fixtures import NOW


class DeliveryTests(TestCase):
    def setUp(self):
        self.slot = DeliverySlotModel.objects.create(label="Morning", start_time=time(8), end_time=time(10))

    def test_delivery_is_unavailable_before_configuration(self):
        self.assertEqual(GetDeliveryOptionsService(NOW).slots, [])

    def test_cutoff_midnight_weekdays_and_closures(self):
        policy = DeliveryPolicyModel.objects.create(service_weekdays=[0, 1], coverage_notice="Coverage")
        boundary = datetime(2026, 12, 6, 16, 30, tzinfo=timezone.utc)
        self.assertEqual(GetDeliveryOptionsService(boundary - timedelta(microseconds=1)).slots, [self.slot])
        self.assertEqual(GetDeliveryOptionsService(boundary).slots, [])
        self.assertEqual(GetDeliveryOptionsService(boundary + timedelta(microseconds=1)).slots, [])
        midnight = datetime(2026, 12, 7, tzinfo=TEHRAN)
        self.assertEqual(GetDeliveryOptionsService(midnight).date, date(2026, 12, 8))
        self.assertEqual(GetDeliveryOptionsService(midnight).slots, [self.slot])
        DeliveryClosureModel.objects.create(date=date(2026, 12, 8))
        self.assertEqual(GetDeliveryOptionsService(midnight).slots, [])
        policy.service_weekdays = [1]
        policy.save()
        self.assertEqual(GetDeliveryOptionsService(NOW).slots, [])

    def test_slot_sorting_and_inactive_windows(self):
        DeliveryPolicyModel.objects.create(service_weekdays=[0], coverage_notice="Coverage")
        first = DeliverySlotModel.objects.create(
            label="Earlier in list", start_time=time(10), end_time=time(12), sort_order=-1,
        )
        DeliverySlotModel.objects.create(
            label="Inactive", start_time=time(7), end_time=time(9), is_active=False,
        )
        self.assertEqual(GetDeliveryOptionsService(NOW).slots, [first, self.slot])

    def test_wrong_duration_and_overnight_windows_violate_constraint(self):
        for start, end in [(time(8), time(9)), (time(23), time(1))]:
            with self.subTest(start=start, end=end), self.assertRaises(IntegrityError), transaction.atomic():
                DeliverySlotModel.objects.create(label="Invalid", start_time=start, end_time=end)

    def test_admin_permissions_configuration_and_validation(self):
        customer = UserModel.objects.create_user("09123456789")
        self.client.force_login(customer)
        slot_url = reverse("admin:orders_deliveryslotmodel_add")
        response = self.client.post(slot_url, {"label": "Blocked", "start_time": "08:00", "end_time": "10:00"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(DeliverySlotModel.objects.count(), 1)

        administrator = UserModel.objects.create_superuser("09123456780")
        self.client.force_login(administrator)
        response = self.client.post(slot_url, {
            "label": "Invalid", "start_time": "08:00", "end_time": "09:00", "sort_order": 0, "is_active": "on",
        })
        self.assertContains(response, "Enter a two-hour window within one day.")
        response = self.client.post(reverse("admin:orders_deliverypolicymodel_add"), {
            "service_weekdays": ["0", "1"], "coverage_notice": "Coverage",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(DeliveryPolicyModel.objects.get().service_weekdays, [0, 1])
