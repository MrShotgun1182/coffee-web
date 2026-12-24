from django.contrib import messages
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.forms import PurchaseFeedbackForm
from accounts.models import PurchaseFeedbackModel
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


def submit_feedback(request, order_id):
    order = get_object_or_404(purchases(request.user), pk=order_id)
    form = PurchaseFeedbackForm(request.POST)
    if not form.is_valid():
        return render(request, "accounts/profile.html", feedback_context(order, form))
    _, created = PurchaseFeedbackModel.objects.get_or_create(order=order, defaults={"text": form.cleaned_data["text"]})
    messages.success(request, "ممنون! نظر شما ثبت شد." if created else "نظر این خرید قبلاً ثبت شده است.")
    return redirect(reverse("accounts:profile") + "#purchase-feedback")
