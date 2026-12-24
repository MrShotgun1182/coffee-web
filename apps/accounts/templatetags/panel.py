from django import template
from django.templatetags.static import static
from django.utils import timezone
from django.utils.html import format_html

from catalog.templatetags.catalog_display import PERSIAN_DIGITS
from loyalty.templatetags.club import local_day

register = template.Library()


@register.simple_tag
def icon(name):
    return format_html('<svg aria-hidden="true"><use href="{}#{}"></use></svg>', static("landing/panel-icons.svg"), name)


@register.simple_tag
def today():
    return local_day(timezone.now())


@register.filter
def digits(value):
    return str(value).translate(PERSIAN_DIGITS)


@register.filter
def order_step(order):
    if order.shortage_outcome == "cancelled":
        return 0
    return {"ready_for_sourcing": 1, "sourcing": 2, "out_for_delivery": 3, "delivered": 4}.get(order.status, 0)
