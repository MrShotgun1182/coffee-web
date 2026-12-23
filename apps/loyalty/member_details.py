"""Private club data for the signed-in customer only."""
from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.utils import timezone

from orders.services.delivery_service import TEHRAN
from .models import Enrollment, RewardCampaign, RewardEntry, Season
from .referrals import invitation_counts, invitation_path
from .rewards import balance
from .scoring import week_number


def eligibility(customer, now):
    season = Season.objects.filter(
        published_at__lte=now, starts_at__lte=now, ends_at__gt=now,
    ).first()
    if not season:
        return {"status": "closed"}
    entry = Enrollment.objects.filter(season=season, profile__user=customer).first()
    profile = getattr(customer, "cafe_profile", None)
    if entry and entry.approved_at:
        status = "approved"
    elif entry and entry.rejected_at:
        status = "rejected"
    elif entry:
        status = "pending"
    elif not profile or not profile.is_complete:
        status = "incomplete"
    else:
        status = "eligible"
    return {"season": season, "status": status}


def reward_history(customer, now):
    campaigns = RewardCampaign.objects.filter(
        Q(rewardentry__customer=customer)
        | Q(enabled=True, expires_at__gt=now, season__starts_at__lte=now, season__ends_at__gt=now)
    ).distinct().order_by("-expires_at", "-pk")
    balances = []
    for campaign in campaigns:
        points = balance(campaign, customer)
        balances.append({
            "available": points, "value": points * campaign.point_value,
            "expires": campaign.expires_at.astimezone(TEHRAN),
            "expired": campaign.expires_at <= now, "minimum": campaign.minimum_order,
            "max_percent": campaign.max_percent, "campaign_id": campaign.pk,
        })
    events = RewardEntry.objects.filter(customer=customer).order_by("-recorded_at", "-pk").values(
        "campaign_id", "order__number", "kind", "points", "recorded_at",
    )
    return {"balances": balances, "events": events}


def goals(entry, now):
    season = entry.season
    start = season.starts_at.astimezone(TEHRAN).date()
    saturday = start - timedelta(days=(start.weekday() - 5) % 7)
    end = season.ends_at.astimezone(TEHRAN).date()
    categories = {}
    for delivery in entry.contributions.all():
        week = week_number(season.starts_at, delivery.delivered_at)
        categories.setdefault(week, set()).update(delivery.categories)
    current = week_number(season.starts_at, now)
    missions = []
    for mission in season.snapshot["missions"]:
        week = mission["week"]
        first = saturday + timedelta(weeks=week - 1)
        if first >= end:
            continue
        target = mission["categories"]
        missions.append({
            "start": max(start, first), "end": min(end, first + timedelta(days=7)) - timedelta(days=1),
            "week": week, "current": week == current, "target": target,
            "achieved": min(target, len(categories.get(week, ()))),
            "points": mission["points"],
        })
    return sorted(missions, key=lambda mission: (not mission["current"], mission["week"]))


def member_details(customer, entry=None, score=None):
    now = timezone.now()
    result = {"eligibility": eligibility(customer, now), "rewards": reward_history(customer, now)}
    if entry is None:
        return result
    if entry.profile.user_id != customer.pk or not entry.approved_at:
        raise PermissionDenied
    result.update(entry=entry, score_details=score, invitations=invitation_counts(entry))
    if entry.season.starts_at <= now < entry.season.ends_at:
        result.update(missions=goals(entry, now), invite_path=invitation_path(entry))
    return result


def update_membership(customer, data):
    """Only allow joining the displayed open season or changing one's own consent."""
    from .services import enroll, set_consent

    if data.get("action") == "join_league":
        state = eligibility(customer, timezone.now())
        if state["status"] != "eligible" or str(state["season"].pk) != data.get("season"):
            raise ValidationError("شرایط عضویت یا فصل تغییر کرده است. دوباره بررسی کنید.")
        enroll(customer, state["season"].pk)
    elif data.get("action") == "league_consent":
        entry = Enrollment.objects.filter(
            profile__user=customer, approved_at__isnull=False, alias=data.get("alias"),
        ).first()
        if not entry or data.get("show_name") not in ("yes", "no"):
            raise PermissionDenied
        set_consent(customer, entry.pk, name=data["show_name"] == "yes", logo=entry.show_logo)
    else:
        raise PermissionDenied
