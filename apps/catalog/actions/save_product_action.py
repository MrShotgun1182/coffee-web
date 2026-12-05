from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction

from catalog import models as catalog_models
from catalog import repositories as catalog_repositories


def ValidateProductCategoryAction(category_id: UUID) -> None:
    """Validate an assignment while the caller holds the category hierarchy lock."""
    if not catalog_repositories.CategoryIsLeafRepository(category_id):
        raise ValidationError("Choose a category without children.", code="category_not_leaf")


@transaction.atomic
def SaveProductAction(product: catalog_models.ProductModel) -> None:
    catalog_repositories.LockCategoryHierarchyRepository()
    ValidateProductCategoryAction(product.category_id)
    product.clean()
    catalog_repositories.SaveProductRepository(product)
