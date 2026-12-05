from uuid import UUID

from django import forms
from django.contrib import admin
from django.db import transaction
from django.http import HttpRequest, HttpResponse

from catalog import actions as catalog_actions
from catalog import models as catalog_models
from catalog import repositories as catalog_repositories


class CategoryForm(forms.ModelForm):
    class Meta:
        model = catalog_models.CategoryModel
        fields = ("name", "parent", "sort_order", "is_active")

    def clean_parent(self) -> catalog_models.CategoryModel | None:
        parent = self.cleaned_data["parent"]
        catalog_actions.ValidateCategoryParentAction(self.instance.pk, parent.pk if parent else None)
        return parent


@admin.register(catalog_models.CategoryModel)
class CategoryAdmin(admin.ModelAdmin):
    form = CategoryForm
    list_display = ("name", "parent", "sort_order", "is_active")
    list_filter = ("is_active",)
    list_select_related = ("parent",)
    search_fields = ("name",)

    def has_delete_permission(
        self, request: HttpRequest, obj: catalog_models.CategoryModel | None = None,
    ) -> bool:
        return False

    def changeform_view(
        self,
        request: HttpRequest,
        object_id: str | None = None,
        form_url: str = "",
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        if request.method != "POST":
            return super().changeform_view(request, object_id, form_url, extra_context)
        with transaction.atomic():
            catalog_repositories.LockCategoryHierarchyRepository()
            return super().changeform_view(request, object_id, form_url, extra_context)

    def save_model(
        self,
        request: HttpRequest,
        obj: catalog_models.CategoryModel,
        form: forms.ModelForm,
        change: bool,
    ) -> None:
        catalog_actions.SaveCategoryAction(obj)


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
            raise forms.ValidationError("Choose exactly one primary image when the gallery has images.")
        self.primary_image_id = primary[0] if primary else None


class ProductImageInline(admin.TabularInline):
    model = catalog_models.ProductImageModel
    formset = ProductImageFormSet
    fields = ("image", "alt_text", "sort_order", "is_primary")
    extra = 1


@admin.register(catalog_models.ProductModel)
class ProductAdmin(admin.ModelAdmin):
    form = ProductForm
    inlines = (ProductImageInline,)
    list_display = ("name", "sku", "category", "sale_price_toman", "is_active", "is_orderable")
    list_filter = ("is_active", "is_orderable", "unit")
    list_select_related = ("category",)
    search_fields = ("name", "sku", "brand")

    def changeform_view(
        self,
        request: HttpRequest,
        object_id: str | None = None,
        form_url: str = "",
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        if request.method != "POST":
            return super().changeform_view(request, object_id, form_url, extra_context)
        with transaction.atomic():
            catalog_repositories.LockCategoryHierarchyRepository()
            return super().changeform_view(request, object_id, form_url, extra_context)

    def save_model(
        self,
        request: HttpRequest,
        obj: catalog_models.ProductModel,
        form: forms.ModelForm,
        change: bool,
    ) -> None:
        catalog_actions.SaveProductAction(obj)

    def save_formset(
        self,
        request: HttpRequest,
        form: forms.ModelForm,
        formset: ProductImageFormSet,
        change: bool,
    ) -> None:
        if formset.primary_image_id is not None:
            catalog_repositories.ClearOtherPrimaryImagesRepository(form.instance.pk, formset.primary_image_id)
        super().save_formset(request, form, formset, change)
