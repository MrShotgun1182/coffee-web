from django.core.management.base import BaseCommand

from loyalty.scoring import reconcile
from orders.models import OrderModel


class Command(BaseCommand):
    help = "Rebuild league contributions from committed orders, including corrections."

    def handle(self, **options):
        for pk in OrderModel.objects.order_by("pk").values_list("pk", flat=True).iterator():
            reconcile(pk)
