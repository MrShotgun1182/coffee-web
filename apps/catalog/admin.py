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
