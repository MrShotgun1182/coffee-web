from django.core.management.base import BaseCommand

from orders.services.promotional_checkout import expire_due


class Command(BaseCommand):
    help = "Release overdue product reservations without touching receipts under review."

    def handle(self, *args, **options):
        self.stdout.write(str(expire_due()))
