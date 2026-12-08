from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import override
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from orders.actions.coordinate_delivery_action import CoordinateDeliveryAction
from orders.actions.receipt_actions import ReviewReceiptAction
from orders.models import OrderModel, ReceiptModel

from .order_forms import DeliveryCoordinationForm, OrderFilterForm, ReceiptDecisionForm
from .staff import RenderStaffPage, active_staff_required


@never_cache
@active_staff_required
@require_safe
def OrdersView(request):
    with override("fa"):
        filters = OrderFilterForm(request.GET)
        orders = OrderModel.objects.select_related("customer", "coordination").annotate(
            scheduled_date=Coalesce("coordination__delivery_date", "delivery_date"),
        ).order_by("-created_at", "-pk")
        if filters.is_valid():
            query = filters.cleaned_data["q"]
            if query:
                digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
                mobile = query.translate(digits)
                if mobile.isascii() and mobile.startswith("09"):
                    mobile = "+98" + mobile[1:]
                orders = orders.filter(Q(number__icontains=query) | Q(customer__mobile__icontains=mobile))
            if filters.cleaned_data["payment"]:
                orders = orders.filter(payment_status=filters.cleaned_data["payment"])
            if filters.cleaned_data["date"]:
                orders = orders.filter(scheduled_date=filters.cleaned_data["date"])
            if filters.cleaned_data["queue"]:
                orders = orders.filter(status=filters.cleaned_data["queue"], payment_status=OrderModel.PaymentStatus.PAID)
        else:
            orders = orders.none()
        page = Paginator(orders, 25).get_page(request.GET.get("page"))
        return RenderStaffPage(request, "back_office/orders.html", "orders", {"filters": filters, "page": page})


@never_cache
@active_staff_required
@require_safe
def PaymentsView(request):
    receipts = ReceiptModel.objects.filter(status=ReceiptModel.Status.UNDER_REVIEW).select_related(
        "order", "order__customer",
    ).order_by("submitted_at", "pk")
    page = Paginator(receipts, 25).get_page(request.GET.get("page"))
    return RenderStaffPage(request, "back_office/payments.html", "payments", {"page": page})


def RenderOrderDetail(
    request, order_id, decision_form=None, coordination_form=None, coordination_errors=None, status=200,
):
    order = get_object_or_404(
        OrderModel.objects.select_related("customer", "coordination__coordinated_by", "invoice")
        .prefetch_related("items", "receipts__reviewed_by"),
        pk=order_id,
    )
    if coordination_form is None and order.status == OrderModel.Status.NEEDS_COORDINATION:
        coordination_form = DeliveryCoordinationForm(order_id=order.pk)
    section = "payments" if request.GET.get("from") == "payments" else "orders"
    context = {
        "order": order, "decision_form": decision_form or ReceiptDecisionForm(),
        "coordination_form": coordination_form, "coordination_errors": coordination_errors, "section": section,
    }
    return RenderStaffPage(request, "back_office/order_detail.html", section, context, status=status)


@never_cache
@active_staff_required
@require_safe
def OrderDetailView(request, order_id):
    return RenderOrderDetail(request, order_id)


@never_cache
@active_staff_required
@require_POST
def ReviewReceiptView(request, order_id, receipt_id):
    receipt = get_object_or_404(ReceiptModel.objects.filter(order_id=order_id), pk=receipt_id)
    with override("fa"):
        form = ReceiptDecisionForm(request.POST)
        if not form.is_valid():
            return RenderOrderDetail(request, order_id, decision_form=form, status=400)

        _, applied = ReviewReceiptAction(
            order_id, receipt.pk, request.user, form.cleaned_data["decision"], form.cleaned_data["reason"],
        )
    if applied:
        messages.success(request, "نتیجهٔ بررسی رسید ذخیره شد.")
    else:
        messages.info(request, "این رسید قبلاً بررسی شده است.")
    url = redirect("back_office:order_detail", order_id=order_id)
    if request.GET.get("from") == "payments":
        url["Location"] += "?from=payments"
    return url


@never_cache
@active_staff_required
@require_POST
def CoordinateOrderView(request, order_id):
    get_object_or_404(OrderModel, pk=order_id)
    with override("fa"):
        form = DeliveryCoordinationForm(request.POST, order_id=order_id)
        if form.is_valid():
            data = form.cleaned_data
            try:
                CoordinateDeliveryAction(
                    order_id, request.user, data["date"], data["slot"], data["windows"].get(str(data["slot"])),
                    data["note"],
                )
            except ValidationError as error:
                form.add_error(None, error)
            else:
                messages.success(request, "بازهٔ جدید ثبت شد و سفارش آمادهٔ تأمین است.")
                return redirect("back_office:order_detail", order_id=order_id)
        fresh_form = DeliveryCoordinationForm(order_id=order_id, initial={
            "date": request.POST.get("date"), "note": request.POST.get("note"),
        })
        return RenderOrderDetail(
            request, order_id, coordination_form=fresh_form, status=400, coordination_errors=form.errors,
        )
