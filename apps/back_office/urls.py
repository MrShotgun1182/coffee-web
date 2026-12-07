from django.urls import path

from .product_views import ProductFormView, ProductsView
from .views import DashboardView

app_name = "back_office"

urlpatterns = [
    path("", DashboardView, name="dashboard"),
    path("products/", ProductsView, name="products"),
    path("products/new/", ProductFormView, name="product_create"),
    path("products/<uuid:product_id>/edit/", ProductFormView, name="product_edit"),
]
