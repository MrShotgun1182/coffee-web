from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from orders.models import OrderModel
from .models import Audit, Award, Correction, Enrollment, Season, Settlement
from .referrals import invitation_counts
from .scoring import activity, progress, reconcile
from .services import authorize
from .standings import ranked


def snapshot(season):
    scores = ranked(season)
    places = {entry.pk: rank for rank, (entry, _) in enumerate(scores, 1)}
    policy = season.snapshot
    prizes = policy["prizes"] if len(scores) >= policy["minimum_participants"] else []
    results = {}
    for entry in Enrollment.objects.filter(season=season, approved_at__isnull=False).order_by("pk"):
        rank = places.get(entry.pk)
        badges = []
        if rank and rank <= 10:
            badges.append("top_ten")
            if rank <= 3:
                badges.append("podium")
        weeks = activity(entry)[1]
        if any(set(range(w, w + 4)) <= weeks for w in weeks):
            badges.append("four_weeks")
        if invitation_counts(entry)["verified"] >= 5:
            badges.append("five_referrals")
        score = progress(entry)
        score["weekly"] = {str(k): v for k, v in score["weekly"].items()}
        results[str(entry.pk)] = dict(
            rank=rank, progress=score, badges=badges,
            prize=prizes[rank - 1] if rank and rank <= len(prizes) else 0,
        )
    return results


def refresh(season):
    # Recover missed callbacks, including status corrections on previously scored orders.
    orders = OrderModel.objects.filter(
        customer__cafe_profile__enrollment__season=season,
        fulfillment_transitions__recorded_at__lt=season.ends_at,
    ).distinct().order_by("pk")
    for pk in orders.values_list("pk", flat=True):
        reconcile(pk)
    return snapshot(season)


@transaction.atomic
def review_results(actor, season_id):
    authorize(actor, "settle_season")
    season = Season.objects.select_for_update().get(pk=season_id)
    if not season.published_at or timezone.now() < season.ends_at:
        raise ValidationError("Only closed published seasons can be reviewed.")
    if Settlement.objects.filter(season=season, finalized_at__isnull=False).exists():
        raise ValidationError("Already finalized.")
    settlement, _ = Settlement.objects.update_or_create(
        season=season, defaults=dict(results=refresh(season), reviewed_at=timezone.now()),
    )
    Audit.objects.create(actor=actor, season=season, action="reviewed_results")
    return settlement


@transaction.atomic
def finalize(actor, season_id, *, reviewed_at):
    authorize(actor, "settle_season")
    season = Season.objects.select_for_update().get(pk=season_id)
    settlement = Settlement.objects.filter(season=season).first()
    if not settlement or settlement.reviewed_at != reviewed_at:
        raise ValidationError("Review the current results first.")
    if settlement.finalized_at:
        return settlement
    if refresh(season) != settlement.results:
        raise ValidationError("Results changed. Repeat the review.")
    awards = []
    for key, row in settlement.results.items():
        awards.extend(Award(enrollment_id=int(key), kind=badge) for badge in row["badges"])
        if row["prize"]:
            awards.append(Award(enrollment_id=int(key), kind="prize", amount_toman=row["prize"]))
    if sum(a.amount_toman for a in awards) > season.snapshot["prize_budget"]:
        raise ValidationError("Prize budget exceeded.")
    Award.objects.bulk_create(awards)
    settlement.finalized_at = timezone.now()
    settlement.save(update_fields=["finalized_at"])
    Audit.objects.create(actor=actor, season=season, action="finalized")
    return settlement


def flag_changes(customer_id):
    settled = Settlement.objects.select_for_update(of=("self",)).filter(
        finalized_at__isnull=False, season__enrollment__profile__user_id=customer_id,
    ).select_related("season").order_by("pk")
    for result in settled:
        proposed = snapshot(result.season)
        latest = Correction.objects.filter(settlement=result).order_by("-pk").first()
        if latest and latest.proposed == proposed:
            continue
        if proposed != result.results or (latest and not latest.reviewed_at):
            Correction.objects.update_or_create(
                settlement=result, reviewed_at=None, defaults={"proposed": proposed},
            )


@transaction.atomic
def retain_results(actor, correction_id, *, reason, proposed):
    authorize(actor, "settle_season")
    item = Correction.objects.select_for_update().get(pk=correction_id)
    if not reason.strip() or item.proposed != proposed or item.reviewed_at:
        raise ValidationError("Review the current discrepancy and provide a reason.")
    item.reviewed_at = timezone.now()
    item.save(update_fields=["reviewed_at"])
    Audit.objects.create(actor=actor, season=item.settlement.season, action="retained_results",
                         reason=f"{item.pk}: {reason.strip()}")


def award_history(customer):
    return Award.objects.filter(enrollment__profile__user=customer).order_by("-granted_at", "pk")
