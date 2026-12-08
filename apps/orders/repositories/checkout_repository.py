from uuid import UUID

from django.db import connection

from cart.models import CartLineModel, CartSettingsModel
from catalog.models import CategoryModel, ProductModel
from orders.models import DeliveryClosureModel, DeliveryPolicyModel, DeliverySlotModel


def LockDeliveryInputsRepository(slot_id: UUID) -> bool:
    # A row lock cannot cover a policy or closure that does not exist yet.
    tables = ", ".join(
        connection.ops.quote_name(model._meta.db_table) for model in (DeliveryPolicyModel, DeliveryClosureModel)
    )
    with connection.cursor() as cursor:
        cursor.execute(f"LOCK TABLE {tables} IN SHARE MODE")
    return DeliverySlotModel.objects.filter(pk=slot_id).select_for_update(no_key=True).exists()


def LockCheckoutInputsRepository(cart_id: UUID, slot_id: UUID) -> bool:
    """Stabilize mutable inputs until the checkout transaction commits."""
    tables = ", ".join(
        connection.ops.quote_name(model._meta.db_table) for model in (CategoryModel, CartSettingsModel)
    )
    with connection.cursor() as cursor:
        cursor.execute(f"LOCK TABLE {tables} IN SHARE MODE")

    products = CartLineModel.objects.filter(cart_id=cart_id).order_by().values("product_id")
    list(
        ProductModel.objects.filter(pk__in=products).order_by("pk")
        .select_for_update(no_key=True).values_list("pk", flat=True)
    )
    return LockDeliveryInputsRepository(slot_id)
