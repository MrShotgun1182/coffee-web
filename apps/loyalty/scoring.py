from collections import defaultdict
from datetime import timedelta
from zoneinfo import ZoneInfo

from django.db import transaction

from orders.models import OrderModel
from .models import Contribution, Enrollment, MissionCompletion
from .referrals import invitation_counts


def delivery_time(order):
    if order.status == OrderModel.Status.DELIVERED and order.payment_status == OrderModel.PaymentStatus.PAID:
        return order.fulfillment_transitions.filter(new_status=order.status).values_list(
            "recorded_at", flat=True
        ).first()


def merchandise(order):
    resolution = order.shortage_resolutions.first()
    lines = {line.original_item_id: line for line in resolution.lines.all()} if resolution else {}
    products, categories = set(), set()
    gross = final = 0
    for item in order.items.all():
        gross += int(item.amount_toman)
        line = lines.get(item.pk)
        value = int(line.final_amount_toman if line else item.amount_toman)
        final += value + (int(line.substitute_total_toman) if line else 0)
        if value:
            product = item.purchased_product or str(item.product_id or "")
            if product:
                products.add(product)
            if item.purchased_category:
                categories.add(item.purchased_category)
    # A return settles an existing shortage. Never subtract both from the original amount.
    returned = sum(map(int, order.manual_returns.values_list("amount_toman", flat=True)))
    if resolution:
        final = min(final, int(resolution.final_total_toman))
    net = max(0, min(final, min(gross, int(order.total_toman)) - returned))
    return dict(net_toman=net, products=sorted(products), categories=sorted(categories))


@transaction.atomic
def reconcile(order_id):
    order = OrderModel.objects.select_for_update().get(pk=order_id)
    from .settlement import flag_changes
    from .rewards import reconcile_rewards
    from .checkout import restore_expired

    update_contribution(order)
    reconcile_rewards(order)
    restore_expired(order)
    flag_changes(order.customer_id)


def update_contribution(order):
    delivered = delivery_time(order)
    existing = Contribution.objects.filter(order=order)
    old = existing.values_list("enrollment_id", flat=True).first()
    target = None
    if delivered:
        target = Enrollment.objects.filter(
            profile__user_id=order.customer_id, approved_at__lte=delivered,
            season__starts_at__lte=delivered, season__ends_at__gt=delivered,
            season__published_at__lte=delivered,
        ).values_list("pk", flat=True).first()
    if not (old or target):
        return
    entries = list(Enrollment.objects.select_for_update().filter(pk__in=[old, target]).order_by("pk"))
    values = merchandise(order) if target else None
    if values and values["net_toman"]:
        Contribution.objects.update_or_create(
            order=order, defaults=dict(enrollment_id=target, delivered_at=delivered, **values)
        )
    else:
        existing.delete()
    for entry in entries:
        _, _, _, _, completed = activity(entry)
        entry.completions.exclude(mission_index__in=completed).delete()
        MissionCompletion.objects.bulk_create(
            [MissionCompletion(enrollment=entry, mission_index=i) for i in completed],
            ignore_conflicts=True,
        )


def week_number(start, delivered):
    tehran = ZoneInfo("Asia/Tehran")
    first = start.astimezone(tehran).date()
    saturday = first - timedelta(days=(first.weekday() - 5) % 7)
    return 1 + (delivered.astimezone(tehran).date() - saturday).days // 7


def activity(entry):
    weekly = defaultdict(int)
    by_week = defaultdict(set)
    products, categories = set(), set()
    season = entry.season
    for row in entry.contributions.all():
        week = week_number(season.starts_at, row.delivered_at)
        weekly[week] += int(row.net_toman)
        by_week[week].update(row.categories)
        products.update(row.products)
        categories.update(row.categories)
    active = {w for w, total in weekly.items() if total >= season.snapshot["weekly_minimum"]}
    completed = {
        i for i, mission in enumerate(season.snapshot["missions"])
        if len(by_week[mission["week"]]) >= mission["categories"]
    }
    return dict(weekly), active, products, categories, completed


def progress(entry):
    policy = entry.season.snapshot
    rules = policy["rules"]
    weekly, active, products, categories, completed = activity(entry)
    total = sum(weekly.values())
    if products:
        earlier = OrderModel.objects.filter(
            customer_id=entry.profile.user_id, status=OrderModel.Status.DELIVERED,
            payment_status=OrderModel.PaymentStatus.PAID,
            fulfillment_transitions__recorded_at__lt=entry.approved_at,
        ).distinct().prefetch_related("items", "shortage_resolutions__lines")
        for order in earlier:
            delivered = delivery_time(order)
            if delivered and delivered < entry.approved_at:
                past = merchandise(order)
                if past["net_toman"]:
                    products.difference_update(past["products"])
    streak = any(set(range(w, w + 4)) <= active for w in active)
    weeks = min(len(active), rules["week_limit"])
    components = {
        "referrals": min(invitation_counts(entry)["verified"], rules["referral_limit"]) * rules["referral_points"],
        "spend": min(total // rules["spend_unit"] * rules["spend_points"], rules["spend_cap"]),
        "first": rules["first_purchase"] if total else 0,
        "weeks": weeks * rules["weekly_points"],
        "streak": rules["streak_bonus"] if streak else 0,
        "categories": rules["category_bonus"] if len(categories) >= 3 else 0,
        "products": min(len(products), rules["product_limit"]) * rules["new_product_points"],
        "missions": min(sum(policy["missions"][i]["points"] for i in completed), rules["mission_cap"]),
    }
    return dict(points=sum(components.values()), components=components, weekly=weekly,
                active_weeks=weeks, completed=sorted(completed), net_toman=total)
