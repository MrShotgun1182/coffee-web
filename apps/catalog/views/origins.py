from django.shortcuts import render
from django.templatetags.static import static

from catalog.models import OriginModel
from catalog.repositories.product_repository import ListOriginProductsRepository, mark_favorites
from catalog.services.product_cards import card_context
from catalog.services.storefront_offers import mark_offers


def coffee_origins(request):
    origins = {item.code: item for item in OriginModel.objects.filter(is_published=True)}
    selected = origins.get(request.GET.get("country")) or origins.get("ET") or next(iter(origins.values()), None)
    context = {"origins": origins.values(), "selected": selected}
    if selected:
        photo = selected.photo
        context["photo"] = (
            photo.url if photo and photo.storage.exists(photo.name)
            else static(f"origins/{selected.code}.webp")
        )
        products = list(ListOriginProductsRepository(selected))
        mark_favorites(request.user, products)
        mark_offers(request.user, products)
        context.update(card_context(request, products))
    return render(request, "origins.html", context)
