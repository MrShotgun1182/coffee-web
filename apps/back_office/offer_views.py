from zoneinfo import ZoneInfo

import jdatetime
from django import forms
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import override
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from catalog.models import ProductModel, ProductOffer
from catalog.services.offers import copy_offer, create_offer, edit_offer
from .offer_reports import offer_report
from .staff import RenderStaffPage, active_staff_required

TEHRAN = ZoneInfo("Asia/Tehran")


class LocalDate(forms.CharField):
    def prepare_value(self, value):
        if hasattr(value, "astimezone"):
            return jdatetime.datetime.fromgregorian(datetime=value.astimezone(TEHRAN)).strftime("%Y/%m/%d %H:%M")
        return value

    def clean(self, value):
        if hasattr(value, "astimezone"):
            return value
        value = super().clean(value)
        if not value:
            return None
        try:
            day, clock = value.split()
            year, month, day = map(int, day.split("/"))
            hour, minute = map(int, clock.split(":"))
            return jdatetime.datetime(year, month, day, hour, minute).togregorian().replace(tzinfo=TEHRAN)
        except (ValueError, OverflowError):
            raise ValidationError("تاریخ شمسی و ساعت را مانند ۱۴۰۵/۱۰/۱۲ ۲۳:۰۰ وارد کنید.")


class OfferForm(forms.Form):
    product = forms.ModelChoiceField(queryset=ProductModel.objects.order_by("name"), label="محصول")
    percent = forms.DecimalField(label="درصد تخفیف", min_value=1, max_value=99, decimal_places=2)
    quota = forms.DecimalField(label="سقف کل", decimal_places=3, max_digits=18)
    customer_limit = forms.DecimalField(label="سقف هر مشتری", decimal_places=3, max_digits=18, required=False)
    starts_at = LocalDate(label="شروع به وقت تهران", required=False)
    ends_at = LocalDate(label="پایان به وقت تهران", required=False)
    paused = forms.BooleanField(label="توقف تخفیف", required=False)
    version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def __init__(self, data, source, copying):
        initial = {}
        if source:
            initial = {key: getattr(source, key) for key in self.base_fields}
            if copying:
                initial.update(quota=None, starts_at=None, ends_at=None, paused=False)
        super().__init__(data, initial=initial)
        if source:
            locked = ("product", "percent") if copying else ("product", "percent", "starts_at")
            for field in locked:
                self.fields[field].disabled = True
            self.fields["version"].required = True
        if copying:
            self.fields["confirm"] = forms.BooleanField(label="سقف و بازهٔ زمانی جدید را تأیید می‌کنم.")

    def persist(self, actor, source, copying):
        data = self.cleaned_data.copy()
        version = data.pop("version")
        if not source:
            return create_offer(actor, **data)
        data.pop("product")
        data.pop("percent")
        if copying:
            data.pop("confirm")
            return copy_offer(actor, source.pk, version=version, **data)
        data.pop("starts_at")
        return edit_offer(actor, source.pk, version=version, **data)


@never_cache
@active_staff_required
@require_http_methods(["GET", "POST"])
def offers(request, pk=None, copying=False):
    source = get_object_or_404(ProductOffer.objects.select_related("product"), pk=pk) if pk else None
    with override("fa"):
        form = OfferForm(request.POST if request.method == "POST" else None, source, copying)
        if form.is_valid():
            try:
                saved = form.persist(request.user, source, copying)
            except ValidationError as error:
                for message in error.messages:
                    form.add_error(None, message)
            else:
                return redirect("back_office:offer_edit", pk=saved.pk)
        return RenderStaffPage(request, "back_office/offers.html", "offers", {
            "form": form, "source": source, "copying": copying,
            "history": source.revisions.select_related("actor") if source and not copying else [],
            "offers": ProductOffer.objects.select_related("product").order_by("-pk"),
        })


@never_cache
@active_staff_required
@require_safe
def report(request, pk):
    source = get_object_or_404(ProductOffer.objects.select_related("product"), pk=pk)
    return RenderStaffPage(request, "back_office/offer_report.html", "offers", {
        "source": source, **offer_report(request.user, source),
    })
