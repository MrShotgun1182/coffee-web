from urllib.parse import urlencode

from django.core.exceptions import ValidationError
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from orders.models import OrderModel
from .models import Audit, Enrollment, Referral, Season, Settlement
from .services import authorize, require_open


def invitation_path(entry):
    require_open(entry.season)
    if not entry.approved_at:
        raise ValidationError("Approval required.")
    return reverse("accounts:register") + "?" + urlencode({"ref": entry.alias.hex})


def bind_registration(user, code):
    # Invalid or expired links must not prevent ordinary registration.
    try:
        inviter = Enrollment.objects.select_related("profile", "season").get(
            alias=code, approved_at__isnull=False,
        )
        require_open(inviter.season)
    except (Enrollment.DoesNotExist, ValidationError):
        return
    if inviter.profile.user_id == user.pk:
        raise ValidationError("Self referral.")
    return Referral.objects.get_or_create(invitee=user, defaults={"inviter": inviter})[0]


def qualifying_order(referral):
    from .scoring import delivery_time, merchandise

    season = referral.inviter.season
    orders = OrderModel.objects.filter(
        customer_id=referral.invitee_id, status=OrderModel.Status.DELIVERED,
        payment_status=OrderModel.PaymentStatus.PAID,
    )
    deliveries = [(delivery_time(order), order) for order in orders]
    first = min(((at, order) for at, order in deliveries if at),
                key=lambda pair: (pair[0], pair[1].pk), default=None)
    if not first:
        return
    at, order = first
    if (season.starts_at <= referral.registered_at <= at < season.ends_at
            and merchandise(order)["net_toman"] >= season.snapshot["referral_minimum"]):
        return order.pk


@transaction.atomic
def verify(actor, referral_id):
    authorize(actor, "verify_referral")
    referral = Referral.objects.select_for_update().get(pk=referral_id)
    if referral.verified_at:
        return referral
    inviter = referral.inviter
    Season.objects.select_for_update().get(pk=inviter.season_id)
    if Settlement.objects.filter(season=inviter.season, finalized_at__isnull=False).exists():
        raise ValidationError("Season already finalized.")
    member = Enrollment.objects.filter(
        season=inviter.season, profile__user_id=referral.invitee_id, approved_at__isnull=False,
    ).first()
    if (not member or not member.cafe_key or member.cafe_key == inviter.cafe_key
            or member.pk == inviter.pk or not member.profile.is_complete
            or Enrollment.objects.filter(cafe_key=member.cafe_key, approved_at__lt=referral.registered_at).exists()):
        raise ValidationError("A distinct newly verified café is required.")
    order_id = qualifying_order(referral)
    if not order_id:
        raise ValidationError("First delivery does not qualify.")
    referral.verified_order_id = order_id
    referral.verified_at = timezone.now()
    referral.verified_key = member.cafe_key
    referral.validate_unique()
    referral.save()
    Audit.objects.create(actor=actor, season=inviter.season, enrollment=inviter,
                         action="verified_referral", reason=str(referral.pk))
    return referral


def invitation_counts(entry):
    verified = pending = 0
    for referral in entry.referrals.all():
        if not referral.verified_at:
            pending += 1
        elif qualifying_order(referral) == referral.verified_order_id:
            verified += 1
    return {"pending": pending, "verified": verified}
