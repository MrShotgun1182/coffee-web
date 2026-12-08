from django.urls import path

from orders import views

app_name = "orders"

urlpatterns = [
    path("checkout/", views.CheckoutView, name="checkout"),
    path("receipts/<uuid:receipt_id>/image/", views.ReceiptImageView, name="receipt_image"),
    path("<uuid:order_id>/", views.OrderConfirmationView, name="confirmation"),
]
