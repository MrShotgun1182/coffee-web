from django.shortcuts import render
from django.templatetags.static import static

from catalog.models import OriginModel
from catalog.repositories.product_repository import ListOriginProductsRepository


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
        context["products"] = ListOriginProductsRepository(selected)
    return render(request, "origins.html", context)
