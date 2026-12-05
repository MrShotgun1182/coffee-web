from uuid import UUID

from django.core.exceptions import ValidationError

from catalog import models as catalog_models


def ValidateCategoryParentService(
    category_id: UUID,
    parent: catalog_models.CategoryModel,
    has_children: bool,
) -> None:
    if category_id == parent.pk:
        raise ValidationError("A category cannot be its own parent.", code="self_parent")
    if parent.parent_id is not None:
        raise ValidationError("Choose a root category as the parent.", code="parent_not_root")
    if has_children:
        raise ValidationError("A category with children must remain a root.", code="category_has_children")
