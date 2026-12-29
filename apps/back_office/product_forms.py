from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.forms import inlineformset_factory

from catalog.forms import ProductForm, ProductImageFormSet
from catalog.models import CategoryModel, ProductImageModel, ProductModel
from catalog.templatetags.catalog_display import UNIT_LABELS

from .comparisons import validate_choice
from .attributes import clean_product_attributes, prepare_product_attributes


class CategoryChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, category):
        if category.parent_id:
            return f"{category.parent.name} / {category.name}"
        return category.name


class ProductFilterForm(forms.Form):
    q = forms.CharField(label="نام یا کد کالا", required=False)
    category = CategoryChoiceField(
        label="دسته‌بندی", queryset=CategoryModel.objects.select_related("parent"),
        required=False, empty_label="همهٔ دسته‌بندی‌ها",
    )


class StaffProductForm(ProductForm):
    category = CategoryChoiceField(
        label="زیردسته", queryset=CategoryModel.objects.filter(parent__isnull=False).select_related("parent").order_by("parent", "sort_order", "name", "id"),
        empty_label="انتخاب زیردسته",
        help_text="مسیر دستهٔ اصلی و زیردسته را انتخاب کنید.",
    )
    unit = forms.ChoiceField(label="واحد فروش", choices=[("", "انتخاب واحد"), *UNIT_LABELS.items()])

    class Meta(ProductForm.Meta):
        labels = {
            "sku": "کد کالا (SKU)", "name": "نام محصول", "brand": "برند",
            "description": "توضیحات", "unit_quantity": "مقدار در هر واحد فروش",
            "min_order_quantity": "حداقل تعداد سفارش", "quantity_step": "گام افزایش تعداد",
            "sale_price_toman": "قیمت فروش (تومان)", "is_active": "فعال",
            "is_orderable": "قابل سفارش",
        }
        widgets = {
            "sku": forms.TextInput(attrs={"dir": "ltr", "spellcheck": "false"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }
        error_messages = {"sku": {"unique": "محصولی با این کد کالا وجود دارد."}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        prepare_product_attributes(self)
        if self.instance._state.adding:
            self.initial["is_orderable"] = False
        for field in ("unit_quantity", "min_order_quantity", "quantity_step"):
            self.fields[field].validators.append(MinValueValidator(Decimal("0.001")))
            self.fields[field].widget.attrs["min"] = "0.001"
        self.fields["sale_price_toman"].validators.append(MinValueValidator(0))
        self.fields["sale_price_toman"].widget.attrs["min"] = "0"

    def clean(self):
        data = super().clean()
        if category := data.get("category"):
            clean_product_attributes(self, category)
        validate_choice(self)
        return data

    def clean_category(self):
        try:
            return super().clean_category()
        except ValidationError as error:
            if error.code == "category_not_leaf":
                raise ValidationError("یک زیردسته انتخاب کنید.", code=error.code) from error
            raise

    def _update_errors(self, errors):
        for field_errors in errors.error_dict.values():
            for error in field_errors:
                if error.message == "Enter a whole quantity for pieces and packs.":
                    error.message = "برای عدد و بسته، مقدار صحیح وارد کنید."
        super()._update_errors(errors)


class StaffImageFormSet(ProductImageFormSet):
    primary_error = "برای گالری دارای تصویر، دقیقاً یک تصویر اصلی انتخاب کنید."

    def add_fields(self, form, index):
        super().add_fields(form, index)
        form.fields["DELETE"].label = "حذف این تصویر"

    def clean(self):
        if not self.management_form.is_valid():
            raise ValidationError("اطلاعات گالری ناقص است. صفحه را دوباره بارگذاری کنید.")
        existing = set(self.get_queryset().values_list("pk", flat=True))
        submitted = [form.instance.pk for form in self.initial_forms if not form.instance._state.adding]
        if len(submitted) != self.initial_form_count() or len(submitted) != len(existing) or set(submitted) != existing:
            raise ValidationError("گالری تغییر کرده است. صفحه را دوباره بارگذاری کنید.")
        super().clean()


StaffGalleryFormSet = inlineformset_factory(
    ProductModel, ProductImageModel, formset=StaffImageFormSet, extra=1,
    fields=("image", "alt_text", "sort_order", "is_primary"),
    labels={"image": "فایل تصویر", "alt_text": "متن جایگزین", "sort_order": "ترتیب نمایش", "is_primary": "تصویر اصلی"},
    widgets={"image": forms.FileInput(attrs={"accept": "image/*"})},
)
