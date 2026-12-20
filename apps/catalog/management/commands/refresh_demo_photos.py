"""Switch only untouched seed image paths to the bundled photos."""

from uuid import NAMESPACE_URL, uuid5

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from catalog.management.demo_photos import photo_index
from catalog.models import ProductImageModel


class Command(BaseCommand):
    help = "Refresh original demo and showcase pictures without reseeding products."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("refresh_demo_photos requires DEBUG=True.")
        photos = photo_index()
        if not photos:
            raise CommandError("Missing demo photo index.")
        images = ProductImageModel.objects.select_for_update().select_related("product").filter(
            product__sku__in=list(photos), is_primary=True,
        )
        updated = 0
        for image in images:
            product = image.product
            sku = product.sku
            demo = sku.startswith("DEMO-")
            folder = "demo" if demo else "showcase"
            key = f"demo/product/{sku[5:]}" if demo else f"showcase/{sku}"
            if product.pk != uuid5(NAMESPACE_URL, f"coffee-web/{key}"):
                continue
            original = f"products/{folder}/{product.pk}"
            if image.image.name not in (original + ".webp", original + ".jpg"):
                continue
            target = f"products/{folder}/photos/{product.pk}.webp"
            storage = image.image.storage
            if not storage.exists(target):
                with photos[sku].open("rb") as source:
                    target = storage.save(target, File(source))
            image.image = target
            image.save(update_fields=["image"])
            updated += 1
        self.stdout.write(self.style.SUCCESS(f"Updated {updated} demo photos."))
