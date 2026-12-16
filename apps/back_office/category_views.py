from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Prefetch
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import override
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from catalog.actions import SaveCategoryAction
from catalog.models import CategoryModel
from catalog.repositories import LockCategoryHierarchyRepository

from .attributes import attribute_rows, clean_rows
from .staff import RenderStaffPage, active_staff_required


class StaffCategoryForm(forms.ModelForm):
    parent = forms.ModelChoiceField(
        label="دستهٔ مادر", required=False, empty_label="بدون مادر (دستهٔ اصلی)",
        queryset=CategoryModel.objects.filter(parent=None),
        error_messages={"invalid_choice": "فقط دستهٔ اصلی را می‌توانید به عنوان مادر انتخاب کنید."},
    )

    class Meta:
        model = CategoryModel
        fields = ("name", "parent", "sort_order", "is_active")
        labels = {"name": "نام دسته", "sort_order": "ترتیب نمایش", "is_active": "فعال"}
        help_texts = {"sort_order": "عدد کوچک‌تر زودتر نمایش داده می‌شود."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.attribute_rows = attribute_rows(self, self.instance.attribute_fields, definitions=True)
        self.fields["parent"].queryset = self.fields["parent"].queryset.exclude(pk=self.instance.pk)

    def clean(self):
        data = super().clean()
        if "parent" not in data:
            return data
        parent = data["parent"]
        reserved = [field["label"] for field in parent.attribute_fields] if parent else []
        if not parent and not self.instance._state.adding:
            for fields in self.instance.children.values_list("attribute_fields", flat=True):
                reserved.extend(field["label"] for field in fields)
        self.instance.attribute_fields = clean_rows(self, reserved, definitions=True)
        if not parent and self.instance.parent_id and self.instance.products.exists():
            self.add_error("parent", "پیش از تبدیل به دستهٔ اصلی، محصولات را به زیردسته‌ای دیگر منتقل کنید.")
        if data.get("name") and CategoryModel.objects.filter(
            parent=parent, name__iexact=data["name"],
        ).exclude(pk=self.instance.pk).exists():
            self.add_error("name", "این نام در همین سطح ثبت شده است.")
        return data


@never_cache
@active_staff_required
@require_safe
def CategoriesView(request):
    nodes = CategoryModel.objects.annotate(product_count=Count("products"))
    roots = nodes.filter(parent=None).prefetch_related(Prefetch("children", queryset=nodes))
    return RenderStaffPage(request, "back_office/categories.html", "categories", {"roots": roots})


@never_cache
@active_staff_required
@require_http_methods(["GET", "HEAD", "POST"])
@override("fa")
@transaction.atomic
def CategoryFormView(request, category_id=None):
    if request.method == "POST":
        LockCategoryHierarchyRepository()
    node = get_object_or_404(CategoryModel, pk=category_id) if category_id else CategoryModel()
    form = StaffCategoryForm(
        request.POST if request.method == "POST" else None, instance=node,
        initial={} if category_id else {"parent": request.GET.get("parent")},
    )
    if form.is_valid():
        try:
            SaveCategoryAction(form.save(commit=False))
        except ValidationError as error:
            messages = {
                "category_has_children": "دسته‌ای که زیردسته دارد باید اصلی بماند.",
                "parent_has_products": "ابتدا محصولات مستقیم دستهٔ مادر را به زیردسته‌ای دیگر منتقل کنید.",
            }
            form.add_error("parent", messages.get(error.code, "دستهٔ مادر معتبر نیست."))
        else:
            return redirect("back_office:categories")
    return RenderStaffPage(request, "back_office/category_form.html", "categories", {
        "form": form, "editing": bool(category_id),
    })
