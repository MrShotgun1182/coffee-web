from datetime import datetime, time, timedelta

from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from catalog.models import ProductModel
from orders.models import OrderModel
from orders.services.delivery_service import TEHRAN


def GetDashboardOrders():
    orders = OrderModel.objects.all()
    today = timezone.localdate(timezone=TEHRAN)
    first_day = today - timedelta(days=6)
    tomorrow = today + timedelta(days=1)
    daily_orders = (
        orders.filter(
            created_at__gte=datetime.combine(first_day, time.min, tzinfo=TEHRAN),
            created_at__lt=datetime.combine(tomorrow, time.min, tzinfo=TEHRAN),
        )
        .annotate(day=TruncDate("created_at", tzinfo=TEHRAN))
        .values("day")
        .annotate(count=Count("pk"), value=Sum("total_toman"))
        .order_by("day")
    )
    by_day = {row["day"]: row for row in daily_orders}
    days = []
    for offset in range(7):
        day = first_day + timedelta(days=offset)
        days.append(by_day.get(day, {"day": day, "count": 0, "value": 0}))
    pending = orders.filter(status=OrderModel.Status.AWAITING_PAYMENT).count()
    recent = orders.select_related("customer").order_by("-created_at", "-pk")[:5]
    return days, pending, recent


def ListStaffProducts(query, category_id):
    products = ProductModel.objects.select_related("category__parent", "suggestion__target__category__parent").order_by("name", "sku")
    if query:
        products = products.filter(Q(name__icontains=query) | Q(sku__icontains=query))
    if category_id:
        products = products.filter(Q(category_id=category_id) | Q(category__parent_id=category_id))
    return products
