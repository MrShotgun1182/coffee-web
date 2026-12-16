from django.urls import path

from catalog import views as catalog_views

app_name = "catalog"

urlpatterns = [
    path("compare/<uuid:first>/<uuid:second>/", catalog_views.ProductComparisonView, name="compare"),
    path("categories/", catalog_views.CategoryDirectoryView, name="categories"),
    path("", catalog_views.ProductListView, name="product-list"),
    path("<uuid:product_id>/", catalog_views.ProductDetailView, name="product-detail"),
]
