from uuid import UUID

from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from catalog import repositories as catalog_repositories
from catalog.repositories.product_repository import homepage_offer_candidates, mark_favorites
from catalog.services.comparisons import recommended_for
from catalog.services.storefront_offers import mark_offers
from catalog.models import StorefrontSettings
from catalog.services.product_cards import card_context
from cart.services.cart_amount_service import CalculateLineAmountService


CATEGORY_PRESENTATION = {
    "قهوه": ("coffee", "landing/storefront-beans.webp"),
    "لبنیات": ("milk", "landing/categories/dairy.jpg"),
    "نوشیدنی و بار": ("martini", "landing/demo-catalog-syrup.webp"),
    "شیرینی و بیکری": ("croissant", "landing/categories/bakery.jpg"),
    "تازه‌بار": ("cherry", "landing/categories/fresh.jpg"),
    "مواد پروتئینی": ("beef", "landing/categories/protein.jpg"),
    "خشکبار و عطاری": ("nut", "landing/categories/nuts.jpg"),
    "مواد غذایی": ("cooking-pot", "landing/categories/food.jpg"),
    "ظروف و ملزومات": ("cup-soda", "landing/demo-catalog-cups.webp"),
    "نظافت و بهداشت": ("spray-can", "landing/categories/cleaning.jpg"),
}


def _roots():
    roots = catalog_repositories.ListCategoryTreeRepository()
    for root in roots:
        root.icon, root.cover = CATEGORY_PRESENTATION.get(
            root.name, ("layout-grid", "landing/storefront-hero.webp"),
        )
    return roots


@require_safe
def CategoryDirectoryView(request: HttpRequest) -> HttpResponse:
    return render(request, "catalog/directory.html", {"roots": _roots()})


@require_safe
def StorefrontHomeView(request: HttpRequest) -> HttpResponse:
    deals = []
    if settings.STOREFRONT_OFFERS:
        candidates = mark_offers(request.user, homepage_offer_candidates())
        deals = [p for p in candidates if getattr(p, "deal", None)][:4]
    featured = {p.pk for p in deals}
    products = [p for p in catalog_repositories.ListHomepageProductsRepository() if p.pk not in featured]
    mark_favorites(request.user, products + deals)
    return render(request, "home.html", {
        "rain_enabled": StorefrontSettings.rain_is_enabled(),
        "roots": _roots(),
        "products": mark_offers(request.user, products),
        "deals": deals,
        "quick_add": True,
        "cart_count": card_context(request, products + deals)["cart_count"],
    })


@never_cache
@require_safe
def ProductListView(request: HttpRequest) -> HttpResponse:
    if "compare" in request.GET:
        params = request.GET.copy()
        del params["compare"]
        return redirect(request.path + ("?" + params.urlencode() if params else ""))
    roots = _roots()
    key = request.GET.get("category_id", "")
    legacy = request.GET.get("category", "").strip()[:150]
    query = request.GET.get("q", "").strip()[:150]
    selected = None
    parent = None
    if legacy and not key:
        aliases = {"مواد اولیه": "نوشیدنی و بار", "اقلام مصرفی": "ظروف و ملزومات"}
        nodes = [node for root in roots for node in [root, *root.visible_children]]
        matches = [node for node in nodes if node.name.casefold() == legacy.casefold()]
        if not matches:
            matches = [root for root in roots if root.name == aliases.get(legacy)]
        if len(matches) == 1:
            key = str(matches[0].pk)
    if key:
        for root in roots:
            selected = next((node for node in [root, *root.visible_children] if str(node.pk) == key), None)
            if selected:
                parent = root
                break
        if not selected:
            raise Http404
    products = catalog_repositories.ListPublicProductsRepository(
        legacy, category_id=selected.pk if selected else None, query=query,
    )
    mark_favorites(request.user, products)
    mark_offers(request.user, products)
    discounted = settings.STOREFRONT_OFFERS and request.GET.get("discounted") == "1"
    if discounted:
        products = [p for p in products if getattr(p, "deal", None)]
    products.sort(key=lambda product: not product.can_order)
    return render(request, "catalog/product_list.html", {
        **card_context(request, products),
        "discounted": discounted,
        "roots": roots,
        "parent": parent,
        "selected": selected,
        "query": query,
        "category_name": selected.name if selected else legacy,
        "filters": roots,
    })


def _public_product(product_id: UUID):
    product = catalog_repositories.GetPublicProductRepository(product_id)
    if product is None:
        raise Http404("Product not found.")
    product.gallery.sort(key=lambda image: (not image.is_primary, image.sort_order, str(image.pk)))
    return product


@never_cache
@require_safe
def ProductComparisonView(request: HttpRequest, first: UUID, second: UUID) -> HttpResponse:
    if first == second:
        raise Http404
    products = [_public_product(first), _public_product(second)]
    if recommended_for(products[0]) != products[1]:
        if request.method == "GET":
            messages.info(request, "این مقایسه دیگر در دسترس نیست.")
        return redirect("catalog:product-detail", product_id=first)
    for product in products:
        product.primary_images = product.gallery
    mark_offers(request.user, products)
    mark_favorites(request.user, products)
    return render(request, "catalog/compare.html", card_context(request, products))


@never_cache
@require_safe
def ProductDetailView(request: HttpRequest, product_id: UUID) -> HttpResponse:
    product = _public_product(product_id)
    mark_favorites(request.user, [product])
    mark_offers(request.user, [product])
    return render(request, "catalog/product_detail.html", {
        "product": product,
        "recommended": recommended_for(product),
        "initial_amount": CalculateLineAmountService(product.sale_price_toman, product.storefront_minimum),
    })
