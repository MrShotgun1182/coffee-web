from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.db import transaction
from django.db.models import Min, Prefetch
from django.utils import timezone

from .models import Contribution, DailyRank, Enrollment, Referral, Season, Settlement
from .scoring import progress
from .services import public_identity

TEHRAN = ZoneInfo("Asia/Tehran")


def ranked(season, cutoff=None):
    purchases = Contribution.objects.all()
    referrals = Referral.objects.all()
    if cutoff:
        purchases = purchases.filter(delivered_at__lt=cutoff)
        referrals = referrals.filter(verified_at__lt=cutoff)
    entries = Enrollment.objects.filter(
        season=season, approved_at__isnull=False, contributions__in=purchases,
    ).annotate(first=Min("contributions__delivered_at")).select_related(
        "profile", "season"
    ).prefetch_related(
        Prefetch("contributions", queryset=purchases),
        Prefetch("referrals", queryset=referrals),
    )
    scores = [(entry, progress(entry)) for entry in entries]
    return sorted(scores, key=lambda row: (
        -row[1]["points"], -min(4, row[1]["active_weeks"]), row[0].first, row[0].pk,
    ))


@transaction.atomic
def record_close(season_id, day):
    season = Season.objects.select_for_update().get(pk=season_id)
    if DailyRank.objects.filter(enrollment__season=season, day=day).exists():
        return
    cutoff = datetime.combine(day + timedelta(days=1), time.min, TEHRAN)
    scores = ranked(season, cutoff)
    if len(scores) >= 10:
        DailyRank.objects.bulk_create([
            DailyRank(enrollment=entry, day=day, rank=rank)
            for rank, (entry, _) in enumerate(scores, 1)
        ], ignore_conflicts=True)


def standings(customer, season):
    viewer = Enrollment.objects.get(season=season, profile__user=customer, approved_at__isnull=False)
    now = timezone.now()
    final = Settlement.objects.filter(season=season, finalized_at__isnull=False).first()
    if final:
        own = final.results[str(viewer.pk)]["progress"]
        own["weekly"] = {int(k): v for k, v in own["weekly"].items()}
        members = Enrollment.objects.in_bulk(map(int, final.results))
        scores = [
            (members[int(key)], row["progress"])
            for key, row in sorted(final.results.items(), key=lambda pair: pair[1]["rank"] or 0)
            if row["rank"]
        ]
    else:
        own = progress(viewer)
        scores = ranked(season)
    result = dict(progress=own, remaining=max(timedelta(), season.ends_at - now))
    if len(scores) < 10:
        return result
    yesterday = min(now, season.ends_at - timedelta(microseconds=1)).astimezone(TEHRAN).date() - timedelta(days=1)
    previous = dict(DailyRank.objects.filter(
        enrollment__season=season, day=yesterday,
    ).values_list("enrollment_id", "rank"))
    rows = []
    for rank, (entry, score) in enumerate(scores, 1):
        row = dict(public_identity(entry.pk), rank=rank, points=score["points"])
        if entry.pk in previous:
            row["movement"] = previous[entry.pk] - rank
        if entry.pk == viewer.pk:
            result["rank"] = rank
            if rows:
                result["gap"] = rows[-1]["points"] - score["points"] + 1
        rows.append(row)
    result.update(rows=rows, podium=rows[:3])
    return result
