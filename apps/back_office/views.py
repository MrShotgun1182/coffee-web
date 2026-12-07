from django.contrib.auth import SESSION_KEY, get_user_model
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from orders.models import OrderModel
from orders.services.delivery_service import TEHRAN

from .selectors import GetDashboardOrders

PERSIAN_DIGITS = str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹٬")
WEEKDAYS = ("دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه")
PAYMENT_LABELS = {OrderModel.PaymentStatus.PENDING: "در انتظار پرداخت"}
NAVIGATION = (
    ("dashboard", "داشبورد"),
    ("orders", "سفارش‌ها"),
    ("payments", "پرداخت‌ها و رسیدها"),
    ("products", "محصولات"),
    ("categories", "دسته‌بندی‌ها"),
    ("accounts", "حساب‌ها"),
    ("settings", "تنظیمات"),
)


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
@require_safe
def DashboardView(request):
    user = request.user
    if not user.is_authenticated:
        session_user_id = request.session.get(SESSION_KEY)
        if session_user_id and get_user_model().objects.filter(pk=session_user_id, is_active=False).exists():
            raise PermissionDenied
        return redirect_to_login(request.get_full_path())
    if not user.is_active or not user.is_staff:
        raise PermissionDenied

    days, pending, recent = GetDashboardOrders()
    today = days[-1]
    return render(request, "back_office/dashboard.html", {
        "staff_name": user.full_name.strip() or user.mobile,
        "navigation": NAVIGATION,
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
                "payment": PAYMENT_LABELS.get(order.payment_status, "نامشخص"),
            }
            for order in recent
        ],
    })
