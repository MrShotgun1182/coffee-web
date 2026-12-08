from django import forms
from PIL import Image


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


class ReceiptUploadForm(forms.Form):
    image = forms.FileField(
        label="تصویر رسید",
        widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp", "aria-describedby": "receipt-help"}),
        error_messages={
            "required": "تصویر رسید را انتخاب کنید.",
            "empty": "فایل رسید خالی است.",
        },
    )

    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > 5_000_000:
            raise forms.ValidationError("حجم تصویر رسید باید حداکثر ۵ مگابایت باشد.")
        formats = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}
        try:
            with Image.open(image.file, formats=list(formats)) as decoded:
                self.extension = formats[decoded.format]
                decoded.verify()
            image.seek(0)
            with Image.open(image.file, formats=list(formats)) as decoded:
                decoded.load()
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
            raise forms.ValidationError("یک تصویر سالم در قالب JPG، PNG یا WebP انتخاب کنید.") from error
        image.seek(0)
        return image
