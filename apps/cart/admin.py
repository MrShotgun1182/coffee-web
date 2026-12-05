from django.contrib import admin
from django.http import HttpRequest

from cart import models as cart_models


@admin.register(cart_models.CartSettingsModel)
class CartSettingsAdmin(admin.ModelAdmin):
    fields = ("minimum_order_amount",)
    list_display = ("minimum_order_amount",)

    def has_add_permission(self, request: HttpRequest) -> bool:
        return super().has_add_permission(request) and not cart_models.CartSettingsModel.objects.exists()

    def has_delete_permission(
        self, request: HttpRequest, obj: cart_models.CartSettingsModel | None = None,
    ) -> bool:
        return False
