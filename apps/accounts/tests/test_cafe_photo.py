from io import BytesIO

from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import CafePhotoModel, CafeProfileModel, UserModel


def logo(color):
    data = BytesIO()
    Image.new("RGBA", (1024, 256), color).save(data, "PNG")
    return SimpleUploadedFile("logo.png", data.getvalue(), "image/png")


class CafePhotoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = UserModel.objects.create_user("09121112233")
        cls.other = UserModel.objects.create_user("09121112234")
        cls.staff = UserModel.objects.create_superuser("09121112235")
        cls.url = reverse("accounts:cafe_photo", args=[cls.customer.pk])
        cls.accounts = reverse("back_office:accounts")

    def test_owner_upload_and_staff_replace(self):
        self.client.force_login(self.customer)
        self.client.post(self.url, {"photo": logo("red")})
        self.assertContains(self.client.get(reverse("accounts:profile")), self.url)
        response = self.client.get(self.url)
        self.assertEqual(response["Content-Type"], "image/webp")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(Image.open(BytesIO(response.content)).size, (512, 128))
        self.client.force_login(self.staff)
        CafeProfileModel.objects.create(user=self.customer, name="کافه بهار")
        for query in ("بهار", "۰۹۱۲۱۱۱۲۲۳۳"):
            page = self.client.get(self.accounts, {"q": query})
            self.assertContains(page, self.url)
            self.assertNotContains(page, self.other.mobile)
        self.client.post(self.url, {"photo": logo("blue")})
        self.client.force_login(self.customer)
        self.assertNotEqual(self.client.get(self.url).content, response.content)
        self.assertEqual(CafePhotoModel.objects.count(), 1)

    def test_private_and_invalid_upload_keeps_current_photo(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.client.force_login(self.customer)
        self.client.post(self.url, {"photo": logo("green")})
        before = self.client.get(self.url).content
        for data in (b"not a photo", b"x" * (5 * 1024 * 1024 + 1)):
            self.client.post(self.url, {"photo": SimpleUploadedFile("logo.jpg", data)})
            self.assertEqual(self.client.get(self.url).content, before)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.accounts).status_code, 403)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, {"photo": logo("black")}).status_code, 403)
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.customer)
        self.assertEqual(csrf.post(self.url, {"photo": logo("black")}).status_code, 403)
