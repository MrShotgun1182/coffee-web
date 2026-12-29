from uuid import uuid4

from django.db import models


class ProductComparisonSuggestion(models.Model):
    source = models.OneToOneField("ProductModel", on_delete=models.CASCADE, related_name="suggestion")
    target = models.ForeignKey("ProductModel", on_delete=models.CASCADE, related_name="recommended_by")
    revision = models.UUIDField(default=uuid4, editable=False)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=~models.Q(source=models.F("target")), name="comparison_distinct"),
        ]

    @property
    def status(self):
        for product in (self.source, self.target):
            category = product.category
            if not category.is_active or (category.parent_id and not category.parent.is_active):
                return "توقف نمایش (دسته پنهان)"
        return "فعال" if self.target.can_order else "توقف نمایش (محصول پیشنهادی ناموجود)"
