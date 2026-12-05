from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import DecimalValidator

from catalog import models as catalog_models


def ValidateCartQuantityService(product: catalog_models.ProductModel, quantity: Decimal) -> None:
    DecimalValidator(max_digits=18, decimal_places=3)(quantity)
    if not product.accepts_quantity(quantity):
        raise ValidationError(
            "مقدار را بر اساس حداقل و گام سفارش محصول وارد کنید.",
            code="invalid_cart_quantity",
        )
