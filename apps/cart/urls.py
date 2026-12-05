from django.urls import path

from cart import views as cart_views

app_name = "cart"

urlpatterns = [
    path("", cart_views.CartView, name="detail"),
    path("add/<uuid:product_id>/", cart_views.AddCartLineView, name="add"),
    path("lines/<uuid:line_id>/update/", cart_views.UpdateCartLineView, name="update"),
    path("lines/<uuid:line_id>/confirm-price/", cart_views.ConfirmCartLinePriceView, name="confirm-price"),
    path("lines/<uuid:line_id>/remove/", cart_views.RemoveCartLineView, name="remove"),
]
