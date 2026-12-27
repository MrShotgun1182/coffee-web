from catalog.views.favorites import change_favorite
from django.urls import path

from catalog import views as catalog_views

app_name = "catalog"

urlpatterns = [
    path("<uuid:product_id>/save/", change_favorite, {"save": True}, name="favorite-save"),
    path("<uuid:product_id>/remove/", change_favorite, {"save": False}, name="favorite-remove"),
    path("compare/<uuid:first>/<uuid:second>/", catalog_views.ProductComparisonView, name="compare"),
    path("categories/", catalog_views.CategoryDirectoryView, name="categories"),
    path("", catalog_views.ProductListView, name="product-list"),
    path("<uuid:product_id>/", catalog_views.ProductDetailView, name="product-detail"),
]
