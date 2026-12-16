from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import UUID, uuid4

from django.core.exceptions import ValidationError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from accounts import models as accounts_models
from catalog import actions as catalog_actions
from catalog import models as catalog_models
from catalog import repositories as catalog_repositories


def create_category(
    name: str,
    parent: catalog_models.CategoryModel | None = None,
    *,
    sort_order: int = 0,
    is_active: bool = True,
) -> catalog_models.CategoryModel:
    category = catalog_models.CategoryModel(
        name=name, parent=parent, sort_order=sort_order, is_active=is_active,
    )
    catalog_actions.SaveCategoryAction(category)
    return category


class CategoryTests(TestCase):
    def test_create_root_and_child(self) -> None:
        root = create_category("Coffee")
        child = create_category("Beans", root, sort_order=3, is_active=False)
        child.refresh_from_db()
        self.assertIsInstance(root.pk, UUID)
        self.assertIsInstance(child.pk, UUID)
        self.assertEqual(child.parent_id, root.pk)
        self.assertEqual(child.sort_order, 3)
        self.assertFalse(child.is_active)
        self.assertIsNotNone(child.created_at)
        self.assertIsNotNone(child.updated_at)

    def test_reject_third_level_or_cycle_and_allow_move_between_roots(self) -> None:
        root = create_category("Coffee")
        other = create_category("Tea")
        child = create_category("Beans", root)
        with self.assertRaisesMessage(ValidationError, "Choose a root category"):
            create_category("Third level", child)
        root.parent = child
        with self.assertRaises(ValidationError):
            catalog_actions.SaveCategoryAction(root)
        root.parent = other
        with self.assertRaisesMessage(ValidationError, "A category with children must remain a root"):
            catalog_actions.SaveCategoryAction(root)
        root.refresh_from_db()
        self.assertIsNone(root.parent_id)
        child.parent = other
        catalog_actions.SaveCategoryAction(child)
        child.refresh_from_db()
        self.assertEqual(child.parent_id, other.pk)

    def test_reject_self_parenting_in_action_and_database(self) -> None:
        category = create_category("Coffee")
        category.parent_id = category.pk
        with self.assertRaisesMessage(ValidationError, "A category cannot be its own parent"):
            catalog_actions.SaveCategoryAction(category)
        with self.assertRaises(IntegrityError), transaction.atomic():
            catalog_models.CategoryModel.objects.filter(pk=category.pk).update(parent_id=category.pk)

    def test_visibility_preserves_child_state_and_orders_visible_siblings(self) -> None:
        catalog_models.CategoryModel.objects.update(is_active=False)
        root = create_category("Coffee", sort_order=10)
        other = create_category("Tea", sort_order=-1)
        later = create_category("Beans", root, sort_order=5)
        earlier = create_category("Ground coffee", root, sort_order=0)
        inactive = create_category("Decaf", root, sort_order=0, is_active=False)
        self.assertEqual(catalog_repositories.ListVisibleCategoriesRepository(), [other, root])
        self.assertEqual(catalog_repositories.ListVisibleCategoriesRepository(root.pk), [earlier, later])
        root.is_active = False
        catalog_actions.SaveCategoryAction(root)
        self.assertEqual(catalog_repositories.ListVisibleCategoriesRepository(), [other])
        self.assertEqual(catalog_repositories.ListVisibleCategoriesRepository(root.pk), [])
        later.refresh_from_db()
        inactive.refresh_from_db()
        self.assertTrue(later.is_active)
        self.assertFalse(inactive.is_active)
        root.is_active = True
        catalog_actions.SaveCategoryAction(root)
        self.assertEqual(catalog_repositories.ListVisibleCategoriesRepository(root.pk), [earlier, later])

    def test_ordering_of_equal_siblings_has_stable_tie_breaker(self) -> None:
        root = create_category("Coffee")
        first = create_category("Beans", root)
        second = create_category("Beans", root)
        expected = sorted((first, second), key=lambda category: category.pk)
        self.assertEqual(catalog_repositories.ListVisibleCategoriesRepository(root.pk), expected)

    def test_leaf_eligibility_counts_inactive_children(self) -> None:
        root = create_category("Coffee")
        empty_root = create_category("Tea")
        child = create_category("Beans", root, is_active=False)
        self.assertFalse(catalog_repositories.CategoryIsLeafRepository(root.pk))
        self.assertTrue(catalog_repositories.CategoryIsLeafRepository(empty_root.pk))
        self.assertTrue(catalog_repositories.CategoryIsLeafRepository(child.pk))
        self.assertFalse(catalog_repositories.CategoryIsLeafRepository(uuid4()))


class CategoryAdminTests(TestCase):
    def setUp(self) -> None:
        self.initial_count = catalog_models.CategoryModel.objects.count()
        self.admin = accounts_models.UserModel.objects.create_superuser("09123456789", "Sample-pass-24!")
        self.add_url = reverse("admin:catalog_categorymodel_add")

    def test_admin_can_create_and_update_categories(self) -> None:
        self.client.force_login(self.admin)
        response = self.client.post(self.add_url, {"name": "Coffee", "sort_order": 5, "is_active": "on"})
        self.assertEqual(response.status_code, 302)
        root = catalog_models.CategoryModel.objects.get(name="Coffee")
        response = self.client.post(self.add_url, {
            "name": "Beans", "parent": root.pk, "sort_order": 1, "is_active": "on",
        })
        self.assertEqual(response.status_code, 302)
        child = catalog_models.CategoryModel.objects.get(name="Beans")
        edit_url = reverse("admin:catalog_categorymodel_change", args=[child.pk])
        response = self.client.post(edit_url, {"name": "Roasted beans", "parent": root.pk, "sort_order": 7})
        self.assertEqual(response.status_code, 302)
        child.refresh_from_db()
        self.assertEqual(child.name, "Roasted beans")
        self.assertEqual(child.sort_order, 7)
        self.assertFalse(child.is_active)

    def test_invalid_admin_parent_displays_error_without_saving(self) -> None:
        self.client.force_login(self.admin)
        root = create_category("Coffee")
        child = create_category("Beans", root)
        response = self.client.post(self.add_url, {
            "name": "Third level", "parent": child.pk, "sort_order": 0, "is_active": "on",
        })
        self.assertContains(response, "Choose a root category as the parent.")
        self.assertEqual(catalog_models.CategoryModel.objects.count(), self.initial_count + 2)

    def test_customer_cannot_create_categories(self) -> None:
        customer = accounts_models.UserModel.objects.create_user("09351234567", "Sample-pass-24!")
        self.client.force_login(customer)
        response = self.client.post(self.add_url, {"name": "Coffee", "sort_order": 0})
        self.assertRedirects(response, f"{reverse('admin:login')}?next={self.add_url}")
        self.assertEqual(catalog_models.CategoryModel.objects.count(), self.initial_count)


class ConcurrentCategoryTests(TransactionTestCase):
    def test_conflicting_moves_cannot_create_a_third_level(self) -> None:
        first, second, third = [create_category(name) for name in ("Coffee", "Tea", "Equipment")]
        start = Barrier(2)

        def move(pair: tuple[UUID, UUID]) -> bool:
            close_old_connections()
            try:
                category = catalog_models.CategoryModel.objects.get(pk=pair[0])
                category.parent_id = pair[1]
                start.wait(timeout=10)
                catalog_actions.SaveCategoryAction(category)
                return True
            except ValidationError:
                return False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(move, ((first.pk, second.pk), (second.pk, third.pk))))
        self.assertCountEqual(outcomes, [True, False])
        self.assertFalse(catalog_models.CategoryModel.objects.filter(parent__parent__isnull=False).exists())
