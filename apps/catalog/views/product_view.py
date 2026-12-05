from uuid import UUID

from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from catalog import repositories as catalog_repositories


@require_safe
def ProductListView(request: HttpRequest) -> HttpResponse:
    return render(request, "catalog/product_list.html", {
        "products": catalog_repositories.ListPublicProductsRepository(),
    })


@require_safe
def ProductDetailView(request: HttpRequest, product_id: UUID) -> HttpResponse:
    product = catalog_repositories.GetPublicProductRepository(product_id)
    if product is None:
        raise Http404("Product not found.")
    return render(request, "catalog/product_detail.html", {"product": product})
