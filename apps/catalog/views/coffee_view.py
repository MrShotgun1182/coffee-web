from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from catalog.coffee_profiles import DRINKS, PROFILES


@require_safe
def CoffeeDetailView(request: HttpRequest, slug: str) -> HttpResponse:
    profile = PROFILES.get(slug)
    if profile is None:
        raise Http404
    return render(request, "coffee_detail.html", {
        "coffee": DRINKS[slug],
        "profile": profile,
        "related": [DRINKS[key] for key in profile.related],
    })
