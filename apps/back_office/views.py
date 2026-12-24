from django.contrib import messages
from django.shortcuts import redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from accounts.models import ProductSuggestionModel, PurchaseFeedbackModel, UserModel
from catalog.models import StorefrontSettings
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


@never_cache
@active_staff_required
@require_safe
def AccountsView(request):
    query = request.GET.get("q", "").strip()[:150]
    customers = UserModel.objects.filter(is_staff=False).select_related(
        "cafe_profile", "cafe_photo",
    ).defer("cafe_photo__webp").order_by("-created_at", "pk")
    if query:
        number = query.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
        if number.startswith("09"):
            number = "+98" + number[1:]
        customers = customers.filter(
            Q(full_name__icontains=query) | Q(cafe_profile__name__icontains=query) | Q(mobile__contains=number)
        )
    return RenderStaffPage(request, "back_office/accounts.html", "accounts", {
        "page": Paginator(customers, 20).get_page(request.GET.get("page")), "query": query,
    })


@never_cache
@active_staff_required
@require_http_methods(["GET", "HEAD", "POST"])
def SettingsView(request):
    if request.method == "POST":
        enabled = request.POST.get("rain_enabled") == "on"
        StorefrontSettings.objects.update_or_create(pk=1, defaults={"rain_enabled": enabled})
        messages.success(request, "بارش باران فعال شد." if enabled else "بارش باران خاموش شد.")
        return redirect("back_office:settings")
    return RenderStaffPage(request, "back_office/settings.html", "settings", {
        "rain_enabled": StorefrontSettings.rain_is_enabled(),
    })
