from decimal import Decimal

from django import forms


class CartQuantityForm(forms.Form):
    quantity = forms.DecimalField(
        min_value=Decimal("0.001"), max_digits=18, decimal_places=3,
        error_messages={
            "required": "مقدار را وارد کنید.",
            "invalid": "مقدار معتبری وارد کنید.",
            "min_value": "مقدار باید بیشتر از صفر باشد.",
        },
    )


class ConfirmCartPriceForm(forms.Form):
    price_toman = forms.DecimalField(min_value=Decimal(0), max_digits=18, decimal_places=0)
