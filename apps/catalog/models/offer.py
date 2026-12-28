from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone

from .product_model import ProductModel


class ProductOffer(models.Model):
    product = models.ForeignKey(ProductModel, on_delete=models.PROTECT, related_name="offers")
    percent = models.DecimalField(max_digits=5, decimal_places=2)
    quota = models.DecimalField(max_digits=18, decimal_places=3)
    customer_limit = models.DecimalField(max_digits=18, decimal_places=3, null=True, blank=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    paused = models.BooleanField(default=False)
    version = models.PositiveIntegerField(default=1, editable=False)

    class Meta:
        indexes = [models.Index(fields=["product", "paused", "starts_at", "ends_at"])]
        constraints = [
            models.CheckConstraint(condition=models.Q(percent__range=(1, 99)), name="offer_rate_range"),
            models.CheckConstraint(condition=models.Q(quota__gt=0, customer_limit__gt=0),
                                   name="offer_positive_limits"),
            models.CheckConstraint(condition=models.Q(ends_at__gt=models.F("starts_at")),
                                   name="offer_valid_window"),
        ]

    def scheduled_at(self, instant):
        return (not self.paused and (self.starts_at is None or self.starts_at <= instant)
                and (self.ends_at is None or instant < self.ends_at))

    @transaction.atomic
    def save(self, *args, actor=None, copied_from=None, **kwargs):
        product = ProductModel.objects.select_for_update().get(pk=self.product_id)
        if kwargs.get("update_fields") is not None:
            raise ValueError("Offer changes require a complete versioned save.")
        creating = self._state.adding
        if creating:
            if self.pk is not None or self.version != 1:
                raise ValidationError("نسخه اولیه تخفیف معتبر نیست.")
        else:
            current = ProductOffer.objects.select_for_update().get(pk=self.pk)
            if current.version != self.version or current.product_id != product.pk:
                raise ValidationError("اطلاعات تخفیف تغییر کرده است.")
        for bound in (self.starts_at, self.ends_at):
            if bound is not None and timezone.is_naive(bound):
                raise ValidationError("زمان تخفیف باید منطقه زمانی داشته باشد.")
        self.full_clean()
        if not creating:
            if current.percent != self.percent:
                raise ValidationError("برای تغییر درصد، تخفیف جدید ایجاد کنید.")
            if current.quota != self.quota or current.customer_limit != self.customer_limit:
                self._validate_usage()
        for limit in (self.quota, self.customer_limit):
            if limit is not None and limit % product.quantity_step:
                raise ValidationError("سقف تخفیف باید مضربی از گام فروش باشد.")
        if not self.paused:
            others = product.offers.filter(paused=False).exclude(pk=self.pk)
            if self.starts_at:
                others = others.filter(models.Q(ends_at=None) | models.Q(ends_at__gt=self.starts_at))
            if self.ends_at:
                others = others.filter(models.Q(starts_at=None) | models.Q(starts_at__lt=self.ends_at))
            if others.exists():
                raise ValidationError("این بازه با تخفیف دیگری هم‌پوشانی دارد.")
        if not self._state.adding:
            self.version += 1
        super().save(*args, **kwargs)
        OfferRevision.objects.create(
            offer=self, actor=actor, version=self.version, copied_from=copied_from,
            terms={key: getattr(self, key) for key in (
                "percent", "quota", "customer_limit", "starts_at", "ends_at", "paused",
            )},
        )

    def _validate_usage(self):
        # The offer lock also serializes allocation transitions. Consuming a hold
        # changes its state but does not reduce the amount charged to the quota.
        used = models.Sum(models.Case(
            models.When(transition="hold", then=models.F("quantity")),
            models.When(transition__in=["release", "reverse"], then=-models.F("quantity")),
            output_field=models.DecimalField(),
        ), default=0)
        if self.events.aggregate(total=used)["total"] > self.quota:
            raise ValidationError("سقف تخفیف از مجموع فروش و رزرو کمتر است.")
        if self.customer_limit is not None and self.events.values("customer_id").annotate(
            total=used,
        ).filter(total__gt=self.customer_limit).exists():
            raise ValidationError("سقف مشتری از مجموع فروش و رزرو او کمتر است.")


class OfferRevision(models.Model):
    offer = models.ForeignKey(ProductOffer, on_delete=models.PROTECT, related_name="revisions")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    copied_from = models.ForeignKey("self", null=True, on_delete=models.PROTECT)
    version = models.PositiveIntegerField()
    terms = models.JSONField(encoder=DjangoJSONEncoder)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        constraints = [
            models.UniqueConstraint(fields=["offer", "version"], name="unique_offer_revision"),
        ]
