from django import forms
from django.contrib.auth.forms import AuthenticationForm, UsernameField


class RegistrationForm(forms.Form):
    mobile = forms.CharField(label="Mobile number", max_length=32, widget=forms.TextInput(
        attrs={"autocomplete": "tel", "inputmode": "tel"},
    ))
    password = forms.CharField(strip=False, max_length=4096, widget=forms.PasswordInput(
        attrs={"autocomplete": "new-password"},
    ))


class LoginForm(AuthenticationForm):
    username = UsernameField(label="Mobile number", widget=forms.TextInput(
        attrs={"autofocus": True, "autocomplete": "tel", "inputmode": "tel"},
    ))
    error_messages = {
        "invalid_login": "The mobile number or password is incorrect.",
        "inactive": "The mobile number or password is incorrect.",
    }


class ProfileForm(forms.Form):
    full_name = forms.CharField(label="Full name", max_length=150, required=False, widget=forms.TextInput(
        attrs={"autocomplete": "name"},
    ))
