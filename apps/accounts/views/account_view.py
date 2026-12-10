from typing import cast

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.views.decorators.http import require_http_methods

from accounts import actions as accounts_actions
from accounts import models as accounts_models
from accounts.forms import LoginForm, ProfileForm, RegistrationForm


@require_http_methods(["GET", "HEAD", "POST"])
def RegisterView(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            accounts_actions.RegisterCustomerAction(form.cleaned_data["mobile"], form.cleaned_data["password"])
        except ValidationError as error:
            form.add_error(None, error)
        else:
            return redirect("accounts:login")
    return render(request, "accounts/form.html", {"form": form, "title": "Create account", "submit": "Register"})


@require_http_methods(["GET", "HEAD", "POST"])
def LoginView(request: HttpRequest) -> HttpResponse:
    return_to = request.POST.get("next", request.GET.get("next", ""))
    if not return_to.startswith("/") or not url_has_allowed_host_and_scheme(
        return_to, allowed_hosts=set(), require_https=request.is_secure(),
    ):
        return_to = ""
    if request.user.is_authenticated:
        return redirect(return_to or "accounts:profile")
    form = LoginForm(request, data=request.POST if request.method == "POST" else None)
    if form.is_valid():
        login(request, form.get_user())
        return redirect(return_to or "accounts:profile")
    return render(request, "accounts/form.html", {
        "form": form, "title": "Sign in", "submit": "Sign in", "return_to": return_to,
    })


@require_POST
def LogoutView(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect("accounts:login")


@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def ProfileView(request: HttpRequest) -> HttpResponse:
    user = cast(accounts_models.UserModel, request.user)
    form = ProfileForm(
        request.POST if request.method == "POST" else None,
        initial={"full_name": user.full_name},
    )
    if form.is_valid():
        accounts_actions.UpdateProfileNameAction(user, form.cleaned_data["full_name"])
        return redirect("accounts:profile")
    show_account = request.method == "POST" or request.GET.get("tab") == "account"
    orders = None
    if not show_account:
        history = user.orders.order_by("-created_at", "-pk")
        orders = Paginator(history, 20).get_page(request.GET.get("page"))
    return render(request, "accounts/profile.html", {
        "form": form, "show_account": show_account, "orders": orders,
    })
