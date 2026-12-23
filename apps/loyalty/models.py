from datetime import UTC, datetime
from uuid import uuid4
from zoneinfo import ZoneInfo

import jdatetime
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


def month_bounds(year, month):
    def midnight(y, m):
        day = jdatetime.date(y, m, 1).togregorian()
        return datetime.combine(day, datetime.min.time(), ZoneInfo("Asia/Tehran")).astimezone(UTC)

    try:
        return midnight(year, month), midnight(year + month // 12, month % 12 + 1)
    except (ValueError, OverflowError) as error:
        raise ValidationError("Invalid Jalali season.") from error


def pilot_rules():
    return {
        "spend_unit": 100000, "spend_points": 10, "spend_cap": 1500,
        "first_purchase": 100, "weekly_points": 150, "week_limit": 4,
        "streak_bonus": 400, "category_bonus": 200, "new_product_points": 30,
        "product_limit": 5, "referral_points": 300, "referral_limit": 2,
        "mission_cap": 300,
    }


def natural(value):
    return type(value) is int and value >= 0


class Season(models.Model):
    year = models.PositiveSmallIntegerField()
    month = models.PositiveSmallIntegerField()
    starts_at = models.DateTimeField(editable=False)
    ends_at = models.DateTimeField(editable=False)
    weekly_minimum = models.PositiveBigIntegerField()
    referral_minimum = models.PositiveBigIntegerField()
    rules = models.JSONField(default=pilot_rules)
    missions = models.JSONField(default=list, blank=True)
    prize_budget = models.PositiveBigIntegerField(default=0)
    prizes = models.JSONField(default=list, blank=True, help_text="Toman by rank, starting at first place.")
    minimum_participants = models.PositiveIntegerField(default=10)
    published_at = models.DateTimeField(null=True, editable=False)
    snapshot = models.JSONField(null=True, editable=False)

    class Meta:
        permissions = [("publish_season", "Can approve and publish league seasons")]
        constraints = [
            models.UniqueConstraint(fields=["year", "month"], condition=models.Q(published_at__isnull=False),
                                    name="one_published_league_per_month"),
        ]

    def __str__(self):
        return f"{self.year}/{self.month:02}"

    def clean(self):
        if self.year is not None and self.month is not None:
            self.starts_at, self.ends_at = month_bounds(self.year, self.month)
        if (not isinstance(self.rules, dict) or self.rules.keys() != pilot_rules().keys()
                or not all(map(natural, self.rules.values())) or not self.rules["spend_unit"]):
            raise ValidationError("Supply all scoring rules and a positive spend unit.")
        if not self.weekly_minimum or not self.referral_minimum:
            raise ValidationError("Set positive qualifying thresholds.")
        if (not isinstance(self.prizes, list) or not all(map(natural, self.prizes))
                or self.prize_budget is None or sum(self.prizes) > self.prize_budget):
            raise ValidationError("Prizes must be nonnegative and fully funded.")
        if not isinstance(self.missions, list):
            raise ValidationError("Expected a list of weekly missions.")
        for mission in self.missions:
            if (not isinstance(mission, dict) or set(mission) != {"week", "categories", "points"}
                    or not all(natural(v) and v for v in mission.values())
                    or mission["week"] > 6):
                raise ValidationError("Specify a valid week, category target and points.")

    def policy(self):
        return dict(version=1, rules=self.rules, missions=self.missions,
                    weekly_minimum=self.weekly_minimum, referral_minimum=self.referral_minimum,
                    tie_order=["-active_weeks", "first_delivery", "enrollment_id"],
                    prizes=self.prizes, prize_budget=self.prize_budget,
                    minimum_participants=self.minimum_participants)

    def save(self, *args, **kwargs):
        if self.pk and Season.objects.filter(pk=self.pk, published_at__isnull=False).exists():
            raise ValidationError("Published seasons are frozen.")
        self.full_clean()
        super().save(*args, **kwargs)


class Enrollment(models.Model):
    season = models.ForeignKey(Season, on_delete=models.PROTECT)
    profile = models.ForeignKey("accounts.CafeProfileModel", on_delete=models.PROTECT)
    alias = models.UUIDField(default=uuid4, unique=True, editable=False)
    requested_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, editable=False)
    rejected_at = models.DateTimeField(null=True, editable=False)
    cafe_key = models.CharField(max_length=150, blank=True)
    show_name = models.BooleanField(default=False)
    show_logo = models.BooleanField(default=False)

    class Meta:
        permissions = [("review_enrollment", "Can verify league café identities")]
        constraints = [
            models.UniqueConstraint(fields=["season", "profile"], name="one_league_request"),
            models.UniqueConstraint(fields=["season", "cafe_key"], condition=models.Q(approved_at__isnull=False),
                                    name="one_verified_cafe"),
        ]

    def __str__(self):
        return f"کافه {self.alias.hex[:10]}"


class Audit(models.Model):
    season = models.ForeignKey(Season, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    enrollment = models.ForeignKey(Enrollment, null=True, on_delete=models.PROTECT)
    action = models.CharField(max_length=40)
    reason = models.TextField(blank=True)
    occurred_at = models.DateTimeField(default=timezone.now)


class Contribution(models.Model):
    order = models.OneToOneField("orders.OrderModel", on_delete=models.PROTECT)
    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name="contributions")
    delivered_at = models.DateTimeField()
    net_toman = models.DecimalField(max_digits=40, decimal_places=0)
    products = models.JSONField(default=list)
    categories = models.JSONField(default=list)


class MissionCompletion(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="completions")
    mission_index = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["enrollment", "mission_index"], name="league_mission_once"),
        ]


class Referral(models.Model):
    inviter = models.ForeignKey(Enrollment, related_name="referrals", on_delete=models.PROTECT)
    invitee = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    registered_at = models.DateTimeField(auto_now_add=True)
    verified_order = models.OneToOneField("orders.OrderModel", null=True, on_delete=models.PROTECT)
    verified_key = models.CharField(max_length=150, null=True, unique=True)
    verified_at = models.DateTimeField(null=True)

    class Meta:
        permissions = [("verify_referral", "Can verify café referrals")]


class DailyRank(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE)
    day = models.DateField()
    rank = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["day", "enrollment"], name="one_daily_league_rank"),
        ]


class Settlement(models.Model):
    season = models.OneToOneField(Season, on_delete=models.PROTECT)
    results = models.JSONField()
    reviewed_at = models.DateTimeField()
    finalized_at = models.DateTimeField(null=True)

    class Meta:
        permissions = [("settle_season", "Can review and finalize league results")]


class Award(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name="awards")
    kind = models.CharField(max_length=32)
    amount_toman = models.PositiveBigIntegerField(default=0)
    granted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["enrollment", "kind"], name="league_award_once"),
        ]


class Correction(models.Model):
    settlement = models.ForeignKey(Settlement, on_delete=models.PROTECT)
    proposed = models.JSONField()
    detected_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["settlement"], condition=models.Q(reviewed_at__isnull=True),
                                    name="one_pending_league_correction"),
        ]


class RewardCampaign(models.Model):
    season = models.OneToOneField(Season, on_delete=models.PROTECT)
    budget = models.PositiveBigIntegerField()
    spend_unit = models.PositiveBigIntegerField()
    point_value = models.PositiveBigIntegerField()
    eligible_products = models.JSONField()
    minimum_order = models.PositiveBigIntegerField()
    max_percent = models.PositiveSmallIntegerField()
    expires_at = models.DateTimeField()
    enabled = models.BooleanField(default=False)

    class Meta:
        permissions = [("fund_rewards", "Can fund and pause purchase rewards")]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(budget__gte=models.F("point_value"), spend_unit__gt=0,
                                   point_value__gt=0, minimum_order__gt=0, max_percent__range=(1, 100)),
                name="valid_purchase_funding",
            ),
        ]


class GrantWindow(models.Model):
    campaign = models.ForeignKey(RewardCampaign, on_delete=models.PROTECT)
    start = models.DateTimeField()
    end = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["campaign"], condition=models.Q(end__isnull=True),
                                    name="one_active_grant_window"),
        ]


class RewardHold(models.Model):
    campaign = models.ForeignKey(RewardCampaign, on_delete=models.PROTECT)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    attempt = models.UUIDField(unique=True)
    points = models.PositiveBigIntegerField()
    subtotal = models.PositiveBigIntegerField()
    expires_at = models.DateTimeField()
    released_at = models.DateTimeField(null=True)
    redeemed_order = models.OneToOneField("orders.OrderModel", null=True, on_delete=models.PROTECT)

    @property
    def discount(self):
        return self.points * self.campaign.point_value


class RewardEntry(models.Model):
    class Kind(models.TextChoices):
        EARN = "earn"
        REVERSE = "reverse"
        REDEEM = "redeem"
        RESTORE = "restore"

    campaign = models.ForeignKey(RewardCampaign, on_delete=models.PROTECT)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    order = models.ForeignKey("orders.OrderModel", on_delete=models.PROTECT)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    points = models.BigIntegerField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(models.Q(kind__in=["earn", "restore"], points__gt=0)
                           | models.Q(kind__in=["reverse", "redeem"], points__lt=0)),
                name="purchase_points_direction",
            ),
            models.UniqueConstraint(fields=["order"], condition=models.Q(kind="redeem"),
                                    name="single_order_redemption"),
        ]
