from datetime import datetime, time
from decimal import Decimal

from accounts.models import UserModel
from cart.actions import AddCartLineAction
from catalog.models import CategoryModel, ProductModel
from orders.models import DeliveryPolicyModel, DeliverySlotModel
from orders.services.delivery_service import TEHRAN


NOW = datetime(2026, 12, 6, 19, 59, tzinfo=TEHRAN)
ADDRESS = "تهران، نشانی نمونه"


def CreateCheckoutFixture():
    customer = UserModel.objects.create_user("09123456789")
    product = ProductModel.objects.create(
        category=CategoryModel.objects.create(name="Coffee"),
        sku="COFFEE", name="قهوهٔ نمونه", unit=ProductModel.Unit.KG, unit_quantity=1,
        min_order_quantity=Decimal("0.5"), quantity_step=Decimal("0.5"),
        sale_price_toman=25001,
    )
    AddCartLineAction(customer.pk, product.pk, Decimal("0.5"))
    policy = DeliveryPolicyModel.objects.create(service_weekdays=[0], coverage_notice="تحویل در منطقهٔ نمونه")
    slot = DeliverySlotModel.objects.create(label="صبح", start_time=time(8), end_time=time(10))
    return customer, product, policy, slot
