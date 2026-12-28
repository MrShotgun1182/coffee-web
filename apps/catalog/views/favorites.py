from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.db import DatabaseError, transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from catalog.models import Favorite, ProductModel
from catalog.repositories.product_repository import PUBLIC_CATEGORY


@require_POST
def change_favorite(request, product_id, *, save):
    target = request.POST.get("next", "")
    if not target.startswith("/") or not url_has_allowed_host_and_scheme(target, allowed_hosts=set()):
        target = reverse("catalog:product-list")
    if not request.user.is_authenticated:
        return redirect_to_login(target, reverse("accounts:login"))

    try:
        with transaction.atomic():
            if save:
                product = get_object_or_404(ProductModel.objects.filter(PUBLIC_CATEGORY), pk=product_id)
                Favorite.objects.get_or_create(owner=request.user, product=product)
            else:
                Favorite.objects.filter(owner=request.user, product_id=product_id).delete()
    except DatabaseError:
        if request.headers.get("Accept") == "application/json":
            return JsonResponse({"error": "تغییر علاقه‌مندی‌ها انجام نشد."}, status=503)
        messages.error(request, "تغییر علاقه‌مندی‌ها انجام نشد. دوباره تلاش کنید.")
    if request.headers.get("Accept") == "application/json":
        action = "catalog:favorite-remove" if save else "catalog:favorite-save"
        return JsonResponse({"saved": save, "action": reverse(action, args=[product_id])})
    return redirect(target)
