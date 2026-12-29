from dataclasses import dataclass, field
from datetime import date as DeliveryDate
from decimal import Decimal
from hashlib import sha256
from uuid import UUID

from django import forms
from django.db import transaction
from django.db.models.functions import Coalesce
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from catalog.templatetags.catalog_display import persian_unit
from orders.models import OrderModel, PurchaseMark, ShortageResolutionModel

from .staff import RenderStaffPage, active_staff_required


class ShoppingFilter(forms.Form):
    date = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    left = forms.BooleanField(required=False)


@dataclass
class Share:
    item_id: int
    revision: int
    customer_id: UUID
    cafe: str
    date: DeliveryDate
    quantity: Decimal
    bought: bool


@dataclass
class Group:
    name: str
    sku: str
    unit: str
    substitute: bool
    shares: list[Share] = field(default_factory=list)

    @property
    def cafe_count(self):
        return len({s.customer_id for s in self.shares})

    @property
    def total(self):
        return sum(s.quantity for s in self.shares)

    @property
    def remaining(self):
        return sum(s.quantity for s in self.shares if not s.bought)

    @property
    def token(self):
        # Include the exact displayed membership and completion state in each write.
        return sha256(repr(self).encode()).hexdigest()

    def save_checks(self, buyer, checked):
        marks = PurchaseMark.objects.filter(
            item_id__in=[s.item_id for s in self.shares], substitute=self.substitute,
        )
        if checked:
            PurchaseMark.objects.bulk_create([
                PurchaseMark(item_id=s.item_id, substitute=self.substitute, revision=s.revision, buyer=buyer)
                for s in self.shares if not s.bought
            ], update_conflicts=True, unique_fields=["item", "substitute"],
                update_fields=["revision", "buyer", "purchased_at"])
        else:
            marks.delete()


def shopping_list(day, *, lock=False):
    orders = OrderModel.objects.filter(
        payment_status=OrderModel.PaymentStatus.PAID,
        status__in=[OrderModel.Status.READY_FOR_SOURCING, OrderModel.Status.SOURCING],
    ).annotate(scheduled=Coalesce("coordination__delivery_date", "delivery_date")).order_by("pk")
    dates = set()
    if day:
        dates = set(orders.order_by().values_list("scheduled", flat=True).distinct())
        dates.add(day)
        orders = orders.filter(scheduled=day)
    if lock:
        orders = orders.select_for_update(of=("self",))
    orders = orders.select_related("customer__cafe_profile").prefetch_related(
        "items__purchase_marks", "shortage_resolutions__lines",
    )
    groups, customers = {}, set()
    count = 0
    for order in orders:
        resolution = next(iter(order.shortage_resolutions.all()), None)
        if resolution and resolution.outcome == ShortageResolutionModel.Outcome.CANCELLED:
            continue
        revision = resolution.pk if resolution else 0
        lines = {line.original_item_id: line for line in resolution.lines.all()} if resolution else {}
        profile = getattr(order.customer, "cafe_profile", None)
        cafe = (profile and profile.name) or order.customer.full_name or order.number
        dates.add(order.scheduled)
        customers.add(order.customer_id)
        count += 1
        for item in order.items.all():
            line = lines.get(item.pk)
            quantity = line.final_quantity if line else item.quantity
            bought = {m.substitute for m in item.purchase_marks.all() if m.revision == revision}
            if quantity:
                identity = item.purchased_product or str(item.product_id or item.sku)
                key = ("product", identity, item.sku, item.unit, item.unit_quantity)
                group = groups.setdefault(key, Group(item.product_name, item.sku, persian_unit(item), False))
                group.shares.append(Share(item.pk, revision, order.customer_id, cafe, order.scheduled, quantity, False in bought))
            if line and line.substitute_quantity:
                key = ("substitute", line.substitute_name, line.substitute_unit)
                group = groups.setdefault(key, Group(line.substitute_name, "", line.substitute_unit, True))
                group.shares.append(Share(item.pk, revision, order.customer_id, cafe, order.scheduled, line.substitute_quantity,
                                          True in bought))
    rows = sorted(groups.values(), key=lambda g: (g.name, g.sku, g.unit))
    return dict(rows=rows, dates=sorted(dates), cafes=len(customers), orders=count,
                completed=sum(not row.remaining for row in rows))


@never_cache
@active_staff_required
@require_http_methods(["GET", "HEAD", "POST"])
def ShoppingView(request):
    filters = ShoppingFilter(request.GET)
    if not filters.is_valid():
        return RenderStaffPage(request, "back_office/shopping.html", "shopping",
                               {"error": "تاریخ تحویل نامعتبر است."}, status=400)
    day = filters.cleaned_data["date"]
    error = ""
    if request.method == "POST":
        with transaction.atomic():
            data = shopping_list(day, lock=True)
            group = next((g for g in data["rows"] if g.token == request.POST.get("token")), None)
            state = request.POST.get("checked")
            if group and state in ("0", "1") and bool(group.remaining) == (state == "1"):
                group.save_checks(request.user, state == "1")
                return redirect(request.get_full_path())
            error = "لیست تغییر کرده است. مقدارهای جدید را بررسی کنید."
    else:
        data = shopping_list(day)
    return RenderStaffPage(request, "back_office/shopping.html", "shopping",
                           dict(data, day=day, left=filters.cleaned_data["left"], error=error),
                           status=409 if error else 200)
