from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import CafeProfileModel
from .models import Audit, Enrollment, Season


def authorize(actor, permission):
    if not actor.is_active or not actor.is_staff or not actor.has_perm("loyalty." + permission):
        raise PermissionDenied


@transaction.atomic
def publish(actor, season_id):
    authorize(actor, "publish_season")
    season = Season.objects.select_for_update().get(pk=season_id)
    season.full_clean()
    now = timezone.now()
    if season.ends_at <= now or season.published_at:
        raise ValidationError("Season is expired or already published.")
    if Season.objects.filter(published_at__isnull=False, starts_at__lt=season.ends_at,
                             ends_at__gt=season.starts_at).exists():
        raise ValidationError("Another season covers this period.")
    season.snapshot = season.policy()
    season.published_at = now
    season.save()
    Audit.objects.create(actor=actor, season=season, action="published")
    return season


def require_open(season):
    if not season.published_at or not season.starts_at <= timezone.now() < season.ends_at:
        raise ValidationError("Enrollment is closed.")


@transaction.atomic
def enroll(customer, season_id):
    if not customer.is_authenticated or not customer.is_active:
        raise PermissionDenied
    season = Season.objects.get(pk=season_id)
    require_open(season)
    profile = CafeProfileModel.objects.filter(user=customer).first()
    if not profile or not profile.is_complete:
        raise ValidationError("Complete the café profile first.")
    entry, created = Enrollment.objects.get_or_create(season=season, profile=profile)
    if created:
        Audit.objects.create(actor=customer, season=season, enrollment=entry, action="requested")
    return entry


@transaction.atomic
def review(actor, entry_id, *, cafe_key="", rejection=""):
    authorize(actor, "review_enrollment")
    entry = Enrollment.objects.select_for_update().get(pk=entry_id)
    season = Season.objects.select_for_update().get(pk=entry.season_id)
    require_open(season)
    if entry.approved_at or entry.rejected_at:
        raise ValidationError("Already reviewed.")
    if rejection.strip():
        entry.rejected_at = timezone.now()
        action = "rejected"
    else:
        key = " ".join(cafe_key.casefold().split())
        if not key or not entry.profile.is_complete:
            raise ValidationError("Verify the complete profile and assign a café identity.")
        if Enrollment.objects.filter(season=season, cafe_key=key, approved_at__isnull=False).exists():
            raise ValidationError("This café already competes.")
        entry.cafe_key = key
        entry.approved_at = timezone.now()
        action = "approved"
    entry.full_clean()
    entry.save()
    Audit.objects.create(actor=actor, season=season, enrollment=entry,
                         action=action, reason=rejection.strip())
    return entry


@transaction.atomic
def set_consent(customer, entry_id, *, name=False, logo=False):
    if not customer.is_authenticated or type(name) is not bool or type(logo) is not bool:
        raise PermissionDenied
    entries = Enrollment.objects.filter(profile__user=customer)
    if not entries.filter(pk=entry_id).update(show_name=name, show_logo=logo):
        raise PermissionDenied
    if not name:
        entries.update(show_name=False)
    if not logo:
        entries.update(show_logo=False)


def public_identity(entry_id):
    # Read current consent even when rendering a historical result.
    entry = Enrollment.objects.select_related("profile").get(pk=entry_id, approved_at__isnull=False)
    return {
        "name": entry.profile.name if entry.show_name else str(entry),
        "logo": getattr(entry.profile, "logo", None) if entry.show_logo else None,
    }
