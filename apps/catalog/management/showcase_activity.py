"""Small, development-only customer journeys for the presentation catalog."""
from io import BytesIO
from secrets import token_urlsafe
from uuid import NAMESPACE_URL, uuid5

import jdatetime
from PIL import Image, ImageDraw
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.utils import timezone

from accounts.models import CafeProfileModel, ProductSuggestionModel, PurchaseFeedbackModel, UserModel
from cart.models import CartLineModel, CartModel, CartSettingsModel
from catalog.models import Favorite, ProductOffer
from loyalty.models import Enrollment, GrantWindow, RewardCampaign, Season
from loyalty.scoring import reconcile
from orders.models import (
    BankTransferSettingsModel, DeliverySlotModel, FulfillmentTransitionModel, InvoiceModel,
    OrderItemModel, OrderModel, PriceAllocation, ReceiptModel,
)
from orders.receipt_storage import GetReceiptStorage
from orders.services.delivery_service import TEHRAN


def showcase_id(key):
    return uuid5(NAMESPACE_URL, f"coffee-web/showcase/{key}")


def seed_league(today, products):
    month = jdatetime.date.fromgregorian(date=today)
    if Season.objects.filter(year=month.year, month=month.month).exists():
        return None
    season = Season(
        year=month.year, month=month.month, weekly_minimum=500000, referral_minimum=1000000,
        minimum_participants=3, prizes=[300000, 200000, 100000], prize_budget=600000,
        missions=[{"week": 1, "categories": 2, "points": 50}],
        published_at=timezone.now(),
    )
    season.snapshot = season.policy()
    season.save()
    campaign = RewardCampaign.objects.create(
        season=season, budget=3000000, spend_unit=100000, point_value=1000,
        eligible_products=[str(p.pk) for p in products], minimum_order=500000,
        max_percent=20, expires_at=season.ends_at, enabled=True,
    )
    GrantWindow.objects.create(campaign=campaign, start=season.published_at)
    return season


def seed_purchase(user, product, actor, bank, slot, today, quantity):
    total = product.sale_price_toman * quantity
    order = OrderModel.objects.create(
        customer=user, checkout_attempt=showcase_id(f"checkout/{user.pk}"),
        delivery_address="تهران، خیابان نمونه، " + user.cafe_profile.name,
        delivery_date=today, delivery_slot=slot, delivery_window_label=slot.label,
        delivery_window_start=slot.start_time, delivery_window_end=slot.end_time,
        bank_destination=bank.snapshot(), total_toman=total,
        status=OrderModel.Status.DELIVERED, payment_status=OrderModel.PaymentStatus.PAID,
    )
    item = OrderItemModel.objects.create(
        order=order, product=product, product_name=product.name, sku=product.sku,
        purchased_category=str(product.category_id), purchased_product=str(product.pk),
        unit=product.unit, unit_quantity=product.unit_quantity, quantity=quantity,
        unit_price_toman=product.sale_price_toman, amount_toman=total,
    )
    PriceAllocation.objects.create(
        item=item, source="regular", unit=product.unit, quantity=quantity,
        base_price=product.sale_price_toman, gross=total, discount=0, net=total,
    )
    image = Image.new("RGB", (560, 220), "white")
    ImageDraw.Draw(image).multiline_text(
        (25, 30), f"DEMO ONLY - NO TRANSFER\nOrder {order.number}\n{total:,} TOMAN",
        fill="black", font_size=20, spacing=18,
    )
    buffer = BytesIO()
    image.save(buffer, "PNG")
    key = GetReceiptStorage().save(f"{order.pk.hex}.png", ContentFile(buffer.getvalue()))
    now = timezone.now()
    ReceiptModel.objects.create(
        order=order, image_key=key, submitted_at=now, reviewed_at=now, reviewed_by=actor,
        status=ReceiptModel.Status.APPROVED,
    )
    InvoiceModel.objects.create(order=order, total_toman=total, issued_at=now)
    states = OrderModel.Status
    previous = states.READY_FOR_SOURCING
    for status in (states.SOURCING, states.OUT_FOR_DELIVERY, states.DELIVERED):
        FulfillmentTransitionModel.objects.create(
            order=order, previous_status=previous, new_status=status, actor=actor,
        )
        previous = status
    PurchaseFeedbackModel.objects.create(order=order, text=f"بسته‌بندی {product.name} سالم بود.")
    reconcile(order.pk)


def seed_activity(products, stdout):
    samples = (
        ("سارا روشن", "کافه نارون", "شیر جو دوسر"),
        ("آراد بهار", "کافه باران", "فیلتر کاغذی قهوه"),
        ("نیلوفر مهر", "کافه سپید", "پودر ماچا"),
    )
    for product, percent in zip(products[:3], (10, 15, 20)):
        if not product.offers.exists():
            ProductOffer.objects.create(product=product, percent=percent, quota=60, customer_limit=6)
    call_command("seed_delivery", stdout=stdout)
    slot = DeliverySlotModel.objects.filter(is_active=True).first()
    if not slot:
        raise CommandError("Enable a delivery slot before seeding showcase orders.")
    bank, _ = BankTransferSettingsModel.objects.get_or_create(pk=1, defaults={
        "bank_name": "آزمایشی – واریز نکنید", "account_holder": "دموی کافه",
        "destination": "0" * 16, "support_phone": "09000000000",
    })
    CartSettingsModel.objects.get_or_create(pk=1, defaults={"minimum_order_amount": 500000})
    reviewer_id = showcase_id("reviewer")
    if UserModel.objects.filter(mobile="+989000000090").exclude(pk=reviewer_id).exists():
        raise CommandError("Showcase reviewer mobile already in use.")
    actor, _ = UserModel.objects.get_or_create(pk=reviewer_id, defaults={
        "mobile": "+989000000090", "full_name": "بازبین نمونه", "is_active": False, "password": "!",
    })
    if actor.is_active or actor.has_usable_password():
        raise CommandError("Expected an inactive showcase reviewer without a usable password.")
    today = timezone.localdate(timezone=TEHRAN)
    season = seed_league(today, products[3:6])
    credentials = []
    for index, (name, cafe, suggestion) in enumerate(samples):
        mobile = f"0900000009{index + 1}"
        pk = showcase_id(mobile)
        user = UserModel.objects.filter(pk=pk).first()
        created = user is None
        if created:
            if UserModel.objects.filter(mobile="+98" + mobile[1:]).exists():
                raise CommandError(f"Showcase mobile already in use: {mobile}")
            user = UserModel(pk=pk, mobile="+98" + mobile[1:], full_name=name)
            password = token_urlsafe(18)
            user.set_password(password)
            user.save()
            credentials.append((mobile, password))
            profile = CafeProfileModel.objects.create(user=user, name=cafe, mobile=user.mobile)
        elif user.is_staff or user.is_superuser or not hasattr(user, "cafe_profile"):
            raise CommandError(f"Unexpected showcase account: {mobile}")
        else:
            profile = user.cafe_profile
        if season:
            Enrollment.objects.create(
                season=season, profile=profile, approved_at=timezone.now(),
                cafe_key=f"demo-{index}", show_name=True,
            )
        if not created:
            continue
        ProductSuggestionModel.objects.create(customer=user, text=suggestion)
        cart = CartModel.objects.create(customer=user)
        for product in products[index:index + 3]:
            Favorite.objects.create(owner=user, product=product)
            CartLineModel.objects.create(
                cart=cart, product=product, quantity=product.min_order_quantity,
                confirmed_unit_price_toman=product.sale_price_toman,
            )
        seed_purchase(user, products[index + 3], actor, bank, slot, today, index + 2)
    return credentials
