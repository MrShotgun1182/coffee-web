from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse

from accounts import models as accounts_models

PASSWORD = "Paper-Mill-Teapot-72!"


class AccountTests(TestCase):
    def test_guest_login_prompt_disappears_after_sign_in(self):
        home = reverse("home")
        guest = self.client.get(home)
        self.assertContains(guest, "ورود | ثبت‌نام")
        self.assertContains(guest, "guest-hint")
        self.assertContains(guest, "guest-login.js")
        self.client.force_login(accounts_models.UserModel.objects.create_user("09123456789", PASSWORD))
        member = self.client.get(home)
        self.assertContains(member, reverse("accounts:profile"))
        self.assertNotContains(member, "guest-login")
        self.assertNotContains(member, "guest-hint")

    def test_staff_login_with_rotated_csrf(self):
        staff = accounts_models.UserModel.objects.create_superuser("09123456789", PASSWORD)
        client = Client(enforce_csrf_checks=True)
        url = "/accounts/login/?next=/back-office/"
        old = client.get(url).context["csrf_token"]
        credentials = {"username": staff.mobile, "password": PASSWORD}
        client.cookies.clear()
        client.get(url)
        rejected = client.post(url, {**credentials, "csrfmiddlewaretoken": str(old)})
        self.assertContains(rejected, "فرم ورود تازه شد", status_code=403)
        self.assertNotContains(rejected, PASSWORD, status_code=403)
        self.assertNotIn("_auth_user_id", client.session)
        fresh = str(rejected.context["csrf_token"])
        self.assertRedirects(client.post(url, {**credentials, "csrfmiddlewaretoken": fresh}), "/back-office/")
        # Another tab still has the form rendered before the successful login.
        stale = client.post(url, {**credentials, "csrfmiddlewaretoken": fresh})
        self.assertContains(stale, 'href="/back-office/"', status_code=403)
        self.assertNotContains(stale, 'name="password"', status_code=403)
        self.assertEqual(client.get("/back-office/").status_code, 200)
        unsafe = client.post("/accounts/login/?next=//example.org/", {"csrfmiddlewaretoken": fresh})
        self.assertNotContains(unsafe, "example.org", status_code=403)
        self.assertContains(unsafe, reverse("accounts:profile"), status_code=403)

    def register(self, mobile: str, **fields: str) -> int:
        response = self.client.post(
            reverse("accounts:register"), {"mobile": mobile, "password": PASSWORD, **fields}
        )
        return response.status_code

    def test_registration_normalizes_mobile_and_rejects_privilege_fields(self) -> None:
        self.assertEqual(self.register("۰۹۱۲۳۴۵۶۷۸۹", is_staff="1", is_superuser="1", role="admin"), 302)
        user = accounts_models.UserModel.objects.get()
        self.assertIsInstance(user.pk, UUID)
        self.assertEqual(user.mobile, "+989123456789")
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        self.client.logout()
        self.assertEqual(self.register("+989123456789"), 200)
        self.assertEqual(accounts_models.UserModel.objects.count(), 1)

    def test_invalid_registration(self) -> None:
        for fields in (
            {"mobile": "02112345678", "password": PASSWORD},
            {"mobile": "09123456789", "password": "short"},
        ):
            with self.subTest(fields=fields):
                response = self.client.post(reverse("accounts:register"), fields)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["form"].errors)
        self.assertFalse(accounts_models.UserModel.objects.exists())

    def test_database_rejects_duplicate_and_noncanonical_mobile(self) -> None:
        accounts_models.UserModel.objects.create_user("09123456789", PASSWORD)
        with self.assertRaises(ValidationError):
            accounts_models.normalize_mobile_number("0912345678x")
        with self.assertRaises(IntegrityError), transaction.atomic():
            accounts_models.UserModel.objects.create_user("+۹۸۹۱۲۳۴۵۶۷۸۹", PASSWORD)
        with self.assertRaises(IntegrityError), transaction.atomic():
            accounts_models.UserModel.objects.create(mobile="09123456789")

    def test_login_profile_and_logout(self) -> None:
        user = accounts_models.UserModel.objects.create_user("09123456789", PASSWORD)
        other = accounts_models.UserModel.objects.create_user("09351234567", PASSWORD, full_name="Other")
        profile = reverse("accounts:profile")
        login = reverse("accounts:login")
        logout = reverse("accounts:logout")
        self.assertRedirects(self.client.get(profile), f"{login}?next={profile}")
        self.assertRedirects(self.client.post(profile, {"full_name": "Anonymous"}), f"{login}?next={profile}")
        self.assertRedirects(self.client.post(login, {"username": "+۹۸۹۱۲۳۴۵۶۷۸۹", "password": PASSWORD}), profile)
        self.assertContains(self.client.get(profile), user.mobile)
        self.assertRedirects(
            self.client.post(profile, {
                "full_name": "Customer", "id": other.pk, "mobile": "09391234567", "is_staff": "1",
            }),
            profile,
        )
        user.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(user.full_name, "Customer")
        self.assertEqual(user.mobile, "+989123456789")
        self.assertFalse(user.is_staff)
        self.assertEqual(other.full_name, "Other")
        self.assertEqual(self.client.get(logout).status_code, 405)
        self.assertRedirects(self.client.post(logout), login)
        self.assertRedirects(self.client.get(profile), f"{login}?next={profile}")

    def test_login_failures_are_generic(self) -> None:
        accounts_models.UserModel.objects.create_user("09123456789", PASSWORD)
        inactive = accounts_models.UserModel.objects.create_user("09351234567", PASSWORD)
        inactive.is_active = False
        inactive.save(update_fields=["is_active"])
        for mobile, password in (
            ("invalid", PASSWORD), ("09361234567", PASSWORD),
            ("09351234567", PASSWORD), ("09123456789", "wrong"),
        ):
            with self.subTest(mobile=mobile):
                response = self.client.post(
                    reverse("accounts:login"), {"username": mobile, "password": password}
                )
                self.assertContains(response, "شماره موبایل یا رمز عبور اشتباه است.")
                self.assertNotIn("_auth_user_id", self.client.session)

    def test_account_writes_require_csrf(self) -> None:
        client = Client(enforce_csrf_checks=True)
        for route in ("register", "login", "logout", "profile"):
            with self.subTest(route=route):
                self.assertEqual(client.post(reverse(f"accounts:{route}")).status_code, 403)

    def test_admin_requires_active_provisioned_staff(self) -> None:
        admin = accounts_models.UserModel.objects.create_superuser("09123456789", PASSWORD)
        customer = accounts_models.UserModel.objects.create_user("09351234567", PASSWORD)
        url = reverse("admin:index")
        admin_login = reverse("admin:login")
        response = self.client.post(admin_login, {"username": "۰۹۱۲۳۴۵۶۷۸۹", "password": PASSWORD, "next": url})
        self.assertRedirects(response, url)
        self.assertEqual(
            self.client.get(reverse("admin:accounts_usermodel_change", args=[admin.pk])).status_code, 200
        )
        self.client.force_login(customer)
        self.assertRedirects(self.client.get(url), f"{admin_login}?next={url}")
        admin.is_active = False
        admin.save(update_fields=["is_active"])
        self.assertEqual(
            self.client.post(admin_login, {"username": admin.mobile, "password": PASSWORD}).status_code,
            200,
        )
        self.assertRedirects(self.client.get(url), f"{admin_login}?next={url}")


class ConcurrentRegistrationTests(TransactionTestCase):
    def test_concurrent_equivalent_mobile_numbers_create_one_customer(self) -> None:
        start = Barrier(2)

        def register(mobile: str) -> int:
            close_old_connections()
            try:
                start.wait(timeout=10)
                return Client().post(
                    reverse("accounts:register"), {"mobile": mobile, "password": PASSWORD}
                ).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(register, ("09123456789", "+۹۸۹۱۲۳۴۵۶۷۸۹")))
        self.assertCountEqual(outcomes, [200, 302])
        self.assertEqual(accounts_models.UserModel.objects.filter(mobile="+989123456789").count(), 1)
