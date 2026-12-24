from django.core.paginator import Paginator
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from accounts.models import ProductSuggestionModel, PurchaseFeedbackModel
from orders.services.delivery_service import TEHRAN

from .selectors import GetDashboardOrders
from .staff import RenderStaffPage, active_staff_required

PERSIAN_DIGITS = str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹٬")
WEEKDAYS = ("دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه")


def PersianNumber(value):
    return f"{value:,}".translate(PERSIAN_DIGITS)


def ChartPoints(days, key):
    maximum = max(day[key] for day in days) or 1
    return [
        {
            "label": WEEKDAYS[day["day"].weekday()],
            "date": day["day"].isoformat().translate(PERSIAN_DIGITS),
            "value": PersianNumber(day[key]),
            "height": max(1, round(100 * day[key] / maximum)) if day[key] else 0,
        }
        for day in days
    ]


@never_cache
@active_staff_required
@require_safe
def DashboardView(request):
    days, pending, recent = GetDashboardOrders()
    today = days[-1]
    return RenderStaffPage(request, "back_office/dashboard.html", "dashboard", {
        "summaries": (
            ("سفارش‌های ثبت‌شده امروز", PersianNumber(today["count"]), ""),
            ("ارزش سفارش‌های ثبت‌شده امروز", PersianNumber(today["value"]), "تومان"),
            ("کل سفارش‌های در انتظار پرداخت", PersianNumber(pending), ""),
        ),
        "charts": (
            ("تعداد سفارش‌ها", "سفارش", ChartPoints(days, "count")),
            ("ارزش سفارش‌های ثبت‌شده", "تومان", ChartPoints(days, "value")),
        ),
        "recent_orders": [
            {
                "number": order.number,
                "customer": order.customer.full_name.strip() or "—",
                "time": order.created_at.astimezone(TEHRAN).strftime("%Y/%m/%d، %H:%M").translate(PERSIAN_DIGITS),
                "total": PersianNumber(order.total_toman),
                "payment": order.get_payment_status_display(),
            }
            for order in recent
        ],
    })


@never_cache
@active_staff_required
@require_safe
def SuggestionsView(request):
    suggestions = ProductSuggestionModel.objects.select_related("customer")
    page = Paginator(suggestions, 20).get_page(request.GET.get("page"))
    return RenderStaffPage(request, "back_office/suggestions.html", "suggestions", {"page": page})


@never_cache
@active_staff_required
@require_safe
def FeedbackView(request):
    feedback = PurchaseFeedbackModel.objects.select_related("order__customer")
    page = Paginator(feedback, 20).get_page(request.GET.get("page"))
    return RenderStaffPage(request, "back_office/suggestions.html", "feedback", {
        "page": page, "feedback": True,
    })
