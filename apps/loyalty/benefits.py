"""Compare eligible whole-point redemption with limited product prices."""
from dataclasses import dataclass

from cart.services.product_discount import PricePortion
from .checkout import offer
from .models import RewardCampaign


@dataclass(frozen=True)
class Benefit:
    portion: PricePortion
    source: str
    discount: int
    points: int = 0


def distribute(total, weights):
    """Integer largest remainders with stable (SKU, portion index) ties."""
    denominator = sum(weights.values())
    if not denominator:
        return dict.fromkeys(weights, 0)
    shares = {key: divmod(total * amount, denominator) for key, amount in weights.items()}
    ranked = sorted(shares, key=lambda key: (-shares[key][1], key))
    result = {key: share for key, (share, _) in shares.items()}
    for key in ranked[:total - sum(result.values())]:
        result[key] += 1
    return result


def compare_benefits(parts, *, points=0, value=1, max_percent=100):
    """Return one benefit per (SKU, portion index), without reserving either balance."""
    gross = sum(part.gross_toman for part in parts.values())
    promotional = {key for key, part in parts.items() if part.savings_toman}

    def split(winners, available):
        weights = {key: part.gross_toman for key, part in parts.items() if key not in winners}
        savings = sum(parts[key].savings_toman for key in winners)
        cap = min(gross - savings - 1, sum(weights.values()) * max_percent // 100)
        count = min(available, max(0, cap // value))
        money = distribute(count * value, weights)
        units = distribute(count, money)
        result = {}
        for key, part in parts.items():
            if key in winners:
                result[key] = Benefit(part, "offer", part.savings_toman)
            elif money[key]:
                result[key] = Benefit(part, "points", money[key], units[key])
            else:
                result[key] = Benefit(part, "regular", 0)
        return result

    product_only = split(promotional, 0)
    if not points:
        return product_only
    winners = set()
    current = split(winners, points)
    candidates = [product_only, current]
    while True:
        better = {key for key in promotional - winners
                  if parts[key].savings_toman > current[key].discount}
        if not better:
            break
        winners.update(better)
        current = split(winners, points)
        candidates.append(current)

    def score(plan):
        return (sum(b.discount for b in plan.values()), sum(b.points for b in plan.values()),
                -sum(b.source == "offer" for b in plan.values()))

    return max(candidates, key=score)


def quote_benefits(customer, cart, portions, *, use_rewards):
    """Use the existing campaign eligibility, expiry, minimum and balance checks."""
    parts = {(sku, index): part for sku, line in portions.items() for index, part in enumerate(line)}
    expected = {row.line.product.sku: (row.line.quantity, int(row.amount_toman)) for row in cart.rows}
    actual = {sku: (sum(p.quantity for p in line), sum(p.gross_toman for p in line))
              for sku, line in portions.items()}
    if expected != actual:
        raise ValueError("Portions must match the cart.")
    quote = offer(customer, cart) if use_rewards else None
    if not quote:
        return compare_benefits(parts), None
    campaign = RewardCampaign.objects.get(pk=quote["campaign"])
    plan = compare_benefits(parts, points=quote["points"], value=campaign.point_value,
                            max_percent=campaign.max_percent)
    count = sum(b.points for b in plan.values())
    return plan, dict(quote, points=count, discount=count * campaign.point_value) if count else None


def cart_benefits(customer, cart, *, use_rewards):
    """Read-only calculation. Call again under checkout locks before reserving."""
    from django.utils import timezone
    from cart.services.product_discount import quote_product_discount
    from catalog.models import ProductOffer
    from orders.services.allocation import remaining

    now = timezone.now()
    products = [row.line.product_id for row in cart.rows]
    offers = {item.product_id: item for item in ProductOffer.objects.filter(
        product_id__in=products, paused=False,
    ) if item.scheduled_at(now)}
    portions = {}
    applicable = {}
    for row in cart.rows:
        product = row.line.product
        quantity = row.line.quantity
        promotion = offers.get(product.pk)
        if not promotion:
            portions[product.sku] = (PricePortion(quantity, int(row.amount_toman)),)
            continue
        shared, personal = remaining(promotion, customer.pk)
        line = quote_product_discount(product, quantity, percent=promotion.percent,
                                      shared_remaining=shared, personal_remaining=personal)
        portions[product.sku] = line
        if line[0].savings_toman:
            applicable[product.sku] = promotion
    plan, reward = quote_benefits(customer, cart, portions, use_rewards=use_rewards)
    return plan, reward, applicable
