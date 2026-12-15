from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.http import require_safe

from catalog.coffee_profiles import DRINKS, PROFILES
from catalog.quiz_copy import RESULT_COPY


def _quiz_drinks():
    return [
        {
            "slug": slug,
            "name": DRINKS[slug].fa,
            "photo": static(f"guide/{slug}.webp"),
            "caption": RESULT_COPY[slug][1],
            "url": reverse("coffee-detail", args=[slug]),
            "cold": profile.temperature == "سرد",
            "milk": profile.milk,
            "milkLevel": profile.milk_level,
            "ratings": [profile.sweetness, profile.bitterness, profile.body, profile.intensity],
            "flavor": "chocolate" if profile.chocolate else "caramel" if "caramel" in slug else "plain",
            "caffeine": profile.caffeine_mg,
        }
        for slug, profile in PROFILES.items()
    ]


@require_safe
def CoffeeQuizView(request: HttpRequest) -> HttpResponse:
    return render(request, "coffee_quiz.html", {"quiz_drinks": _quiz_drinks()})


@require_safe
def CoffeeDetailView(request: HttpRequest, slug: str) -> HttpResponse:
    profile = PROFILES.get(slug)
    if profile is None:
        raise Http404
    return render(request, "coffee_detail.html", {
        "coffee": DRINKS[slug],
        "quiz_drinks": _quiz_drinks(),
        "profile": profile,
        "result_copy": RESULT_COPY[slug][0],
        "related": [DRINKS[key] for key in profile.related],
    })
