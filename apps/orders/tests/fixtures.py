from datetime import datetime, time
from decimal import Decimal
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from accounts.models import UserModel
from cart.actions import AddCartLineAction
from catalog.models import CategoryModel, ProductModel
from orders.models import BankTransferSettingsModel, DeliveryPolicyModel, DeliverySlotModel
from orders.services.delivery_service import TEHRAN


NOW = datetime(2026, 12, 6, 19, 59, tzinfo=TEHRAN)
ADDRESS = "تهران، نشانی نمونه"


def CreateCheckoutFixture():
    BankTransferSettingsModel.objects.create(
        bank_name="Sample Bank", account_holder="Coffee House", destination="1111222233334444",
        support_phone="02100000000",
    )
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



def ReceiptImage(format_name="PNG"):
    data = BytesIO()
    Image.new("RGB", (16, 16), "white").save(data, format=format_name)
    return SimpleUploadedFile("receipt.txt", data.getvalue(), content_type="application/octet-stream")
