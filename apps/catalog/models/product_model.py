from decimal import ROUND_CEILING, Decimal
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import models

from .category_model import CategoryModel


class ProductModel(models.Model):
    class Unit(models.TextChoices):
        PIECE = "piece", "Piece"
        PACK = "pack", "Pack"
        KG = "kg", "Kilogram"
        LITER = "liter", "Liter"
        OTHER = "other", "Other"

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    sku = models.CharField(max_length=80, unique=True)
    name = models.CharField(max_length=255)
    category = models.ForeignKey(CategoryModel, on_delete=models.PROTECT, related_name="products")
    description = models.TextField(blank=True)
    attribute_values = models.JSONField(default=dict, blank=True, editable=False)
    custom_attributes = models.JSONField(default=list, blank=True, editable=False)
    brand = models.CharField(max_length=150, blank=True)
    unit = models.CharField(max_length=10, choices=Unit.choices)
    unit_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=1)
    min_order_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=1)
    quantity_step = models.DecimalField(max_digits=18, decimal_places=3, default=1)
    sale_price_toman = models.DecimalField("selling price (toman)", max_digits=18, decimal_places=0)
    is_active = models.BooleanField(default=True)
    is_orderable = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "product"
        ordering = ("name", "sku")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(sale_price_toman__gte=0), name="catalog_product_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=models.Q(unit_quantity__gt=0, min_order_quantity__gt=0, quantity_step__gt=0),
                name="catalog_product_quantities_positive",
            ),
        ]

    @property
    def specifications(self):
        fields = self.category.effective_fields
        return [
            (field["label"], self.attribute_values[field["id"]])
            for field in fields if self.attribute_values.get(field["id"])
        ] + [(pair["label"], pair["value"]) for pair in self.custom_attributes]

    def __str__(self) -> str:
        return self.name

    @property
    def can_order(self) -> bool:
        return self.is_active and self.is_orderable

    @property
    def requires_whole_quantity(self) -> bool:
        return self.unit in {self.Unit.PIECE, self.Unit.PACK}

    def clean(self) -> None:
        super().clean()
        if self.requires_whole_quantity:
            errors = {}
            for field in ("min_order_quantity", "quantity_step"):
                value = getattr(self, field)
                if isinstance(value, Decimal) and value.is_finite() and value != value.to_integral_value():
                    errors[field] = "Enter a whole quantity for pieces and packs."
            if errors:
                raise ValidationError(errors)

    @property
    def storefront_minimum(self) -> Decimal:
        return Decimal(self.min_order_quantity).to_integral_value(rounding=ROUND_CEILING)

    def accepts_quantity(self, quantity: Decimal) -> bool:
        if not quantity.is_finite() or quantity < self.min_order_quantity or self.quantity_step <= 0:
            return False
        if self.requires_whole_quantity and quantity != quantity.to_integral_value():
            return False
        return (quantity - self.min_order_quantity) % self.quantity_step == 0
