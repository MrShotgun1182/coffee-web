from django import forms
from django.core import signing
from django.utils import timezone

from orders.models import DeliverySlotModel, OrderModel, ReceiptModel, ShortageResolutionModel
from orders.models.fulfillment_model import FULFILLMENT_STATES
from orders.services.checkout_review_service import SlotDetailsService
from orders.services.delivery_service import TEHRAN


class OrderFilterForm(forms.Form):
    q = forms.CharField(label="شمارهٔ سفارش یا موبایل", max_length=50, required=False)
    payment = forms.ChoiceField(
        label="وضعیت پرداخت", choices=[("", "همه"), *OrderModel.PaymentStatus.choices], required=False,
    )
    date = forms.DateField(
        label="تاریخ تحویل", input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"), required=False,
    )
    queue = forms.ChoiceField(
        label="صف سفارش",
        choices=[
            ("", "همه"),
            *((state, state.label) for state in FULFILLMENT_STATES),
            (ShortageResolutionModel.Outcome.CANCELLED, "لغوشده"),
            (OrderModel.Status.NEEDS_COORDINATION, OrderModel.Status.NEEDS_COORDINATION.label),
        ],
        required=False,
    )


class ReceiptDecisionForm(forms.Form):
    decision = forms.ChoiceField(
        choices=[
            (ReceiptModel.Status.APPROVED, ReceiptModel.Status.APPROVED.label),
            (ReceiptModel.Status.REJECTED, ReceiptModel.Status.REJECTED.label),
        ],
        widget=forms.HiddenInput,
    )
    reason = forms.CharField(
        label="دلیل رد رسید", required=False, max_length=1000, widget=forms.Textarea(attrs={"rows": 2}),
    )

    def clean(self):
        data = super().clean()
        if data.get("decision") == ReceiptModel.Status.REJECTED and not data.get("reason"):
            self.add_error("reason", "دلیل رد رسید را وارد کنید.")
        return data


class DeliveryCoordinationForm(forms.Form):
    SALT = "back-office.delivery-coordination"
    date = forms.DateField(
        label="تاریخ جدید تحویل",
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
    slot = forms.UUIDField(label="بازهٔ تحویل", widget=forms.Select)
    note = forms.CharField(label="نتیجهٔ هماهنگی با مشتری", max_length=1000, widget=forms.Textarea(attrs={"rows": 3}))
    windows = forms.CharField(widget=forms.HiddenInput, max_length=100000)

    def __init__(self, *args, order_id, **kwargs):
        super().__init__(*args, **kwargs)
        self.order_id = order_id
        slots = list(DeliverySlotModel.objects.filter(is_active=True))
        self.fields["slot"].widget.choices = [
            ("", "انتخاب کنید"),
            *((slot.pk, f"{slot.label} | {slot.start_time:%H:%M} تا {slot.end_time:%H:%M}") for slot in slots),
        ]
        self.fields["date"].widget.attrs["min"] = timezone.localdate(timezone=TEHRAN).isoformat()
        self.initial["windows"] = signing.dumps({
            "order": str(order_id),
            "slots": {str(slot.pk): SlotDetailsService(slot) for slot in slots},
        }, salt=self.SALT, compress=True)

    def clean_windows(self):
        try:
            token = signing.loads(self.cleaned_data["windows"], salt=self.SALT)
        except signing.BadSignature as error:
            raise forms.ValidationError("فرم هماهنگی معتبر نیست. صفحه را دوباره باز کنید.") from error
        if token["order"] != str(self.order_id):
            raise forms.ValidationError("فرم هماهنگی معتبر نیست. صفحه را دوباره باز کنید.")
        return token["slots"]


class FulfillmentForm(forms.Form):
    expected_status = forms.ChoiceField(choices=OrderModel.Status.choices, widget=forms.HiddenInput)
    revision = forms.IntegerField(min_value=0, widget=forms.HiddenInput)
    target = forms.ChoiceField(choices=OrderModel.Status.choices, widget=forms.HiddenInput)
    reason = forms.CharField(
        label="دلیل اصلاح وضعیت", max_length=1000, required=False, widget=forms.Textarea(attrs={"rows": 2}),
    )


class ShortageRevisionForm(forms.Form):
    revision = forms.IntegerField(min_value=0, widget=forms.HiddenInput)
    return_revision = forms.IntegerField(min_value=0, widget=forms.HiddenInput)


class ShortageResolutionForm(ShortageRevisionForm):
    outcome = forms.ChoiceField(label="تصمیم مشتری", choices=ShortageResolutionModel.Outcome.choices)
    phone_agreement = forms.CharField(
        label="نتیجهٔ تماس و توافق مشتری", max_length=1000, widget=forms.Textarea(attrs={"rows": 3}),
    )


class ShortageLineForm(forms.Form):
    unavailable_quantity = forms.DecimalField(
        label="مقدار کسری", min_value=0, max_digits=18, decimal_places=3, required=False,
    )
    replaced_quantity = forms.DecimalField(
        label="مقدار جایگزین‌شده از کسری", min_value=0, max_digits=18, decimal_places=3, required=False,
    )
    substitute_name = forms.CharField(label="نام کالای جایگزین", max_length=255, required=False)
    substitute_unit = forms.CharField(label="واحد جایگزین", max_length=40, required=False)
    substitute_quantity = forms.DecimalField(
        label="مقدار کالای جایگزین", min_value=0, max_digits=18, decimal_places=3, required=False,
    )
    substitute_total_toman = forms.IntegerField(
        label="بهای کل جایگزین (تومان)", min_value=0, max_value=10**33 - 1, required=False,
    )

    def __init__(self, *args, item, prior_line=None, **kwargs):
        super().__init__(*args, prefix=f"item-{item.pk}", **kwargs)
        self.item = item
        self.fields["unavailable_quantity"].max_value = item.quantity
        self.fields["unavailable_quantity"].widget.attrs["max"] = format(item.quantity, "f")
        if prior_line:
            self.initial["unavailable_quantity"] = prior_line.unavailable_quantity
            if prior_line.substitute_name:
                for key in ("replaced_quantity", "substitute_name", "substitute_unit", "substitute_quantity",
                            "substitute_total_toman"):
                    self.initial[key] = getattr(prior_line, key)


class ManualReturnForm(ShortageRevisionForm):
    amount_toman = forms.IntegerField(label="مبلغ انتقال انجام‌شده (تومان)", min_value=1, max_value=10**40 - 1)
