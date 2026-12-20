"""Install the opt-in presentation catalog without touching existing products."""

import json
from uuid import NAMESPACE_URL, uuid5

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cart.management.demo_attributes import ensure_fields
from catalog.management.demo_photos import photo_for
from catalog.models import CategoryModel, OriginModel, ProductImageModel, ProductModel
from catalog.repositories import LockCategoryHierarchyRepository


DATA = settings.BASE_DIR / "fake_data"
FIELDS = (
    "sku", "name", "brand", "description", "unit", "unit_quantity", "min_order_quantity",
    "quantity_step", "sale_price_toman", "is_active", "is_orderable", "custom_attributes",
)


class Command(BaseCommand):
    help = "Load the full presentation catalog into a development database."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_showcase requires a development environment (DEBUG=True).")
        rows = json.loads((DATA / "products.json").read_text(encoding="utf-8"))
        LockCategoryHierarchyRepository()
        leaves = CategoryModel.objects.select_related("parent").filter(
            is_active=True, parent__is_active=True, children__isnull=True,
        )
        categories = {(c.parent.name, c.name): c for c in leaves}
        origins = {o.code: o for o in OriginModel.objects.all()}
        existing = dict(ProductModel.objects.filter(sku__startswith="SHOW-").values_list("sku", "pk"))
        prepared = []
        seen = set()
        for row in rows:
            sku = row["sku"]
            if sku in seen or not sku.startswith("SHOW-") or row["image"] != f"images/{sku}.webp" or "/" in sku:
                raise CommandError(f"Invalid presentation record: {sku}")
            seen.add(sku)
            pk = uuid5(NAMESPACE_URL, f"coffee-web/showcase/{sku}")
            if sku in existing:
                if existing[sku] != pk:
                    raise CommandError(f"SKU already in use: {sku}")
                continue
            category = categories.get((row["root"], row["category"]))
            if not category:
                raise CommandError(f"Missing visible subcategory for {sku}: {row['category']}")
            if set(row["origins"]) - origins.keys() or not (DATA / row["image"]).is_file():
                raise CommandError(f"Missing origin or image for {sku}")
            specs = row["specifications"]
            labels = {field["label"] for field in category.effective_fields}
            if labels - specs.keys():
                raise CommandError(f"Supply values in products.json for {sku}: {labels - specs.keys()}")
            # Add only local definitions, preserving existing inherited field IDs.
            ensure_fields(category, [label for label in specs if label not in labels])
            product = ProductModel(
                pk=pk, category=category, **{key: row[key] for key in FIELDS},
                attribute_values={f["id"]: specs[f["label"]] for f in category.effective_fields},
            )
            product.full_clean()
            prepared.append((product, row))

        ProductModel.objects.bulk_create([p for p, _ in prepared])
        images = []
        links = []
        for product, row in prepared:
            for code in row["origins"]:
                links.append(OriginModel.products.through(
                    originmodel_id=origins[code].pk, productmodel_id=product.pk,
                ))
            image = ProductImageModel(product=product, alt_text=row["alt_text"], is_primary=True)
            storage = image.image.storage
            filename = f"products/showcase/{product.pk}.webp"
            photo = photo_for(product.sku)
            if photo:
                filename = f"products/showcase/photos/{product.pk}.webp"
                image.alt_text = product.name
            if not storage.exists(filename):
                with (photo or DATA / row["image"]).open("rb") as source:
                    filename = storage.save(filename, File(source))
            image.image = filename
            images.append(image)
        ProductImageModel.objects.bulk_create(images)
        OriginModel.products.through.objects.bulk_create(links)
        self.stdout.write(self.style.SUCCESS(f"Created {len(prepared)} products. Kept {len(rows)-len(prepared)}."))
