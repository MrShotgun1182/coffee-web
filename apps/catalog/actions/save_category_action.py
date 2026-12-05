from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction

from catalog import models as catalog_models
from catalog import repositories as catalog_repositories
from catalog import services as catalog_services


def ValidateCategoryParentAction(category_id: UUID, parent_id: UUID | None) -> None:
    """Validate a proposed relationship while the caller holds the hierarchy lock."""
    if parent_id is None:
        return
    parent = catalog_repositories.GetCategoryRepository(parent_id)
    if parent is None:
        raise ValidationError("The parent category no longer exists.", code="parent_missing")
    catalog_services.ValidateCategoryParentService(
        category_id, parent, catalog_repositories.CategoryHasChildrenRepository(category_id),
    )
    if catalog_repositories.CategoryHasProductsRepository(parent_id):
        raise ValidationError("Move this category's products before adding children.", code="parent_has_products")


@transaction.atomic
def SaveCategoryAction(category: catalog_models.CategoryModel) -> None:
    catalog_repositories.LockCategoryHierarchyRepository()
    ValidateCategoryParentAction(category.pk, category.parent_id)
    catalog_repositories.SaveCategoryRepository(category)
