from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from loyalty.models import Season
from loyalty.standings import TEHRAN, record_close


class Command(BaseCommand):
    help = "Capture the closing ranks at Tehran midnight before processing the next day's deliveries."

    def handle(self, **options):
        now = timezone.now().astimezone(TEHRAN)
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        if now - midnight >= timedelta(minutes=5):
            self.stderr.write("Skipped outside the midnight window.")
            return
        for season in Season.objects.filter(
            published_at__isnull=False, starts_at__lt=midnight, ends_at__gte=midnight,
        ):
            record_close(season.pk, midnight.date() - timedelta(days=1))
