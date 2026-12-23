from datetime import datetime, timedelta

from django import template

from catalog.templatetags.catalog_display import PERSIAN_DIGITS
from loyalty.checkout import jalali
from orders.services.delivery_service import TEHRAN

register = template.Library()


@register.filter
def local_day(value):
    return jalali(value.astimezone(TEHRAN).date() if isinstance(value, datetime) else value)


@register.filter
def deadline(value):
    last = (value - timedelta(microseconds=1)).astimezone(TEHRAN)
    return f"{jalali(last.date())}، ساعت {last:%H:%M}".translate(PERSIAN_DIGITS)


@register.filter
def score_label(key):
    return {
        "first": "اولین خرید", "weeks": "هفته‌های فعال", "streak": "خرید متوالی",
        "products": "محصولات جدید", "categories": "تنوع دسته‌ها", "missions": "مأموریت‌ها",
        "spend": "مبلغ خرید", "referrals": "دعوت‌های موفق",
    }.get(key, key)


@register.filter
def event_label(key):
    return {"earn": "کسب امتیاز", "restore": "بازگشت امتیاز", "redeem": "استفاده از امتیاز",
            "reverse": "اصلاح امتیاز خرید"}.get(key, key)
