from uuid import UUID

from django.db.models import Prefetch, Q, QuerySet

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


def ListPublicProductsRepository(
    category_name: str = "", *, category_id: UUID | None = None, query: str = "",
) -> list[catalog_models.ProductModel]:
    products = _public_products_with_images()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(category__name__icontains=query)
            | Q(category__parent__name__icontains=query)
        )
    if category_id:
        products = products.filter(Q(category_id=category_id) | Q(category__parent_id=category_id))
    elif category_name:
        products = products.filter(
            Q(category__name__iexact=category_name) | Q(category__parent__name__iexact=category_name)
        )
    return list(products)


def ListHomepageProductsRepository() -> list[catalog_models.ProductModel]:
    return list(_public_products_with_images().filter(is_active=True, is_orderable=True)[:4])


def _public_products_with_images() -> QuerySet[catalog_models.ProductModel]:
    return (
        catalog_models.ProductModel.objects.filter(PUBLIC_CATEGORY)
        .select_related("category")
        .prefetch_related(Prefetch(
            "images",
            queryset=catalog_models.ProductImageModel.objects.filter(is_primary=True),
            to_attr="primary_images",
        ))
    )


def GetPublicProductRepository(product_id: UUID) -> catalog_models.ProductModel | None:
    """Return a product and its ordered gallery, or None for a missing or hidden product."""
    return (
        catalog_models.ProductModel.objects.filter(PUBLIC_CATEGORY, pk=product_id)
        .select_related("category__parent").prefetch_related(Prefetch("images", to_attr="gallery")).first()
    )


PUBLIC_CATEGORY = Q(category__is_active=True) & (
    Q(category__parent__isnull=True) | Q(category__parent__is_active=True)
)


def GetOrderableProductRepository(
    product_id: UUID, *, for_update: bool = False,
) -> catalog_models.ProductModel | None:
    """Return a visible orderable product. Locking requires a transaction."""
    products = catalog_models.ProductModel.objects.filter(
        PUBLIC_CATEGORY, pk=product_id, is_active=True, is_orderable=True,
    )
    if for_update:
        products = products.select_for_update(of=("self",))
    return products.first()


def ListOriginProductsRepository(origin: catalog_models.OriginModel):
    return _public_products_with_images().filter(
        origins=origin, is_active=True, is_orderable=True,
    ).distinct()


def mark_favorites(user, products):
    """Mark already materialized product lists in one owner-scoped query."""
    saved = set()
    if user.is_authenticated:
        saved = set(catalog_models.Favorite.objects.filter(
            owner=user, product_id__in=[product.pk for product in products],
        ).values_list("product_id", flat=True))
    for product in products:
        product.is_favorite = product.pk in saved
    return products


def favorite_page(user, number):
    from django.core.paginator import Paginator

    products = _public_products_with_images().filter(favorites__owner=user).order_by(
        "-favorites__created_at", "-favorites__id",
    )
    return Paginator(products, 12).get_page(number)


def homepage_offer_candidates():
    from catalog.models import ProductOffer

    return list(_public_products_with_images().filter(
        is_active=True, is_orderable=True,
        pk__in=ProductOffer.objects.filter(paused=False).values("product_id"),
    ))
