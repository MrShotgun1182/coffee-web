from uuid import UUID

from django.db import connection
from django.db.models import Exists, OuterRef, Prefetch, Q

from catalog import models as catalog_models


def LockCategoryHierarchyRepository() -> None:
    """Serialize category writes until the caller's PostgreSQL transaction ends."""
    table = connection.ops.quote_name(catalog_models.CategoryModel._meta.db_table)
    with connection.cursor() as cursor:
        cursor.execute(f"LOCK TABLE {table} IN SHARE ROW EXCLUSIVE MODE")


def GetCategoryRepository(category_id: UUID) -> catalog_models.CategoryModel | None:
    """Return the category, or None if the row no longer exists."""
    return catalog_models.CategoryModel.objects.filter(pk=category_id).first()


def CategoryHasChildrenRepository(category_id: UUID) -> bool:
    """Return whether any category has this parent, regardless of activation."""
    return catalog_models.CategoryModel.objects.filter(parent_id=category_id).exists()


def SaveCategoryRepository(category: catalog_models.CategoryModel) -> None:
    """Insert or update a category inside the caller's locked transaction."""
    category.save()


def ListVisibleCategoriesRepository(parent_id: UUID | None = None) -> list[catalog_models.CategoryModel]:
    """Return visible siblings in display order. None selects root categories."""
    return list(
        catalog_models.CategoryModel.objects.filter(parent_id=parent_id, is_active=True)
        .filter(Q(parent__isnull=True) | Q(parent__is_active=True))
        .select_related("parent")
    )


def CategoryIsLeafRepository(category_id: UUID) -> bool:
    """Return False for missing categories and categories with any children."""
    children = catalog_models.CategoryModel.objects.filter(parent_id=OuterRef("pk"))
    return catalog_models.CategoryModel.objects.filter(pk=category_id).filter(~Exists(children)).exists()


def ListCategoryTreeRepository() -> list[catalog_models.CategoryModel]:
    products = catalog_models.ProductModel.objects.filter(category_id=OuterRef("pk"))
    descendants = catalog_models.ProductModel.objects.filter(
        category__parent_id=OuterRef("pk"), category__is_active=True,
    )
    visible = catalog_models.CategoryModel.objects.filter(is_active=True).filter(
        Exists(products) | Exists(descendants)
    )
    return list(visible.filter(parent=None).prefetch_related(
        Prefetch("children", queryset=visible, to_attr="visible_children")
    ))
