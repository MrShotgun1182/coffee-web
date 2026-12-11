from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import override
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from orders.actions.coordinate_delivery_action import CoordinateDeliveryAction
from orders.actions.receipt_actions import ReviewReceiptAction
from orders.actions.fulfillment_action import FulfillmentTargets, TransitionFulfillmentAction
from orders.actions.shortage_actions import ConfirmManualReturnAction, GetShortageSummary, ResolveShortageAction
from orders.models import OrderModel, ReceiptModel, ShortageResolutionModel

from .order_forms import (
    DeliveryCoordinationForm, FulfillmentForm, ManualReturnForm, OrderFilterForm,
    ReceiptDecisionForm, ShortageLineForm, ShortageResolutionForm,
)
from .staff import RenderStaffPage, active_staff_required


@never_cache
@active_staff_required
@require_safe
def OrdersView(request):
    with override("fa"):
        filters = OrderFilterForm(request.GET)
        orders = OrderModel.objects.with_shortage_outcome().select_related("customer", "coordination").annotate(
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
            queue = filters.cleaned_data["queue"]
            cancelled = ShortageResolutionModel.Outcome.CANCELLED
            if queue == cancelled:
                orders = orders.filter(shortage_outcome=cancelled)
            elif queue:
                orders = orders.filter(
                    Q(shortage_outcome__isnull=True) | ~Q(shortage_outcome=cancelled),
                    status=queue, payment_status=OrderModel.PaymentStatus.PAID,
                )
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
    operations=None,
):
    order = get_object_or_404(
        OrderModel.objects.with_shortage_outcome().select_related(
            "customer__cafe_profile", "coordination__coordinated_by", "invoice",
        ).prefetch_related("items", "receipts__reviewed_by"),
        pk=order_id,
    )
    if order.shortage_outcome == ShortageResolutionModel.Outcome.CANCELLED:
        coordination_form = None
    elif coordination_form is None and order.status == OrderModel.Status.NEEDS_COORDINATION:
        coordination_form = DeliveryCoordinationForm(order_id=order.pk)
    section = "payments" if request.GET.get("from") == "payments" else "orders"
    context = {
        "order": order, "decision_form": decision_form or ReceiptDecisionForm(),
        "coordination_form": coordination_form, "coordination_errors": coordination_errors, "section": section,
        **OrderOperationsContext(order),
        **(operations or {}),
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


def OrderOperationsContext(order):
    transitions = list(order.fulfillment_transitions.select_related("actor"))
    advance, correction = FulfillmentTargets(order, order.shortage_outcome)
    initial = {"expected_status": order.status, "revision": transitions[0].pk if transitions else 0}
    context = {
        "transitions": transitions, "advance": advance, "correction": correction,
        "advance_form": FulfillmentForm(initial={**initial, "target": advance}, prefix="advance"),
        "correction_form": FulfillmentForm(initial={**initial, "target": correction}, prefix="correction"),
    }
    if order.payment_status == OrderModel.PaymentStatus.PAID:
        summary = GetShortageSummary(order)
        revision = {"revision": summary.revision, "return_revision": summary.return_revision}
        latest = summary.resolution
        prior_lines = {line.original_item_id: line for line in latest.lines.all()} if latest else {}
        context.update(
            shortage=summary,
            resolutions=order.shortage_resolutions.select_related("actor").prefetch_related("lines__original_item"),
            manual_returns=order.manual_returns.select_related("actor"),
            resolution_form=ShortageResolutionForm(initial={**revision, "outcome": latest.outcome if latest else ""}),
            shortage_lines=[ShortageLineForm(item=item, prior_line=prior_lines.get(item.pk)) for item in order.items.all()],
            return_form=ManualReturnForm(initial=revision),
        )
    return context


@never_cache
@active_staff_required
@require_POST
def OrderOperationView(request, order_id, operation):
    order = get_object_or_404(OrderModel.objects.prefetch_related("items"), pk=order_id)
    with override("fa"):
        context = {}
        if operation in ("advance", "correction"):
            form = FulfillmentForm(request.POST, prefix=operation)
            apply = TransitionFulfillmentAction
        elif operation == "resolve":
            form = ShortageResolutionForm(request.POST)
            lines = [ShortageLineForm(request.POST, item=item) for item in order.items.all()]
            context.update(resolution_form=form, shortage_lines=lines)
            apply = ResolveShortageAction
        elif operation == "return":
            form = ManualReturnForm(request.POST)
            context["return_form"] = form
            apply = ConfirmManualReturnAction
        else:
            raise Http404

        valid = form.is_valid()
        extra = {}
        if operation == "resolve":
            line_results = [line.is_valid() for line in lines]
            valid = valid and all(line_results)
            extra["lines"] = {line.item.pk: line.cleaned_data for line in lines}
        status = 400
        if valid:
            try:
                apply(order_id, request.user, **form.cleaned_data, **extra)
            except ValidationError as error:
                form.add_error(None, error)
                if error.code == "stale":
                    status = 409
            else:
                messages.success(request, "تغییر سفارش ثبت شد.")
                return redirect("back_office:order_detail", order_id=order_id)
        if operation in ("advance", "correction"):
            context["fulfillment_errors"] = form.errors
        return RenderOrderDetail(request, order_id, operations=context, status=status)
