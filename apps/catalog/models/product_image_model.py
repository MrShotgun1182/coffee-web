from uuid import uuid4

from django.db import models

from .product_model import ProductModel


class ProductImageModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    product = models.ForeignKey(ProductModel, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/", max_length=500)
    alt_text = models.CharField(max_length=255, blank=True)
    sort_order = models.IntegerField(default=0)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "product image"
        ordering = ("sort_order", "id")
        constraints = [
            models.UniqueConstraint(
                fields=("product",), condition=models.Q(is_primary=True), name="catalog_product_one_primary",
            ),
        ]
