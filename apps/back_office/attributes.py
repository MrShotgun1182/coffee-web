from uuid import uuid4

from django import forms

from catalog.models import CategoryModel


def attribute_rows(form, initial, *, definitions=False):
    """Keep submitted rows intact on validation errors, including the final blank row."""
    if not form.is_bound or "attribute_label" not in form.data:
        return [*initial, {}]
    labels = form.data.getlist("attribute_label")
    key = "id" if definitions else "value"
    values = form.data.getlist("attribute_" + key)
    if len(labels) != len(values):
        form.invalid_rows = True
    return [{"label": label.strip(), key: value.strip()} for label, value in zip(labels, values)] or [{}]


def clean_rows(form, reserved, *, definitions=False):
    if getattr(form, "invalid_rows", False):
        raise forms.ValidationError("ردیف‌ها کامل نیستند یا بیش از ۱۰۰ ویژگی وارد شده است.")
    existing = {field["id"] for field in form.instance.attribute_fields} if definitions else set()
    seen = {name.casefold() for name in reserved}
    result = []
    for row in form.attribute_rows:
        label = row.get("label", "")
        value = row.get("value", "")
        if not label and not value:
            continue
        if not label or (not definitions and not value):
            raise forms.ValidationError("نام و مقدار هر ویژگی را کامل کنید.")
        if len(label) > 80 or len(value) > 500 or len(result) >= 100:
            raise forms.ValidationError("حداکثر ۱۰۰ ویژگی با نام ۸۰ و مقدار ۵۰۰ نویسه‌ای مجاز است.")
        if label.casefold() in seen:
            raise forms.ValidationError(f"ویژگی «{label}» تکراری است.")
        seen.add(label.casefold())
        if definitions:
            key = row.get("id")
            if key and key not in existing:
                raise forms.ValidationError("ویژگی‌ها تغییر کرده‌اند. صفحه را دوباره بارگذاری کنید.")
            existing.discard(key)
            result.append({"id": key or uuid4().hex, "label": label})
        else:
            result.append({"label": label, "value": value})
    return result


def prepare_product_attributes(form):
    form.attribute_rows = attribute_rows(form, form.instance.custom_attributes)
    selected = str(form["category"].value())
    form.attribute_groups = []
    form.category_parents = {}
    for node in CategoryModel.objects.only("id", "name", "parent_id", "attribute_fields"):
        owner = str(node.pk)
        if node.parent_id:
            form.category_parents[owner] = str(node.parent_id)
        if node.attribute_fields:
            fields = []
            for field in node.attribute_fields:
                name = "spec_" + field["id"]
                value = form.data.get(name, form.instance.attribute_values.get(field["id"], ""))
                fields.append({"name": name, "label": field["label"], "value": value})
            form.attribute_groups.append({"owner": owner, "title": node.name, "fields": fields})
    for group in form.attribute_groups:
        group["active"] = group["owner"] in (selected, form.category_parents.get(selected))


def clean_product_attributes(form, category):
    fields = category.effective_fields
    product = form.instance
    product.custom_attributes = clean_rows(form, [field["label"] for field in fields])
    values = product.attribute_values.copy()
    for field in fields:
        key = field["id"]
        name = "spec_" + key
        if name not in form.data:
            continue
        value = form.data[name].strip()
        if len(value) > 500:
            raise forms.ValidationError("مقدار ویژگی حداکثر ۵۰۰ نویسه است.")
        if value:
            values[key] = value
        else:
            values.pop(key, None)
    product.attribute_values = values
