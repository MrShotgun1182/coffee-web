from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.forms import PurchaseFeedbackForm
from accounts.models import PurchaseFeedbackModel
from cart.actions import AddCartLineAction
from catalog.models import ProductImageModel
from loyalty.models import Enrollment
from loyalty.scoring import progress
from orders.models import OrderModel

from .purchase_feedback import feedback_context, purchases


def club_summary(user):
    now = timezone.now()
    entry = Enrollment.objects.filter(
        profile__user=user, approved_at__isnull=False, season__published_at__lte=now,
        season__starts_at__lte=now, season__ends_at__gt=now,
    ).select_related("season", "profile").order_by("-season__starts_at").first()
    if not entry:
        return {}
    score = progress(entry)
    return {"points": score["points"], "weeks": score["active_weeks"],
            "limit": entry.season.snapshot["rules"]["week_limit"]}


def dashboard_context(request, *, purchase=None, feedback_form=None):
    user = request.user
    history = user.orders.with_shortage_outcome().order_by("-created_at", "-pk")
    photos = ProductImageModel.objects.order_by("-is_primary", "sort_order", "pk")[:1]
    history = history.select_related("coordination").prefetch_related(
        Prefetch("items__product__images", queryset=photos, to_attr="thumbnail")
    )
    if purchase is None and (request.GET.get("tab") == "orders" or "page" in request.GET):
        return {"orders": Paginator(history, 20).get_page(request.GET.get("page")), "history": True}

    status = OrderModel.Status
    counts = user.orders.aggregate(
        total=Count("pk"), shipping=Count("pk", filter=Q(status=status.OUT_FOR_DELIVERY)),
        delivered=Count("pk", filter=Q(status=status.DELIVERED)),
    )
    active = history.filter(Q(shortage_outcome__isnull=True) | ~Q(shortage_outcome="cancelled"))
    current = active.exclude(status=status.DELIVERED).first()
    if purchase is None:
        purchase = purchases(user).filter(purchase_feedback__isnull=True).first()
    recent = history.first() if not current else None
    return {
        "stats": counts, "club": club_summary(user), "current": current,
        "recent": recent if recent != purchase else None,
        **feedback_context(purchase, feedback_form),
    }


@login_required
@require_POST
def reorder(request, order_id):
    order = get_object_or_404(purchases(request.user), pk=order_id)
    items = list(order.items.all())
    try:
        with transaction.atomic():
            if not items:
                raise ValidationError("این سفارش محصولی ندارد.")
            for item in items:
                if not item.product_id or item.quantity != item.quantity.to_integral_value():
                    raise ValidationError("یکی از اقلام با مقدار قبلی قابل سفارش نیست.")
                AddCartLineAction(request.user.pk, item.product_id, item.quantity)
    except ValidationError as error:
        messages.error(request, f"سبد تغییر نکرد. {error.messages[0]}")
        return redirect("accounts:profile")
    messages.success(request, "اقلام سفارش به سبد اضافه شدند. قیمت و تعداد را بررسی کنید.")
    return redirect("cart:detail")


def submit_feedback(request, order_id):
    order = get_object_or_404(purchases(request.user), pk=order_id)
    form = PurchaseFeedbackForm(request.POST)
    if not form.is_valid():
        context = dashboard_context(request, purchase=order, feedback_form=form)
        return render(request, "accounts/profile.html", context)
    _, created = PurchaseFeedbackModel.objects.get_or_create(order=order, defaults={"text": form.cleaned_data["text"]})
    messages.success(request, "ممنون! نظر شما ثبت شد." if created else "نظر این خرید قبلاً ثبت شده است.")
    return redirect(reverse("accounts:profile") + "#purchase-feedback")
