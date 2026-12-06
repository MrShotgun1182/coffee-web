from datetime import date, time
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from orders.models import DeliveryClosureModel, DeliveryPolicyModel, DeliverySlotModel


class SeedDeliveryTests(TestCase):
    def seed(self):
        call_command("seed_delivery", stdout=StringIO())

    def test_seed_creates_initial_delivery_once_and_preserves_admin_edits(self):
        closure = DeliveryClosureModel.objects.create(date=date(2026, 12, 31))
        self.seed()

        policy = DeliveryPolicyModel.objects.get()
        self.assertEqual(set(policy.service_weekdays), {0, 1, 2, 3, 5, 6})
        self.assertIn("تهران", policy.coverage_notice)
        self.assertEqual(
            list(DeliverySlotModel.objects.values_list("start_time", "end_time", "is_active")),
            [(time(8), time(10), True), (time(10), time(12), True)],
        )
        self.assertTrue(DeliveryClosureModel.objects.filter(pk=closure.pk).exists())

        first, second = DeliverySlotModel.objects.all()
        first.is_active = False
        first.save(update_fields=["is_active"])
        second.delete()
        policy.coverage_notice = "محدودهٔ سفارشی"
        policy.service_weekdays = [1]
        policy.save()

        self.seed()

        policy.refresh_from_db()
        self.assertEqual(policy.service_weekdays, [1])
        self.assertEqual(policy.coverage_notice, "محدودهٔ سفارشی")
        self.assertEqual(list(DeliverySlotModel.objects.values_list("pk", "is_active")), [(first.pk, False)])

    def test_slot_only_configuration_is_preserved(self):
        slot = DeliverySlotModel.objects.create(label="Custom", start_time=time(11), end_time=time(13))
        self.seed()
        self.assertFalse(DeliveryPolicyModel.objects.exists())
        self.assertEqual(DeliverySlotModel.objects.get(), slot)
