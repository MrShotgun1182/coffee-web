import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UsernameField


from accounts.models import normalize_mobile_number


class RegistrationForm(forms.Form):
    mobile = forms.CharField(label="شماره موبایل", max_length=32, widget=forms.TextInput(
        attrs={"autocomplete": "tel", "inputmode": "tel", "dir": "ltr", "placeholder": "09123456789"},
    ))
    password = forms.CharField(label="رمز عبور", strip=False, max_length=4096, widget=forms.PasswordInput(
        attrs={"autocomplete": "new-password"},
    ))


class LoginForm(AuthenticationForm):
    username = UsernameField(label="شماره موبایل", widget=forms.TextInput(
        attrs={"autocomplete": "tel", "inputmode": "tel", "dir": "ltr", "placeholder": "09123456789"},
    ))
    password = forms.CharField(label="رمز عبور", strip=False, widget=forms.PasswordInput(
        attrs={"autocomplete": "current-password"},
    ))
    error_messages = {
        "invalid_login": "شماره موبایل یا رمز عبور اشتباه است.",
        "inactive": "شماره موبایل یا رمز عبور اشتباه است.",
    }


class ProfileForm(forms.Form):
    full_name = forms.CharField(label="نام و نام خانوادگی", max_length=150, required=False, widget=forms.TextInput(
        attrs={"autocomplete": "name"},
    ))


class CafeProfileForm(ProfileForm):
    cafe_name = forms.CharField(label="نام کافه", max_length=150, required=False, widget=forms.TextInput(
        attrs={"autocomplete": "organization"},
    ))
    cafe_landline = forms.CharField(label="تلفن ثابت کافه", max_length=32, required=False, widget=forms.TextInput(
        attrs={"type": "tel", "dir": "ltr", "autocomplete": "section-cafe tel"},
    ))
    cafe_mobile = forms.CharField(label="موبایل کافه", max_length=32, required=False, widget=forms.TextInput(
        attrs={"type": "tel", "dir": "ltr", "autocomplete": "section-cafe-mobile tel"},
    ))

    @staticmethod
    def normalize_phone(value):
        digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
        number = re.sub(r"[\s()-]", "", value.translate(digits))
        if number.startswith("0098"):
            number = "+98" + number[4:]
        return number

    def clean_cafe_landline(self):
        if not self.cleaned_data["cafe_landline"]:
            return ""
        number = self.normalize_phone(self.cleaned_data["cafe_landline"])
        if number.startswith("0"):
            number = "+98" + number[1:]
        if not re.fullmatch(r"\+98[1-8][0-9]{9}", number):
            raise forms.ValidationError("شمارهٔ ثابت ایران را همراه با کد شهر وارد کنید.")
        return number

    def clean_cafe_mobile(self):
        if not self.cleaned_data["cafe_mobile"]:
            return ""
        try:
            return normalize_mobile_number(self.normalize_phone(self.cleaned_data["cafe_mobile"]))
        except forms.ValidationError as error:
            raise forms.ValidationError("شمارهٔ موبایل معتبر ایران را وارد کنید.") from error


class ProductSuggestionForm(forms.Form):
    text = forms.CharField(
        label="چه محصولی به فروشگاه اضافه کنیم؟",
        max_length=1000,
        widget=forms.Textarea(attrs={
            "rows": 4,
            "placeholder": "مثلاً شیر جو دوسر مخصوص باریستا، بستهٔ یک لیتری",
        }),
        error_messages={
            "required": "لطفاً نام محصول پیشنهادی را بنویسید.",
            "max_length": "پیشنهادتان را در حداکثر ۱۰۰۰ نویسه بنویسید.",
        },
    )


class PurchaseFeedbackForm(forms.Form):
    text = forms.CharField(
        label="دربارهٔ این خرید پیشنهاد یا انتقادی دارید؟",
        max_length=1000,
        widget=forms.Textarea(attrs={"rows": 3, "placeholder": "از کیفیت محصولات، بسته‌بندی یا تحویل سفارش بنویسید…"}),
        error_messages={
            "required": "لطفاً نظرتان را بنویسید.",
            "max_length": "نظرتان را در حداکثر ۱۰۰۰ نویسه بنویسید.",
        },
    )
