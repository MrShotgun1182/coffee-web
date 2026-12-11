from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from accounts.tests.test_accounts import PASSWORD


class CafeProfileTests(TestCase):
    def test_invitation_waits_for_profile_and_does_not_repeat_after_skip(self):
        login = reverse("accounts:login")
        profile = reverse("accounts:profile")
        checkout = reverse("orders:checkout")
        self.assertRedirects(
            self.client.post(reverse("accounts:register"), {"mobile": "09123456789", "password": PASSWORD}),
            profile, fetch_redirect_response=False,
        )
        self.client.logout()
        login_fields = {"username": "09123456789", "password": PASSWORD}
        self.assertRedirects(self.client.post(login, {**login_fields, "next": checkout}), checkout,
                             fetch_redirect_response=False)
        self.assertContains(self.client.get(profile), "فعلاً رد می‌کنم")
        self.assertRedirects(self.client.post(profile, {"action": "skip_cafe"}), profile)
        self.client.post(reverse("accounts:logout"))
        self.assertRedirects(self.client.post(login, {**login_fields, "next": "//example.com"}), profile)
        self.assertNotContains(self.client.get(profile), "فعلاً رد می‌کنم")
        self.assertContains(self.client.get(f"{profile}?tab=account"), "نام کافه")

    def test_phone_variants_completeness_and_private_profile(self):
        user = UserModel.objects.create_user("09123456789", PASSWORD)
        profile = reverse("accounts:profile")
        account = f"{profile}?tab=account"
        self.client.force_login(user)
        data = {"full_name": "مشتری", "cafe_name": "کافه خصوصی", "cafe_landline": "(۰۲۱) ۱۲۳۴ ۵۶۷۸"}
        self.assertRedirects(self.client.post(profile, data), account)
        self.assertEqual(user.cafe_profile.landline, "+982112345678")
        self.assertTrue(self.client.get(account).context["profile_complete"])
        both = {**data, "cafe_mobile": "۰۰۹۸ ۹۳۵ ۱۲۳ ۴۵۶۷"}
        self.assertRedirects(self.client.post(profile, both), account)
        user.cafe_profile.refresh_from_db()
        self.assertEqual(user.cafe_profile.mobile, "+989351234567")
        self.assertEqual(user.cafe_profile.landline, "+982112345678")
        self.assertContains(self.client.post(profile, {**both, "cafe_landline": "09123456789"}), "همراه با کد شهر")
        self.assertContains(self.client.post(profile, {**both, "cafe_mobile": "02112345678"}), "موبایل معتبر")
        user.cafe_profile.refresh_from_db()
        user.refresh_from_db()
        self.assertEqual(user.cafe_profile.landline, "+982112345678")
        self.assertEqual(user.mobile, "+989123456789")
        self.client.post(profile, {**both, "cafe_landline": ""})
        self.assertTrue(self.client.get(account).context["profile_complete"])
        self.client.post(profile, {**both, "cafe_landline": "", "cafe_mobile": ""})
        self.assertFalse(self.client.get(account).context["profile_complete"])
        self.client.force_login(UserModel.objects.create_user("09121112222"))
        self.assertNotContains(self.client.get(f"{account}&user={user.pk}"), data["cafe_name"])
