from uuid import UUID

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Prefetch, prefetch_related_objects
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from orders.actions.shortage_actions import GetShortageSummary
from orders.actions.receipt_actions import SetLegacyBankDestination, SubmitReceiptAction

from catalog.models import ProductImageModel
from catalog.templatetags.catalog_display import PERSIAN_DIGITS
from loyalty.checkout import estimates, jalali, offer
from cart.actions import ViewCartAction
from orders.actions.submit_checkout_action import SubmitCheckoutAction
from orders.forms import CheckoutForm, ReceiptUploadForm
from orders.models import OrderModel, ReceiptModel
from orders.receipt_storage import ReceiptImageResponse
from orders.services.promotional_checkout import expire_order, price_plan
from orders.services.checkout_review_service import SignCheckoutReviewService
from orders.services.delivery_service import GetDeliveryOptionsService
from orders.services.payment_service import (
    GetBankSettings, PaymentPrerequisiteError, ReceiptDeadline, ReceiptSubmissionOpen,
)


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def CheckoutView(request: HttpRequest) -> HttpResponse:
    form = CheckoutForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            order = SubmitCheckoutAction(
                request.user.pk, form.cleaned_data["review"], form.cleaned_data["slot"], form.cleaned_data["address"],
                use_rewards=request.POST.get("use_rewards") == "1",
            )
        except ValidationError as error:
            if error.code != "payment_unavailable":
                messages.error(request, error.messages[0])
            if error.code == "cart_changed":
                return redirect("cart:detail")
            form = CheckoutForm(initial={"address": form.cleaned_data["address"]})
        else:
            return redirect("orders:confirmation", order_id=order.pk)

    cart = ViewCartAction(request.user.pk)
    if not cart.is_ready:
        messages.error(request, "برای ثبت سفارش، ابتدا سبد خرید را بررسی کنید.")
        return redirect("cart:detail")

    options = GetDeliveryOptionsService(timezone.now())
    bank_settings = GetBankSettings()
    payment_error = PaymentPrerequisiteError(cart.total_toman, bank_settings)
    ready = bool(options.slots and not payment_error)
    quote = offer(request.user, cart) if ready else None
    standard = price_plan(request.user, cart, False) if ready else None
    with_points = price_plan(request.user, cart, True) if standard and quote else None
    if standard:
        quote = with_points["reward"] if with_points else None
    standard_total = standard["payable"] if standard else int(cart.total_toman)
    payable = with_points["payable"] if with_points and quote else standard_total - (quote["discount"] if quote else 0)
    if ready:
        # A fresh signed quote also replaces stale form data after validation errors.
        token = SignCheckoutReviewService(request.user.pk, cart, options, reward=quote,
                                          standard=standard, with_points=with_points)
        form.initial["review"] = token
        if form.is_bound:
            form.data = form.data.copy()
            form.data["review"] = token
    prefetch_related_objects(
        [row.line.product for row in cart.rows],
        Prefetch("images", queryset=ProductImageModel.objects.order_by("-is_primary", "sort_order", "pk"),
                 to_attr="gallery"),
    )
    weekdays = ("دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه")
    slots = [(str(slot.pk), slot.start_time.strftime("%H:%M").translate(PERSIAN_DIGITS),
              slot.end_time.strftime("%H:%M").translate(PERSIAN_DIGITS)) for slot in options.slots]
    return render(request, "orders/checkout.html", {
        "ready": ready, "quote": quote,
        "estimate": estimates(request.user, cart, options, quote,
                              standard=standard, with_points=with_points) if ready else None,
        "standard": standard,
        "standard_total": standard_total,
        "product_with_points": with_points["discount"] - quote["discount"] if with_points and quote else 0,
        "payable": payable,
        "delivery_day": f"{weekdays[options.date.weekday()]} {jalali(options.date)}",
        "slots": slots, "selected": form["slot"].value(),
        "cart": cart, "form": form, "options": options, "payment_error": payment_error,
        "support_phone": bank_settings.support_phone if bank_settings else "",
    })


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def OrderConfirmationView(request: HttpRequest, order_id: UUID) -> HttpResponse:
    order = get_object_or_404(
        OrderModel.objects.with_shortage_outcome().filter(customer_id=request.user.pk)
        .select_related("coordination", "invoice").prefetch_related(
            Prefetch("items__product__images", queryset=ProductImageModel.objects.order_by("-is_primary", "sort_order", "pk"),
                     to_attr="gallery"),
        ),
        pk=order_id,
    )
    form = ReceiptUploadForm(request.POST, request.FILES) if request.method == "POST" else ReceiptUploadForm()
    if request.method == "POST" and form.is_valid():
        try:
            SubmitReceiptAction(order.pk, request.user.pk, form.cleaned_data["image"], form.extension)
        except ValidationError as error:
            form.add_error(None, error)
            order.refresh_from_db()
        else:
            return redirect("orders:confirmation", order_id=order.pk)

    now = timezone.now()
    can_submit = ReceiptSubmissionOpen(order, now)
    if can_submit and not order.bank_destination and request.method == "GET":
        order.bank_destination = SetLegacyBankDestination(order.pk)

    deadline = ReceiptDeadline(order)
    expired = now >= deadline and order.payment_status in {
        OrderModel.PaymentStatus.PENDING, OrderModel.PaymentStatus.REJECTED,
    }
    if expired and order.offer_deadline:
        expire_order(order.pk)
    bank_settings = GetBankSettings()
    receipt_status = {
        OrderModel.PaymentStatus.UNDER_REVIEW: ReceiptModel.Status.UNDER_REVIEW,
        OrderModel.PaymentStatus.REJECTED: ReceiptModel.Status.REJECTED,
        OrderModel.PaymentStatus.PAID: ReceiptModel.Status.APPROVED,
    }.get(order.payment_status)
    return render(request, "orders/confirmation.html", {
        "order": order, "subtotal": int(order.total_toman) + order.discount_toman,
        "shortage": GetShortageSummary(order) if order.shortage_revision else None,
        "receipt_form": form,
        "receipt": order.receipts.filter(status=receipt_status).first() if receipt_status else None,
        "deadline": deadline,
        "can_submit": can_submit and bool(order.bank_destination),
        "expired": expired,
        "support_phone": bank_settings.support_phone if bank_settings else "",
    })


@never_cache
@login_required
@require_safe
def ReceiptImageView(request: HttpRequest, receipt_id: UUID) -> HttpResponse:
    receipts = ReceiptModel.objects.all()
    if not (request.user.is_active and request.user.is_staff):
        receipts = receipts.filter(order__customer_id=request.user.pk)
    return ReceiptImageResponse(get_object_or_404(receipts, pk=receipt_id))
