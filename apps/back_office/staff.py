from functools import wraps

from django.contrib.auth import SESSION_KEY, get_user_model
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import render


NAVIGATION = (
    ("dashboard", "داشبورد"),
    ("orders", "سفارش‌ها"),
    ("shopping", "لیست خرید"),
    ("payments", "پرداخت‌ها و رسیدها"),
    ("products", "محصولات"),
    ("offers", "تخفیف‌ها"),
    ("categories", "دسته‌بندی‌ها"),
    ("suggestions", "پیشنهادهای مشتریان"),
    ("feedback", "بازخورد خریدها"),
    ("accounts", "حساب‌ها"),
    ("settings", "تنظیمات"),
)


def active_staff_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            session_user_id = request.session.get(SESSION_KEY)
            if session_user_id and get_user_model().objects.filter(pk=session_user_id, is_active=False).exists():
                raise PermissionDenied
            return redirect_to_login(request.get_full_path())
        if not user.is_active or not user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapped


def RenderStaffPage(request, template, section, context, *, status=200):
    return render(request, template, {
        "staff_name": request.user.full_name.strip() or request.user.mobile,
        "navigation": NAVIGATION,
        "active_sections": ("dashboard", "orders", "shopping", "payments", "products", "offers", "categories", "suggestions", "feedback", "accounts", "settings"),
        "current_section": section,
        **context,
    }, status=status)
