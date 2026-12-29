from django.urls import path

from .comparisons import comparison_candidates
from .order_views import CoordinateOrderView, OrderDetailView, OrderOperationView, OrdersView, PaymentsView, ReviewReceiptView
from .category_views import CategoriesView, CategoryFormView
from . import offer_views
from .shopping import ShoppingView
from .product_views import ProductFormView, ProductsView
from .views import AccountsView, DashboardView, FeedbackView, SettingsView, SuggestionsView

app_name = "back_office"

urlpatterns = [
    path("products/comparison-candidates/", comparison_candidates, name="comparison_candidates"),
    path("shopping/", ShoppingView, name="shopping"),
    path("offers/", offer_views.offers, name="offers"),
    path("offers/<int:pk>/", offer_views.offers, name="offer_edit"),
    path("offers/<int:pk>/copy/", offer_views.offers, {"copying": True}, name="offer_copy"),
    path("offers/<int:pk>/report/", offer_views.report, name="offer_report"),
    path("settings/", SettingsView, name="settings"),
    path("accounts/", AccountsView, name="accounts"),
    path("feedback/", FeedbackView, name="feedback"),
    path("suggestions/", SuggestionsView, name="suggestions"),
    path("categories/", CategoriesView, name="categories"),
    path("categories/new/", CategoryFormView, name="category_create"),
    path("categories/<uuid:category_id>/edit/", CategoryFormView, name="category_edit"),
    path("", DashboardView, name="dashboard"),
    path("orders/", OrdersView, name="orders"),
    path("orders/<uuid:order_id>/", OrderDetailView, name="order_detail"),
    path("orders/<uuid:order_id>/operations/<slug:operation>/", OrderOperationView, name="order_operation"),
    path("orders/<uuid:order_id>/coordinate/", CoordinateOrderView, name="coordinate_order"),
    path("orders/<uuid:order_id>/receipts/<uuid:receipt_id>/review/", ReviewReceiptView, name="review_receipt"),
    path("payments/", PaymentsView, name="payments"),
    path("products/", ProductsView, name="products"),
    path("products/new/", ProductFormView, name="product_create"),
    path("products/<uuid:product_id>/edit/", ProductFormView, name="product_edit"),
]
