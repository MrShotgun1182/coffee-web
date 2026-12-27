from decimal import Decimal as D

from django.test import SimpleTestCase

from cart.services.product_discount import PricePortion, quote_product_discount
from catalog.models import ProductModel


class DiscountQuoteTests(SimpleTestCase):
    def setUp(self):
        self.product = ProductModel(unit="pack", sale_price_toman=D(500000))

    def test_five_boxes_and_price_change(self):
        def quote():
            return quote_product_discount(self.product, D(5), percent=D(20), shared_remaining=D(3))

        parts = quote()
        self.assertEqual(parts, (PricePortion(D(3), 1500000, 300000), PricePortion(D(2), 1000000)))
        self.assertEqual(sum(p.payable_toman for p in parts), 2200000)
        self.product.sale_price_toman = D(100)
        self.assertEqual(quote()[0].payable_toman, 240)

    def test_weight_and_rounding(self):
        self.product.unit = "kg"
        self.product.quantity_step = D(".5")
        self.product.sale_price_toman = D(7)
        parts = quote_product_discount(self.product, D(1), percent=D("12.5"),
                                       shared_remaining=D(10), personal_remaining=D(".75"))
        self.assertEqual(parts, (PricePortion(D(".5"), 4, 1), PricePortion(D(".5"), 3)))
        with self.assertRaises(ValueError):
            quote_product_discount(self.product, D(".5"), percent=10, shared_remaining=D(2))

    def test_no_quota_or_zero_saving(self):
        self.product.sale_price_toman = D(1)
        for remaining in (D(0), D(1)):
            self.assertEqual(quote_product_discount(self.product, D(2), percent=1,
                                                    shared_remaining=remaining), (PricePortion(D(2), 2),))
