from uuid import UUID

from django.db.models import Prefetch, Q

from catalog import models as catalog_models


def CategoryHasProductsRepository(category_id: UUID) -> bool:
    return catalog_models.ProductModel.objects.filter(category_id=category_id).exists()


def SaveProductRepository(product: catalog_models.ProductModel) -> None:
    product.save()


def ClearOtherPrimaryImagesRepository(product_id: UUID, primary_id: UUID) -> None:
    """Demote the previous primary before updating an inline gallery."""
    catalog_models.ProductImageModel.objects.filter(product_id=product_id, is_primary=True).exclude(
        pk=primary_id,
    ).update(is_primary=False)


def ListPublicProductsRepository() -> list[catalog_models.ProductModel]:
    return list(
        catalog_models.ProductModel.objects.filter(PUBLIC_CATEGORY)
        .select_related("category")
        .prefetch_related(Prefetch("images", queryset=catalog_models.ProductImageModel.objects.filter(is_primary=True),
                                   to_attr="primary_images"))
    )


def GetPublicProductRepository(product_id: UUID) -> catalog_models.ProductModel | None:
    """Return a product and its ordered gallery, or None for a missing or hidden product."""
    return (
        catalog_models.ProductModel.objects.filter(PUBLIC_CATEGORY, pk=product_id)
        .select_related("category").prefetch_related(Prefetch("images", to_attr="gallery")).first()
    )


PUBLIC_CATEGORY = Q(category__is_active=True) & (
    Q(category__parent__isnull=True) | Q(category__parent__is_active=True)
)
