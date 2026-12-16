from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from back_office.product_forms import StaffProductForm
from catalog.models import CategoryModel, ProductModel


class StaffCategoriesTests(TestCase):
    def setUp(self):
        self.user = UserModel.objects.create_user("09121111111")
        self.user.is_staff = True
        self.user.save()
        self.client.force_login(self.user)
        self.index = reverse("back_office:categories")
        self.create = reverse("back_office:category_create")
        self.root = CategoryModel.objects.create(name="قهوه تست")
        self.data = {"name": "دانه", "sort_order": 2, "parent": self.root.pk, "is_active": "on"}

    def test_staff_only(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.index).status_code, 302)
        self.client.force_login(UserModel.objects.create_user("09122222222"))
        self.assertEqual(self.client.post(self.create, self.data).status_code, 403)

    def test_create_edit_and_filter(self):
        self.assertRedirects(self.client.post(self.create, self.data), self.index)
        child = self.root.children.get()
        response = self.client.get(reverse("back_office:product_create"), {"category": child.pk})
        self.assertEqual(response.context["form"]["category"].value(), str(child.pk))
        ProductModel.objects.create(name="عربیکا", sku="AR", category=child, unit="kg", sale_price_toman=500)
        response = self.client.get(reverse("back_office:products"), {"category": self.root.pk})
        self.assertContains(response, "عربیکا")
        edit = reverse("back_office:category_edit", args=[child.pk])
        self.assertEqual(self.client.post(edit, dict(self.data, parent="")).status_code, 200)
        self.assertRedirects(self.client.post(edit, dict(self.data, name="دانه قهوه", is_active="")), self.index)
        child.refresh_from_db()
        self.assertFalse(child.is_active)
        self.assertEqual(child.parent, self.root)
        self.assertContains(self.client.get(self.index), "دانه قهوه")

    def test_invalid_assignments(self):
        self.assertIn("category", StaffProductForm({"category": self.root.pk}).errors)
        child = CategoryModel.objects.create(parent=self.root, name="دانه")
        count = CategoryModel.objects.count()
        for parent in (child, self.root):
            response = self.client.post(self.create, dict(self.data, parent=parent.pk))
            self.assertTrue(response.context["form"].errors)
        self.assertEqual(CategoryModel.objects.count(), count)
