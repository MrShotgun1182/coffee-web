from decimal import Decimal

from django import template

from catalog.models import ProductModel


register = template.Library()
PERSIAN_DIGITS = str.maketrans("0123456789,.", "۰۱۲۳۴۵۶۷۸۹٬٫")
UNIT_LABELS = {
    ProductModel.Unit.PIECE: "عدد",
    ProductModel.Unit.PACK: "بسته",
    ProductModel.Unit.KG: "کیلوگرم",
    ProductModel.Unit.LITER: "لیتر",
    ProductModel.Unit.OTHER: "واحد",
}


@register.filter
def toman_price(value: Decimal) -> str:
    return format(value, ",.0f").translate(PERSIAN_DIGITS)


@register.filter
def persian_unit(product: ProductModel) -> str:
    unit = UNIT_LABELS.get(product.unit, "واحد")
    if product.unit_quantity == 1:
        return unit
    quantity = persian_quantity(product.unit_quantity)
    if product.unit == ProductModel.Unit.PACK:
        return f"بستهٔ {quantity} عددی"
    return f"{quantity} {unit}"


@register.filter
def persian_quantity(value: Decimal) -> str:
    return format(value.normalize(), "f").translate(PERSIAN_DIGITS)
