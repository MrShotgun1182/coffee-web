from decimal import Decimal

from django import forms


class CartQuantityForm(forms.Form):
    quantity = forms.DecimalField(
        min_value=Decimal(1), max_digits=18, decimal_places=3,
        error_messages={
            "required": "مقدار را وارد کنید.",
            "invalid": "مقدار معتبری وارد کنید.",
            "min_value": "حداقل تعداد سفارش ۱ است.",
        },
    )

    def clean_quantity(self) -> Decimal:
        quantity = self.cleaned_data["quantity"]
        if quantity != quantity.to_integral_value():
            raise forms.ValidationError("تعداد سفارش باید عدد صحیح باشد.")
        return quantity


class ConfirmCartPriceForm(forms.Form):
    price_toman = forms.DecimalField(min_value=Decimal(0), max_digits=18, decimal_places=0)
