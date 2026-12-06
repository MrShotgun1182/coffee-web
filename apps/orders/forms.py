from django import forms


class CheckoutForm(forms.Form):
    review = forms.CharField(widget=forms.HiddenInput, max_length=100000)
    address = forms.CharField(
        label="نشانی تحویل",
        max_length=1000,
        widget=forms.Textarea(attrs={
            "rows": 3,
            "autocomplete": "street-address",
            "class": "w-full rounded-lg border border-slate-400 px-3 py-2",
        }),
        error_messages={
            "required": "نشانی تحویل را وارد کنید.",
            "max_length": "نشانی باید حداکثر ۱۰۰۰ نویسه باشد.",
        },
    )
    slot = forms.UUIDField(
        label="بازهٔ تحویل",
        widget=forms.Select(attrs={"class": "w-full rounded-lg border border-slate-400 px-3 py-2"}),
        error_messages={"required": "یک بازهٔ تحویل انتخاب کنید.", "invalid": "بازهٔ تحویل معتبر نیست."},
    )
