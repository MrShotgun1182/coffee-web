from decimal import Decimal
from types import SimpleNamespace

from django.test import SimpleTestCase, TestCase

from cart.services.product_discount import PricePortion
from catalog.models import ProductModel, ProductOffer
from .benefits import cart_benefits, compare_benefits, distribute
from .models import RewardHold
from .rewards import balance
from .test_rewards import RewardFixture


class SplitTests(SimpleTestCase):
    def test_equal_or_better_points_win(self):
        parts = {("beans", 0): PricePortion(Decimal(1), 100000, 10000)}
        for count in (20, 30):
            result = compare_benefits(parts, points=count, value=500)
            self.assertEqual(result["beans", 0].source, "points")
            self.assertEqual(result["beans", 0].discount, count * 500)
        self.assertEqual(compare_benefits(parts, points=19, value=500)["beans", 0].points, 0)

    def test_stable_remainders_and_minimum_payable(self):
        self.assertEqual(distribute(1, {"b": 1, "a": 1}), {"a": 1, "b": 0})
        plan = compare_benefits({("a", 0): PricePortion(Decimal(1), 10)}, points=20)
        self.assertEqual(plan["a", 0].discount, 9)


class BenefitTests(RewardFixture, TestCase):
    def setUp(self):
        super().setUp()
        self.earn()
        self.product_obj = ProductModel.objects.get(pk=self.product)
        self.promo = ProductOffer.objects.create(product=self.product_obj, quota=3, percent=30)

    def quote(self, price, use=True):
        self.product_obj.sale_price_toman = Decimal(price)
        line = SimpleNamespace(product=self.product_obj, product_id=self.product_obj.pk, quantity=Decimal(5))
        cart = SimpleNamespace(rows=[SimpleNamespace(line=line, amount_toman=price * 5)], total_toman=price * 5)
        return cart_benefits(self.user, cart, use_rewards=use)

    def test_mixed_winners_limit_and_no_double_debit(self):
        for _ in range(2):
            plan, reward, _ = self.quote(20000)
            self.assertEqual(plan["beans", 0].source, "offer")
            self.assertEqual(plan["beans", 0].discount, 18000)
            self.assertEqual(plan["beans", 1].source, "points")
            self.assertEqual(reward["points"], 20)
            self.assertEqual(reward["discount"], 10000)
        self.assertEqual(balance(self.campaign, self.user), 50)
        self.assertFalse(RewardHold.objects.exists())
        self.assertFalse(self.promo.events.exists())

    def test_opt_out_minimum_and_expiry(self):
        self.assertIsNone(self.quote(20000, False)[1])
        self.assertIsNone(self.quote(19000)[1])
        self.now.return_value = self.campaign.expires_at
        self.assertIsNone(self.quote(20000)[1])

    def test_only_winning_points_can_be_reserved_once(self):
        from uuid import uuid4
        from .rewards import reserve

        _, reward, _ = self.quote(20000)
        attempt = uuid4()
        for _ in range(2):
            hold = reserve(self.user, reward["campaign"], attempt=attempt,
                           points=reward["points"], subtotal=100000)
            self.assertEqual(hold.discount, 10000)
        self.assertEqual(RewardHold.objects.count(), 1)
        self.assertEqual(balance(self.campaign, self.user), 30)
