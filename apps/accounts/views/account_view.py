from typing import cast
from uuid import UUID

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import override
from django.views.csrf import csrf_failure
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from django.views.decorators.http import require_http_methods

from .dashboard import dashboard_context, submit_feedback
from accounts import actions as accounts_actions
from accounts import models as accounts_models
from accounts.forms import CafeProfileForm, LoginForm, ProductSuggestionForm, ProfileForm, RegistrationForm


@require_http_methods(["GET", "HEAD", "POST"])
def RegisterView(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    with override("fa"):
        form = RegistrationForm(request.POST if request.method == "POST" else None, label_suffix="")
        if form.is_valid():
            try:
                user = accounts_actions.RegisterCustomerAction(
                    form.cleaned_data["mobile"], form.cleaned_data["password"],
                    referral_code=request.GET.get("ref", ""),
                )
            except ValidationError as error:
                form.add_error(None, error)
            else:
                login(request, user)
                return redirect("accounts:profile")
        return render(request, "accounts/form.html", {
            "form": form, "title": "ساخت حساب", "submit": "ساخت حساب", "registering": True,
        })


def _login_destination(request: HttpRequest, target: str) -> str:
    if target.startswith("/") and url_has_allowed_host_and_scheme(
        target, allowed_hosts=set(), require_https=request.is_secure(),
    ):
        return target
    return ""


@never_cache
def LoginCsrfFailure(request: HttpRequest, reason: str = "") -> HttpResponse:
    if (
        request.method != "POST"
        or not request.resolver_match
        or request.resolver_match.view_name != "accounts:login"
        or reason != "CSRF token from POST incorrect."
    ):
        return csrf_failure(request, reason=reason)

    # Discard the rejected POST entirely. Only trust a validated local GET destination.
    target = _login_destination(request, request.GET.get("next", ""))
    with override("fa"):
        return render(request, "accounts/form.html", {
            "title": "ورود به حساب", "submit": "ورود", "return_to": target,
            "stale_login": True,
            "continue_url": (target or reverse("accounts:profile")) if request.user.is_authenticated else "",
            "form": LoginForm(request, label_suffix=""),
        }, status=403)


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def LoginView(request: HttpRequest) -> HttpResponse:
    return_to = _login_destination(request, request.POST.get("next", request.GET.get("next", "")))
    if request.user.is_authenticated:
        return redirect(return_to or "accounts:profile")
    with override("fa"):
        form = LoginForm(request, data=request.POST if request.method == "POST" else None, label_suffix="")
        if form.is_valid():
            login(request, form.get_user())
            return redirect(return_to or "accounts:profile")
        return render(request, "accounts/form.html", {
            "form": form, "title": "ورود به حساب", "submit": "ورود", "return_to": return_to,
        })


@require_POST
def LogoutView(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect("accounts:login")


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def ProfileView(request: HttpRequest) -> HttpResponse:
    user = cast(accounts_models.UserModel, request.user)
    if request.method == "POST" and request.POST.get("action") == "purchase_feedback":
        try:
            order_id = UUID(request.POST.get("order_id", ""))
        except ValueError as error:
            raise Http404 from error
        return submit_feedback(request, order_id)

    if request.method in ("GET", "HEAD") and request.GET.get("tab") == "favorites":
        from catalog.repositories.product_repository import favorite_page
        from catalog.services.product_cards import card_context
        from catalog.services.storefront_offers import mark_offers

        page = favorite_page(user, request.GET.get("page"))
        mark_offers(user, page.object_list)

        return render(request, "accounts/favorites.html", {
            "favorites": True,
            "page": page,
            **card_context(request, page.object_list),
        })

    if request.GET.get("tab") == "suggestions":
        suggestion = ProductSuggestionForm(request.POST if request.method == "POST" else None)
        if suggestion.is_valid():
            accounts_models.ProductSuggestionModel.objects.create(customer=user, text=suggestion.cleaned_data["text"])
            messages.success(request, "ممنون! پیشنهاد شما برای تیم فروشگاه ارسال شد.")
            return redirect(f'{reverse("accounts:profile")}?tab=suggestions')
        return render(request, "accounts/profile.html", {"suggestion": suggestion})

    if request.method == "POST" and request.GET.get("tab") == "league":
        from loyalty.member_details import update_membership

        try:
            update_membership(user, request.POST)
        except ValidationError:
            messages.error(request, "درخواست ثبت نشد. شرایط عضویت و فصل را دوباره بررسی کنید.")
        return redirect(f'{reverse("accounts:profile")}?tab=league')
    if request.method in ("GET", "HEAD") and request.GET.get("tab") == "league":
        from loyalty.dashboard import league_context

        return render(request, "loyalty/results.html", league_context(user, request.GET))
    cafe = getattr(user, "cafe_profile", None)
    if request.method == "POST" and request.POST.get("action") == "skip_cafe":
        accounts_models.CafeProfileModel.objects.filter(user=user, invitation_pending=True).update(
            invitation_pending=False,
        )
        return redirect("accounts:profile")

    data = request.POST if request.method == "POST" else None
    if data is not None and not any(field in data for field in ("cafe_name", "cafe_landline", "cafe_mobile")):
        # Keep older name-only submissions compatible with saved café details.
        form = ProfileForm(data)
    else:
        form = CafeProfileForm(data, initial={
            "full_name": user.full_name, "cafe_name": cafe.name if cafe else "",
            "cafe_landline": cafe.landline if cafe else "", "cafe_mobile": cafe.mobile if cafe else "",
        })
    if form.is_valid():
        accounts_actions.UpdateCafeProfileAction(user, form.cleaned_data)
        if isinstance(form, CafeProfileForm):
            return redirect(f'{reverse("accounts:profile")}?tab=account')
        return redirect("accounts:profile")

    invitation = False
    if request.method == "GET" and cafe and cafe.invitation_pending:
        shown = accounts_models.CafeProfileModel.objects.filter(pk=cafe.pk, invitation_pending=True).update(
            invitation_pending=False,
        )
        invitation = bool(shown and not cafe.is_complete)
    show_account = invitation or request.method == "POST" or request.GET.get("tab") == "account"
    return render(request, "accounts/profile.html", {
        **({} if show_account else dashboard_context(request)),
        "form": form, "show_account": show_account,
        "invitation": invitation, "profile_complete": bool(cafe and cafe.is_complete),
    })
