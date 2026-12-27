from django.conf import settings
from django.db import models


class Favorite(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey("ProductModel", related_name="favorites", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["owner", "product"], name="unique_product_favorite"),
        ]
        indexes = [models.Index(fields=["owner", "-created_at", "-id"])]
