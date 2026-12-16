from uuid import uuid4

from django.db import models


class CategoryModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    name = models.CharField(max_length=150)
    parent = models.ForeignKey(
        "self", on_delete=models.PROTECT, related_name="children", null=True, blank=True,
    )
    attribute_fields = models.JSONField(default=list, blank=True, editable=False)
    sort_order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "category"
        verbose_name_plural = "categories"
        ordering = ("sort_order", "name", "id")
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(id=models.F("parent_id")),
                name="catalog_category_parent_is_not_self",
            ),
        ]

    @property
    def effective_fields(self):
        inherited = self.parent.attribute_fields if self.parent_id else []
        return inherited + self.attribute_fields

    def __str__(self) -> str:
        return self.name
