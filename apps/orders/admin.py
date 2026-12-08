from django import forms
from django.contrib import admin

from orders import models as order_models
from orders.models.delivery_models import WEEKDAYS


class DeliveryPolicyForm(forms.ModelForm):
    service_weekdays = forms.TypedMultipleChoiceField(choices=WEEKDAYS, coerce=int, required=False)

    class Meta:
        model = order_models.DeliveryPolicyModel
        fields = ("service_weekdays", "coverage_notice")


@admin.register(order_models.DeliveryPolicyModel)
class DeliveryPolicyAdmin(admin.ModelAdmin):
    form = DeliveryPolicyForm

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not order_models.DeliveryPolicyModel.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(order_models.DeliverySlotModel)
class DeliverySlotAdmin(admin.ModelAdmin):
    list_display = ("label", "start_time", "end_time", "sort_order", "is_active")


admin.site.register(order_models.DeliveryClosureModel)


@admin.register(order_models.BankTransferSettingsModel)
class BankTransferSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return super().has_add_permission(request) and not order_models.BankTransferSettingsModel.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
