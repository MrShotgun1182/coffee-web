from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import ProductSuggestionModel, UserModel


class ProductSuggestionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = UserModel.objects.create_user("09121112233", full_name="سارا")
        cls.staff = UserModel.objects.create_user("09121112234")
        cls.staff.is_staff = True
        cls.staff.save(update_fields=["is_staff"])
        cls.form_url = reverse("accounts:profile") + "?tab=suggestions"
        cls.inbox = reverse("back_office:suggestions")

    def test_submit_once_and_render_safely_for_staff(self):
        self.client.force_login(self.customer)
        response = self.client.post(self.form_url, {"customer": self.staff.pk, "text": "  شیر <b>جو</b>  "}, follow=True)
        self.assertContains(response, "پیشنهاد شما برای تیم فروشگاه ارسال شد")
        self.client.get(self.form_url)
        suggestion = ProductSuggestionModel.objects.get()
        self.assertEqual(suggestion.customer, self.customer)
        self.assertEqual(suggestion.text, "شیر <b>جو</b>")
        self.client.force_login(self.staff)
        page = self.client.get(self.inbox)
        self.assertContains(page, "شیر &lt;b&gt;جو&lt;/b&gt;")
        self.assertContains(page, self.customer.full_name)
        self.assertContains(page, self.customer.mobile)

    def test_permissions_csrf_and_validation(self):
        self.assertEqual(self.client.post(self.form_url, {"text": "test"}).status_code, 302)
        self.assertEqual(self.client.get(self.inbox).status_code, 302)
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(self.inbox).status_code, 403)
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.customer)
        self.assertEqual(csrf.post(self.form_url, {"text": "test"}).status_code, 403)
        for text in ("   ", "a" * 1001):
            response = self.client.post(self.form_url, {"text": text})
            self.assertIn("text", response.context["suggestion"].errors)
        self.assertFalse(ProductSuggestionModel.objects.exists())

    def test_newest_first_and_pagination(self):
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(self.inbox), "هنوز پیشنهادی")
        for i in range(21):
            ProductSuggestionModel.objects.create(customer=self.customer, text=str(i))
        page = self.client.get(self.inbox).context["page"]
        self.assertEqual(len(page), 20)
        self.assertEqual(page[0].text, "20")
        self.assertEqual(self.client.get(self.inbox, {"page": 2}).context["page"][0].text, "0")
