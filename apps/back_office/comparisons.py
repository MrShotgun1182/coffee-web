from uuid import UUID, uuid4

from django.core.exceptions import ValidationError
from django.db.models import Case, Q, When
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from catalog.models import ProductComparisonSuggestion, ProductModel
from catalog.services.comparisons import eligible_targets
from catalog.templatetags.catalog_display import persian_unit

from .staff import active_staff_required


@never_cache
@active_staff_required
@require_safe
def comparison_candidates(request):
    params = request.GET
    term = params.get("q", "").strip()
    try:
        page = int(params.get("page", 1))
        category = UUID(params["category"]) if params.get("category") else None
        source = UUID(params["source"]) if params.get("source") else None
        if not 1 <= page <= 100000 or not 1 <= len(term) <= 150:
            raise ValueError
    except ValueError:
        return JsonResponse({"error": "جست‌وجوی نامعتبر"}, status=400)
    start = (page - 1) * 20
    matches = list(eligible_targets().exclude(pk=source).filter(
        Q(name__icontains=term) | Q(sku__icontains=term)
    ).select_related("category__parent").order_by(
        Case(When(sku__iexact=term, then=0), default=1),
        Case(When(category_id=category, then=0), default=1), "name", "pk"
    )[start:start + 21])
    items = []
    for product in matches[:20]:
        node = product.category
        path = f"{node.parent.name} / {node.name}" if node.parent_id else node.name
        items.append({
            "id": product.pk, "category": node.pk,
            "label": " · ".join(filter(None, [product.name, product.sku, product.brand, path, persian_unit(product)])),
        })
    return JsonResponse({"items": items, "more": len(matches) > 20})


def validate_choice(form):
    """Run inside the catalog lock, before any file or product write."""
    data = form.data
    source = form.instance
    form.choice = None
    keys = ("choice", "revision", "target_id", "target_sku")
    if hasattr(data, "getlist") and any(len(data.getlist(k)) > 1 for k in keys):
        raise ValidationError("فقط یک پیشنهاد مجاز است.")
    action = data.get("choice", "keep")
    key = data.get("target_id", "")
    sku = data.get("target_sku", "").strip()
    if action == "keep" and not key and not sku:
        return
    current = ProductComparisonSuggestion.objects.filter(source_id=source.pk).first()
    if data.get("revision") != (str(current.revision) if current else "empty"):
        raise ValidationError("پیشنهاد تغییر کرده است. انتخاب فعلی را بررسی و دوباره اقدام کنید.")
    if action == "clear" and not key and not sku:
        form.choice = ("clear", None)
        return
    if action != "set" or bool(key) == bool(sku) or len(sku) > 80:
        raise ValidationError("برای تغییر پیشنهاد یک محصول انتخاب کنید.")
    try:
        target_id = UUID(key) if key else ProductModel.objects.get(sku=sku).pk
    except (ValueError, ProductModel.DoesNotExist):
        raise ValidationError("محصول پیشنهادی معتبر نیست.")
    if source.pk == target_id:
        raise ValidationError("مقایسه محصول با خودش مجاز نیست.")
    if current and current.target_id == target_id:
        return
    list(ProductModel.objects.select_for_update().filter(
        pk__in=[source.pk, target_id]
    ).order_by("pk").values_list("pk", flat=True))
    if not eligible_targets().filter(pk=target_id).exists():
        raise ValidationError("محصول پیشنهادی پنهان، حذف یا ناموجود شده است.")
    form.choice = ("set", target_id)


def save_choice(form):
    if not form.choice:
        return
    action, target = form.choice
    if action == "clear":
        ProductComparisonSuggestion.objects.filter(source=form.instance).delete()
    else:
        ProductComparisonSuggestion.objects.update_or_create(
            source=form.instance, defaults={"target_id": target, "revision": uuid4()},
        )
