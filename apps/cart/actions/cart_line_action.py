from decimal import Decimal
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction

from cart import models as cart_models
from cart import repositories as cart_repositories
from cart import services as cart_services
from catalog import models as catalog_models
from catalog import repositories as catalog_repositories


def _get_orderable_product(product_id: UUID) -> catalog_models.ProductModel:
    product = catalog_repositories.GetOrderableProductRepository(product_id)
    if product is None:
        raise ValidationError("این محصول در دسترس نیست.", code="product_unavailable")
    return product


@transaction.atomic
def AddCartLineAction(customer_id: UUID, product_id: UUID, quantity: Decimal) -> None:
    if not quantity.is_finite() or quantity <= 0:
        raise ValidationError("مقدار باید بیشتر از صفر باشد.", code="invalid_cart_quantity")
    cart = cart_repositories.LockCartRepository(customer_id, create=True)
    product = _get_orderable_product(product_id)
    line = cart_repositories.GetLineForProductRepository(cart.pk, product.pk)
    if line is None:
        line = cart_models.CartLineModel(
            cart=cart, product=product, quantity=quantity, confirmed_unit_price_toman=product.sale_price_toman,
        )
    else:
        line.quantity += quantity
    cart_services.ValidateCartQuantityService(product, line.quantity)
    cart_repositories.SaveCartLineRepository(line)


@transaction.atomic
def UpdateCartLineAction(customer_id: UUID, line_id: UUID, quantity: Decimal) -> None:
    cart = cart_repositories.LockCartRepository(customer_id)
    line = cart_repositories.GetCartLineRepository(cart.pk, line_id)
    product = _get_orderable_product(line.product_id)
    cart_services.ValidateCartQuantityService(product, quantity)
    line.quantity = quantity
    cart_repositories.SaveCartLineRepository(line)


@transaction.atomic
def RemoveCartLineAction(customer_id: UUID, line_id: UUID) -> None:
    cart = cart_repositories.LockCartRepository(customer_id)
    line = cart_repositories.GetCartLineRepository(cart.pk, line_id)
    cart_repositories.RemoveCartLineRepository(line)
