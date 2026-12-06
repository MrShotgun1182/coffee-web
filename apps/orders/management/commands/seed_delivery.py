from datetime import time

from django.core.management.base import BaseCommand
from django.db import connection, transaction

from orders.models import DeliveryPolicyModel, DeliverySlotModel


SERVICE_WEEKDAYS = (5, 6, 0, 1, 2, 3)  # Saturday through Thursday
COVERAGE_NOTICE = "تحویل آزمایشی در مناطق تحت پوشش تهران انجام می‌شود. پوشش نشانی پس از ثبت سفارش بررسی می‌شود."
SLOTS = (
    ("صبح زود", time(8), time(10)),
    ("صبح", time(10), time(12)),
)


class Command(BaseCommand):
    help = "Create the initial delivery schedule when no delivery policy or slots exist."

    def handle(self, *args, **options):
        with transaction.atomic():
            # Serialize the empty-state check with other seed runs and configuration writes.
            tables = ", ".join(
                connection.ops.quote_name(model._meta.db_table)
                for model in (DeliveryPolicyModel, DeliverySlotModel)
            )
            with connection.cursor() as cursor:
                cursor.execute(f"LOCK TABLE {tables} IN SHARE ROW EXCLUSIVE MODE")

            if DeliveryPolicyModel.objects.exists() or DeliverySlotModel.objects.exists():
                self.stdout.write("Existing delivery configuration kept.")
                return

            DeliveryPolicyModel.objects.create(
                service_weekdays=list(SERVICE_WEEKDAYS),
                coverage_notice=COVERAGE_NOTICE,
            )
            DeliverySlotModel.objects.bulk_create([
                DeliverySlotModel(label=label, start_time=start, end_time=end, sort_order=index)
                for index, (label, start, end) in enumerate(SLOTS)
            ])

        self.stdout.write(self.style.SUCCESS("Initial delivery policy and windows created."))
