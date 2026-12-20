from dataclasses import dataclass
from decimal import Decimal
from secrets import token_urlsafe
from uuid import NAMESPACE_URL, UUID, uuid5

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor

from accounts import models as accounts_models
from cart import models as cart_models
from cart.management.demo_attributes import seed_attributes
from catalog.management.demo_photos import photo_for
from catalog import actions as catalog_actions
from catalog import models as catalog_models
from catalog import repositories as catalog_repositories


@dataclass(frozen=True)
class DemoProduct:
    code: str
    name: str
    category: str
    price_toman: int
    unit: str
    image: str = ""
    is_orderable: bool = True


PRODUCTS = (
    DemoProduct("BEANS", "دانه قهوه ترکیبی اسپرسو", "beans", 420_000, "kg", "demo-catalog-beans.webp"),
    DemoProduct("SYRUP", "سیروپ وانیل", "syrups", 180_000, "liter", "demo-catalog-syrup.webp"),
    DemoProduct("CUPS", "بسته لیوان کاغذی", "cups", 210_000, "pack", "demo-catalog-cups.webp"),
    DemoProduct("LIDS", "بسته درپوش لیوان", "cups", 95_000, "pack", is_orderable=False),
    DemoProduct("ARCHIVED", "نمونه قهوه بایگانی‌شده", "archived", 270_000, "pack"),
    DemoProduct("MILK", "شیر پرچرب باریستا", "dairy/1", 68_000, "liter", "categories/dairy.jpg"),
    DemoProduct("CROISSANT", "کروسان کره‌ای کلاسیک", "bakery/1", 79_000, "piece", "categories/bakery.jpg"),
    DemoProduct("FRUIT", "سبد میوه فصل", "fresh/1", 195_000, "kg", "categories/fresh.jpg"),
    DemoProduct("MEAT", "فیله گوساله", "protein/2", 870_000, "kg", "categories/protein.jpg"),
    DemoProduct("SPICE", "ادویه ترکیبی مخصوص پاستا", "nuts/3", 340_000, "kg", "categories/nuts.jpg"),
    DemoProduct("PASTA", "پاستا پنه ایتالیایی", "food/3", 145_000, "kg", "categories/food.jpg"),
    DemoProduct("CLEANER", "مایع ظرفشویی لیمویی", "cleaning/1", 85_000, "liter", "categories/cleaning.jpg"),
    DemoProduct("ARABICA", "دانه قهوه عربیکا برزیل", "beans", 890_000, "kg", "storefront-beans.webp"),
    DemoProduct("CARAMEL", "سیروپ کارامل", "syrups", 215_000, "liter", "ingredients.webp"),
    DemoProduct("GROUND", "قهوه آسیاب‌شده فرانسه", "coffee/2", 620_000, "kg", "coffee.webp"),
)


def demo_id(key: str) -> UUID:
    return uuid5(NAMESPACE_URL, f"coffee-web/demo/{key}")


class Command(BaseCommand):
    help = "Create repeatable development data for accounts, catalog, and cart."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("--catalog-only", action="store_true", help="Seed only categories and products.")

    def handle(self, *args: object, catalog_only: bool, **options: object) -> None:
        if not settings.DEBUG:
            raise CommandError("seed_demo is available only in the development environment (DEBUG=True).")
        executor = MigrationExecutor(connection)
        if executor.migration_plan(executor.loader.graph.leaf_nodes()):
            raise CommandError(
                "Apply pending migrations before seeding: docker compose exec web python manage.py migrate"
            )
        with transaction.atomic():
            catalog_repositories.LockCategoryHierarchyRepository()
            products = self.seed_catalog()
            credentials = self.seed_customers(products) if not catalog_only else []
        self.stdout.write(self.style.SUCCESS("Demo catalog is ready. Existing records were kept."))
        for mobile, password in credentials:
            self.stdout.write(f"Demo customer {mobile} | one-time disclosure of generated password: {password}")
        if not catalog_only:
            self.stdout.write("Demo customers: 09000000001 (ready cart), 09000000002 (review cart).")

    def get_category(
        self, key: str, name: str, sort_order: int,
        parent: catalog_models.CategoryModel | None = None, *, is_active: bool = True,
    ) -> catalog_models.CategoryModel:
        pk = demo_id(f"category/{key}")
        category = catalog_repositories.GetCategoryRepository(pk)
        if category is None:
            category = catalog_models.CategoryModel(
                pk=pk, name=name, parent=parent, sort_order=sort_order, is_active=is_active,
            )
            catalog_actions.SaveCategoryAction(category)
        return category

    def seed_catalog(self) -> dict[str, catalog_models.ProductModel]:
        roots = {
            "coffee": self.get_category("coffee", "قهوه", 10),
            "ingredients": self.get_category("ingredients", "نوشیدنی و بار", 30),
            "supplies": self.get_category("supplies", "ظروف و ملزومات", 90),
        }
        categories = {
            "beans": self.get_category("beans", "دانه قهوه", 10, roots["coffee"]),
            "syrups": self.get_category("syrups", "سیروپ", 10, roots["ingredients"]),
            "cups": self.get_category("cups", "ظروف یک‌بارمصرف", 10, roots["supplies"]),
            "archived": self.get_category("archived", "بایگانی نمونه", 40, is_active=False),
        }
        products = {}
        for sample in PRODUCTS:
            if sample.category not in categories:
                category = catalog_repositories.GetCategoryRepository(demo_id(f"category/{sample.category}"))
                if category is None:
                    self.stdout.write(self.style.WARNING(f"Skipping {sample.code}: default category missing."))
                    continue
                categories[sample.category] = category
            pk = demo_id(f"product/{sample.code}")
            product = catalog_models.ProductModel.objects.filter(pk=pk).first()
            if product is None:
                sku = f"DEMO-{sample.code}"
                if catalog_models.ProductModel.objects.filter(sku=sku).exists():
                    raise CommandError(f"SKU {sku} already belongs to a different product.")
                is_weight = sample.unit == "kg"
                product = catalog_models.ProductModel(
                    pk=pk, sku=sku, name=sample.name, category=categories[sample.category],
                    sale_price_toman=sample.price_toman, unit=sample.unit,
                    unit_quantity=Decimal("50") if sample.unit == "pack" else Decimal("1"),
                    min_order_quantity=Decimal("0.5") if is_weight else Decimal("1"),
                    quantity_step=Decimal("0.25") if is_weight else Decimal("1"),
                    is_orderable=sample.is_orderable,
                )
                catalog_actions.SaveProductAction(product)
                if sample.image:
                    self.add_image(product, sample.image)
            if product.category_id == categories[sample.category].pk:
                seed_attributes(product, sample.code)
            products[sample.code] = product
        return products

    def add_image(self, product: catalog_models.ProductModel, asset: str) -> None:
        image = catalog_models.ProductImageModel(product=product, alt_text=product.name, is_primary=True)
        storage = image.image.storage
        filename = f"products/demo/{product.pk}.{asset.rsplit('.', 1)[-1]}"
        photo = photo_for(product.sku)
        if photo:
            filename = f"products/demo/photos/{product.pk}.webp"
        if not storage.exists(filename):
            with (photo or settings.BASE_DIR / "static" / "landing" / asset).open("rb") as source:
                filename = storage.save(filename, File(source))
        image.image = filename
        image.save()

    def seed_customers(self, products: dict[str, catalog_models.ProductModel]) -> list[tuple[str, str]]:
        customers = (
            ("ready", "09000000001", "مشتری نمونه سبد آماده", (("BEANS", "2", None),)),
            ("review", "09000000002", "مشتری نمونه نیازمند بررسی", (
                ("SYRUP", "1", 150_000),
                ("LIDS", "1", None),
                ("ARCHIVED", "1", None),
                ("BEANS", "0.6", None),
            )),
        )
        credentials = []
        cart_models.CartSettingsModel.objects.get_or_create(pk=1, defaults={"minimum_order_amount": 500_000})
        for key, mobile, full_name, lines in customers:
            pk = demo_id(f"customer/{key}")
            user = accounts_models.UserModel.objects.filter(pk=pk).first()
            if user is None:
                canonical_mobile = accounts_models.normalize_mobile_number(mobile)
                if accounts_models.UserModel.objects.filter(mobile=canonical_mobile).exists():
                    raise CommandError(f"Demo mobile {mobile} already belongs to a different account.")
                password = token_urlsafe(18)
                user = accounts_models.UserModel(pk=pk, mobile=canonical_mobile, full_name=full_name)
                user.set_password(password)
                user.save()
                credentials.append((mobile, password))
            if user.is_staff or user.is_superuser:
                raise CommandError(f"Demo account {mobile} has elevated access.")
            cart, created = cart_models.CartModel.objects.get_or_create(customer=user)
            if created:
                for code, quantity, previous_price in lines:
                    product = products[code]
                    cart_models.CartLineModel.objects.create(
                        cart=cart, product=product, quantity=Decimal(quantity),
                        confirmed_unit_price_toman=(
                            previous_price if previous_price is not None else product.sale_price_toman
                        ),
                    )
        return credentials
