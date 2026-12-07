from uuid import UUID

from django import forms

from catalog import actions as catalog_actions
from catalog import models as catalog_models


class ProductForm(forms.ModelForm):
    class Meta:
        model = catalog_models.ProductModel
        fields = (
            "sku", "name", "category", "brand", "description", "unit", "unit_quantity",
            "min_order_quantity", "quantity_step", "sale_price_toman", "is_active", "is_orderable",
        )

    def clean_category(self) -> catalog_models.CategoryModel:
        category = self.cleaned_data["category"]
        catalog_actions.ValidateProductCategoryAction(category.pk)
        return category


class ProductImageFormSet(forms.BaseInlineFormSet):
    primary_error = "Choose exactly one primary image when the gallery has images."
    primary_image_id: UUID | None = None

    def clean(self) -> None:
        super().clean()
        if any(self.errors):
            return
        gallery = [
            form for form in self.forms
            if form.cleaned_data.get("image") and not form.cleaned_data.get("DELETE")
        ]
        primary = [form.instance.pk for form in gallery if form.cleaned_data.get("is_primary")]
        if gallery and len(primary) != 1:
            raise forms.ValidationError(self.primary_error)
        self.primary_image_id = primary[0] if primary else None
