from uuid import UUID

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from cart.actions import ViewCartAction
from orders.actions.submit_checkout_action import SubmitCheckoutAction
from orders.forms import CheckoutForm
from orders.models import OrderModel
from orders.services.checkout_review_service import SignCheckoutReviewService
from orders.services.delivery_service import GetDeliveryOptionsService


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def CheckoutView(request: HttpRequest) -> HttpResponse:
    form = CheckoutForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            order = SubmitCheckoutAction(
                request.user.pk, form.cleaned_data["review"], form.cleaned_data["slot"], form.cleaned_data["address"],
            )
        except ValidationError as error:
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
    if options.slots:
        form.fields["slot"].widget.choices = [
            ("", "انتخاب کنید"),
            *(
                (slot.pk, f"{slot.label} | {slot.start_time.isoformat()} تا {slot.end_time.isoformat()}")
                for slot in options.slots
            ),
        ]
        if not form.is_bound:
            form.initial["review"] = SignCheckoutReviewService(request.user.pk, cart, options)

    return render(request, "orders/checkout.html", {"cart": cart, "form": form, "options": options})


@never_cache
@login_required
@require_safe
def OrderConfirmationView(request: HttpRequest, order_id: UUID) -> HttpResponse:
    order = get_object_or_404(
        OrderModel.objects.filter(customer_id=request.user.pk).prefetch_related("items"), pk=order_id,
    )
    return render(request, "orders/confirmation.html", {"order": order})
