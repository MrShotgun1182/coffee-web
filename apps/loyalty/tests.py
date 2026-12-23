from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from django.contrib.auth.models import Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase

from accounts.models import CafeProfileModel, UserModel
from .models import Audit, Enrollment, Season, month_bounds
from .services import enroll, public_identity, publish, review, set_consent


class MigrationTests(TransactionTestCase):
    def test_initial_migration_round_trip(self):
        executor = MigrationExecutor(connection)
        targets = executor.loader.graph.leaf_nodes()
        try:
            executor.migrate([("loyalty", None)])
            self.assertNotIn("loyalty_season", connection.introspection.table_names())
        finally:
            MigrationExecutor(connection).migrate(targets)
        for model in (Season, Enrollment, Audit):
            self.assertIn(model._meta.db_table, connection.introspection.table_names())


class LeagueTests(TestCase):
    def setUp(self):
        self.staff = UserModel.objects.create_user("09121111111")
        self.staff.is_staff = True
        self.staff.save()
        self.user = UserModel.objects.create_user("09122222222", full_name="Customer")
        self.profile = CafeProfileModel.objects.create(user=self.user, name="Cafe", mobile=self.user.mobile)
        self.fields = dict(year=1404, month=1, weekly_minimum=100, referral_minimum=200)
        self.season = Season.objects.create(**self.fields)
        clock = patch("loyalty.services.timezone.now", return_value=self.season.starts_at)
        self.now = clock.start()
        self.addCleanup(clock.stop)

    def grant(self, code):
        self.staff.user_permissions.add(Permission.objects.get(content_type__app_label="loyalty", codename=code))
        self.staff = UserModel.objects.get(pk=self.staff.pk)

    def publish(self):
        self.grant("publish_season")
        return publish(self.staff, self.season.pk)

    def test_leap_esfand_and_tehran_midnight(self):
        start, end = month_bounds(1403, 12)
        self.assertEqual(end - start, timedelta(days=30))
        self.assertEqual(end, datetime(2025, 3, 20, 20, 30, tzinfo=UTC))
        self.assertEqual(end, self.season.starts_at)
        with self.assertRaises(ValidationError):
            month_bounds(1404, 13)

    def test_permissions_snapshot_and_overlap(self):
        with self.assertRaises(PermissionDenied):
            publish(self.staff, self.season.pk)
        other = Season.objects.create(**self.fields)
        season = self.publish()
        self.assertEqual(season.snapshot["prizes"], [])
        self.assertEqual(season.snapshot["version"], 1)
        self.assertEqual(Audit.objects.get().actor, self.staff)
        with self.assertRaises(ValidationError):
            publish(self.staff, other.pk)
        self.season.rules["week_limit"] = 8
        with self.assertRaises(ValidationError):
            self.season.save()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Season.objects.filter(pk=season.pk).update(prize_budget=1)
        season.refresh_from_db()
        self.assertEqual(season.snapshot["rules"]["week_limit"], 4)

    def test_budget(self):
        for prizes in ([-1], [51, 50], [True]):
            with self.assertRaises(ValidationError):
                Season.objects.create(**self.fields, prize_budget=100, prizes=prizes)

    def test_window_and_profile(self):
        self.publish()
        self.now.return_value = self.season.ends_at
        with self.assertRaises(ValidationError):
            enroll(self.user, self.season.pk)
        self.now.return_value = self.season.starts_at
        self.profile.name = ""
        self.profile.save()
        with self.assertRaises(ValidationError):
            enroll(self.user, self.season.pk)
        self.assertFalse(Enrollment.objects.exists())

    def test_review_and_consent(self):
        self.publish()
        entry = enroll(self.user, self.season.pk)
        self.assertEqual(entry, enroll(self.user, self.season.pk))
        with self.assertRaises(PermissionDenied):
            review(self.staff, entry.pk, cafe_key="A")
        self.grant("review_enrollment")
        review(self.staff, entry.pk, cafe_key="A")
        self.assertEqual(public_identity(entry.pk)["name"], str(entry))
        set_consent(self.user, entry.pk, name=True)
        self.assertEqual(public_identity(entry.pk)["name"], "Cafe")
        self.now.return_value = self.season.ends_at
        set_consent(self.user, entry.pk)
        self.assertEqual(public_identity(entry.pk), {"name": str(entry), "logo": None})

    def test_duplicate_identity(self):
        self.publish()
        self.grant("review_enrollment")
        review(self.staff, enroll(self.user, self.season.pk).pk, cafe_key="A")
        other = UserModel.objects.create_user("09123333333", full_name="Other")
        CafeProfileModel.objects.create(user=other, name="Cafe", mobile=other.mobile)
        entry = enroll(other, self.season.pk)
        with self.assertRaises(ValidationError):
            review(self.staff, entry.pk, cafe_key=" a ")
        review(self.staff, entry.pk, rejection="Duplicate")
        self.assertEqual(Audit.objects.get(action="rejected").reason, "Duplicate")

    def test_staff_admin_actions(self):
        for code in ("view_season", "publish_season", "view_enrollment", "review_enrollment"):
            self.grant(code)
        self.client.force_login(self.staff)
        response = self.client.post("/admin/loyalty/season/", {
            "action": "publish_selected", "_selected_action": self.season.pk,
        })
        self.assertEqual(response.status_code, 302)
        entry = enroll(self.user, self.season.pk)
        response = self.client.post("/admin/loyalty/enrollment/", {
            "action": "review_request", "_selected_action": entry.pk, "cafe_key": "Store 1",
        })
        self.assertEqual(response.status_code, 302)
        entry.refresh_from_db()
        self.assertIsNotNone(entry.approved_at)
