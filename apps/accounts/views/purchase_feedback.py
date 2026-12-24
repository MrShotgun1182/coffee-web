from django.db.models import Prefetch, Q

from accounts.forms import PurchaseFeedbackForm
from catalog.models import ProductImageModel
from orders.models import OrderModel


def purchases(user):
    return (
        user.orders.with_shortage_outcome()
        .filter(Q(payment_status=OrderModel.PaymentStatus.PAID) | Q(status=OrderModel.Status.DELIVERED))
        .filter(Q(shortage_outcome__isnull=True) | ~Q(shortage_outcome="cancelled"))
        .order_by("-created_at", "-pk")
    )


def feedback_context(order, form=None):
    if not order:
        return {}
    photos = ProductImageModel.objects.order_by("-is_primary", "sort_order", "pk")[:1]
    items = order.items.select_related("product").prefetch_related(
        Prefetch("product__images", queryset=photos, to_attr="thumbnail")
    )
    return {"purchase": order, "purchase_items": items, "feedback_form": form or PurchaseFeedbackForm()}
