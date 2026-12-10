from uuid import UUID

from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from catalog import repositories as catalog_repositories
from cart.services.cart_amount_service import CalculateLineAmountService


CATEGORY_PRESENTATION = {
    "قهوه": ("دانه قهوه", "landing/storefront-beans.webp"),
    "دانه قهوه": ("دانه قهوه", "landing/storefront-beans.webp"),
    "مواد اولیه": ("مواد اولیه", "landing/storefront-ingredients.webp"),
    "اقلام مصرفی": ("ملزومات کافه", "landing/storefront-supplies.webp"),
    "ملزومات کافه": ("ملزومات کافه", "landing/storefront-supplies.webp"),
}


@require_safe
def StorefrontHomeView(request: HttpRequest) -> HttpResponse:
    return render(request, "home.html", {
        "products": catalog_repositories.ListHomepageProductsRepository(),
    })


@require_safe
def ProductListView(request: HttpRequest) -> HttpResponse:
    category_name = request.GET.get("category", "").strip()[:150]
    categories = []
    for category in catalog_repositories.ListVisibleCategoriesRepository():
        label, image = CATEGORY_PRESENTATION.get(category.name, (category.name, ""))
        categories.append({
            "name": category.name,
            "label": label,
            "image": image,
            "selected": category.name.casefold() == category_name.casefold(),
        })
    selected_label = next(
        (category["label"] for category in categories if category["selected"]), category_name,
    )
    products = catalog_repositories.ListPublicProductsRepository(category_name)
    products.sort(key=lambda product: not product.can_order)
    return render(request, "catalog/product_list.html", {
        "products": products,
        "category_name": category_name,
        "category_label": selected_label,
        "categories": categories,
    })


@require_safe
def ProductDetailView(request: HttpRequest, product_id: UUID) -> HttpResponse:
    product = catalog_repositories.GetPublicProductRepository(product_id)
    if product is None:
        raise Http404("Product not found.")
    product.gallery.sort(key=lambda image: (not image.is_primary, image.sort_order, str(image.pk)))
    return render(request, "catalog/product_detail.html", {
        "product": product,
        "initial_amount": CalculateLineAmountService(product.sale_price_toman, product.min_order_quantity),
    })
