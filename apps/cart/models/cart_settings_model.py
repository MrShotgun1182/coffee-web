from django.db import models


class CartSettingsModel(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    minimum_order_amount = models.PositiveBigIntegerField("minimum order amount (toman)", default=0)

    class Meta:
        verbose_name = "cart settings"
        verbose_name_plural = "cart settings"
        constraints = [
            models.CheckConstraint(condition=models.Q(id=1), name="cart_settings_singleton"),
        ]

    def __str__(self) -> str:
        return "Cart settings"
