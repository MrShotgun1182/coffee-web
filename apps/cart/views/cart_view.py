from decimal import Decimal
from uuid import UUID

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.db.models import Prefetch, prefetch_related_objects
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST, require_safe

from catalog.models import ProductImageModel
from loyalty.checkout import offer
from orders.services.promotional_checkout import price_plan
from cart import actions as cart_actions
from cart.repositories import ListCartLinesRepository
from cart.forms import CartQuantityForm, ConfirmCartPriceForm


def _show_quantity_errors(request: HttpRequest, form: CartQuantityForm) -> None:
    for error in form.errors.get("quantity", ()):
        messages.error(request, error)


@login_required
@require_safe
def CartView(request: HttpRequest) -> HttpResponse:
    cart = cart_actions.ViewCartAction(request.user.pk)
    prefetch_related_objects(
        [row.line.product for row in cart.rows if row.product_visible],
        Prefetch("images", queryset=ProductImageModel.objects.order_by("-is_primary", "sort_order", "pk"),
                 to_attr="gallery"),
    )
    priced = cart.rows and all(row.amount_toman is not None and not row.price_changed for row in cart.rows)
    standard = price_plan(request.user, cart, False) if priced else None
    quote = offer(request.user, cart) if cart.is_ready else None
    if standard:
        if quote:
            alternative = price_plan(request.user, cart, True)
            quote = alternative and alternative["reward"]
            if quote:
                quote = dict(quote, discount=standard["payable"] - alternative["payable"])
        by_sku = {}
        for part in standard["parts"]:
            by_sku.setdefault(part["sku"], []).append(dict(
                quantity=Decimal(part["quantity"]), percent=Decimal(part["percent"]),
                net=part["gross"] - part["discount"],
            ))
        for row in cart.rows:
            parts = by_sku[row.line.product.sku]
            if any(part["percent"] for part in parts):
                row.line.breakdown = parts
                row.line.payable = sum(part["net"] for part in parts)
    return render(request, "cart/cart.html", {
        "cart": cart, "quote": quote, "standard": standard,
    })


@require_POST
def AddCartLineView(request: HttpRequest, product_id: UUID) -> HttpResponse:
    product_url = reverse("catalog:product-detail", args=[product_id])
    if not request.user.is_authenticated:
        return redirect_to_login(product_url)
    if request.POST.get("quick") == "1":
        try:
            if request.POST.get("change") == "decrease":
                cart_actions.DecreaseCartLineAction(request.user.pk, product_id)
            else:
                cart_actions.AddCartLineAction(request.user.pk, product_id, None)
        except ValidationError as error:
            if request.headers.get("Accept") == "application/json":
                return JsonResponse({"error": error.messages[0]}, status=400)
            messages.error(request, error.messages[0])
        else:
            if request.headers.get("Accept") == "application/json":
                lines = ListCartLinesRepository(request.user.pk)
                quantity = next((line.quantity for line in lines if line.product_id == product_id), 0)
                return JsonResponse({"count": len(lines), "quantity": str(quantity)})
        if request.POST.get("card"):
            return redirect("catalog:product-list")
        return redirect("cart:detail")
    form = CartQuantityForm(request.POST)
    if not form.is_valid():
        _show_quantity_errors(request, form)
        return redirect(product_url)
    try:
        cart_actions.AddCartLineAction(request.user.pk, product_id, form.cleaned_data["quantity"])
    except ValidationError as error:
        messages.error(request, error.messages[0])
        if error.code == "product_unavailable":
            return redirect("cart:detail")
        return redirect(product_url)
    return redirect("cart:detail")


@login_required
@require_POST
def UpdateCartLineView(request: HttpRequest, line_id: UUID) -> HttpResponse:
    form = CartQuantityForm(request.POST)
    if not form.is_valid():
        _show_quantity_errors(request, form)
        return redirect("cart:detail")
    try:
        cart_actions.UpdateCartLineAction(request.user.pk, line_id, form.cleaned_data["quantity"])
    except ObjectDoesNotExist as error:
        raise Http404 from error
    except ValidationError as error:
        messages.error(request, error.messages[0])
    return redirect("cart:detail")


@login_required
@require_POST
def RemoveCartLineView(request: HttpRequest, line_id: UUID) -> HttpResponse:
    try:
        cart_actions.RemoveCartLineAction(request.user.pk, line_id)
    except ObjectDoesNotExist as error:
        raise Http404 from error
    return redirect("cart:detail")


@login_required
@require_POST
def ConfirmCartLinePriceView(request: HttpRequest, line_id: UUID) -> HttpResponse:
    form = ConfirmCartPriceForm(request.POST)
    if not form.is_valid():
        messages.error(request, "قیمت نمایش‌داده‌شده معتبر نیست. دوباره تلاش کنید.")
        return redirect("cart:detail")
    try:
        cart_actions.ConfirmCartLinePriceAction(request.user.pk, line_id, form.cleaned_data["price_toman"])
    except ObjectDoesNotExist as error:
        raise Http404 from error
    except ValidationError as error:
        messages.error(request, error.messages[0])
    return redirect("cart:detail")
