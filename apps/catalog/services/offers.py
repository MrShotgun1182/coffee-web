from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from catalog.models import ProductModel, ProductOffer


_INHERIT = object()


def require_offer_staff(actor):
    if not (actor.is_authenticated and actor.is_active and actor.is_staff):
        raise PermissionDenied


def create_offer(actor, *, product, percent, quota, starts_at, ends_at, customer_limit=None, paused=False):
    require_offer_staff(actor)
    offer = ProductOffer(product=product, percent=percent, quota=quota, customer_limit=customer_limit,
                         starts_at=starts_at, ends_at=ends_at, paused=paused)
    offer.save(actor=actor)
    return offer


def edit_offer(actor, offer_id, *, version, **changes):
    require_offer_staff(actor)
    offer = ProductOffer.objects.get(pk=offer_id)
    if version != offer.version or not changes or changes.keys() - {
        "quota", "customer_limit", "ends_at", "paused",
    }:
        raise ValidationError("ویرایش تخفیف معتبر نیست. صفحه را تازه کنید.")
    for key, value in changes.items():
        setattr(offer, key, value)
    offer.save(actor=actor)
    return offer


@transaction.atomic
def copy_offer(actor, offer_id, *, version, quota, starts_at, ends_at, paused=False, customer_limit=_INHERIT):
    require_offer_staff(actor)
    product_id = ProductOffer.objects.values_list("product_id", flat=True).get(pk=offer_id)
    ProductModel.objects.select_for_update().get(pk=product_id)
    source = ProductOffer.objects.select_for_update().get(pk=offer_id)
    if source.version != version:
        raise ValidationError("اطلاعات تخفیف تغییر کرده است.")
    revision = source.revisions.get(version=version)
    if customer_limit is _INHERIT:
        customer_limit = source.customer_limit
    offer = ProductOffer(product_id=source.product_id, percent=source.percent,
                         customer_limit=customer_limit, quota=quota,
                         starts_at=starts_at, ends_at=ends_at, paused=paused)
    offer.save(actor=actor, copied_from=revision)
    return offer
