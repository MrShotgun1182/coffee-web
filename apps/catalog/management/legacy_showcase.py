"""Remove only known, unchanged records from the original showcase."""
import hashlib
import json
from uuid import NAMESPACE_URL, uuid5

from cart.models import CartLineModel
from catalog.models import ProductModel


def fingerprint(product):
    values = [
        product.sku, product.name, product.category.parent.name, product.category.name,
        product.brand, product.description, product.unit, str(product.unit_quantity),
        str(product.min_order_quantity), str(product.quantity_step), str(product.sale_price_toman),
        product.is_active, product.is_orderable, sorted(product.specifications),
        sorted(origin.code for origin in product.origins.all()),
        sorted((image.image.name, image.alt_text, image.is_primary, image.sort_order)
               for image in product.images.all()),
    ]
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def obsolete_products():
    return ProductModel.objects.filter(
        sku__startswith="SHOW-", category__parent__isnull=False, suggestion=None, recommended_by=None, favorites=None, offers=None, orderitemmodel=None,
    ).exclude(pk__in=CartLineModel.objects.values("product_id")).select_related(
        "category__parent",
    ).prefetch_related("images", "origins")


def prune_showcase(data, keep):
    known = set((data / "legacy.sha256").read_text().splitlines())
    candidates = obsolete_products().exclude(sku__in=keep).select_for_update(of=("self",))
    ids = [
        p.pk for p in candidates
        if p.pk == uuid5(NAMESPACE_URL, f"coffee-web/showcase/{p.sku}")
        and fingerprint(p) in known
    ]
    ProductModel.objects.filter(pk__in=ids).delete()
    return len(ids)
