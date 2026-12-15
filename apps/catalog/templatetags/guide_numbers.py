from django import template

register = template.Library()
DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


@register.filter
def persian_number(value):
    return str(value).translate(DIGITS)


@register.filter
def serving_range(bounds):
    return " تا ".join(map(persian_number, bounds))
