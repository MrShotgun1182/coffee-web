from uuid import uuid4

from django.db import models

from .cart_model import CartModel


class CartLineModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    cart = models.ForeignKey(CartModel, on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey("catalog.ProductModel", on_delete=models.PROTECT, related_name="+")
    quantity = models.DecimalField(max_digits=18, decimal_places=3)
    confirmed_unit_price_toman = models.DecimalField(max_digits=18, decimal_places=0)

    class Meta:
        ordering = ("product__name", "product__sku")
        constraints = [
            models.UniqueConstraint(fields=("cart", "product"), name="cart_one_line_per_product"),
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0, confirmed_unit_price_toman__gte=0),
                name="cart_line_valid_quantity_and_price",
            ),
        ]
