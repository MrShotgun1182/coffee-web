from catalog.models import ProductModel
from catalog.repositories.product_repository import PUBLIC_CATEGORY


def eligible_targets():
    return ProductModel.objects.filter(PUBLIC_CATEGORY, is_active=True, is_orderable=True)


def recommended_for(product):
    return eligible_targets().filter(recommended_by__source=product).first()
