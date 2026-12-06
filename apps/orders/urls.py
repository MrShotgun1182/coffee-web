from django.urls import path

from orders import views

app_name = "orders"

urlpatterns = [
    path("checkout/", views.CheckoutView, name="checkout"),
    path("<uuid:order_id>/", views.OrderConfirmationView, name="confirmation"),
]
