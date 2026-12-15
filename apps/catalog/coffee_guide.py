"""Static editorial content independent of the product inventory."""

from typing import NamedTuple


class Coffee(NamedTuple):
    slug: str
    fa: str
    en: str
    aliases: str = ""


COFFEES = (
    Coffee("espresso", "اسپرسو", "Espresso", "اسپرسو سینگل"),
    Coffee("latte", "لاته", "Latte", "کافه لاته"),
    Coffee("mocha", "موکا", "Mocha", "موچا"),
    Coffee("cappuccino", "کاپوچینو", "Cappuccino"),
    Coffee("americano", "آمریکانو", "Americano", "امریکانو"),
    Coffee("iced-latte", "آیس لاته", "Iced Latte", "لاته سرد"),
    Coffee("turkish", "قهوه ترک", "Turkish Coffee"),
    Coffee("cold-brew", "کلد برو", "Cold Brew", "سرددم"),
    Coffee("double-espresso", "دبل اسپرسو", "Double Espresso", "اسپرسو دوبل"),
    Coffee("caramel-macchiato", "کارامل ماکیاتو", "Caramel Macchiato"),
    Coffee("macchiato", "اسپرسو ماکیاتو", "Espresso Macchiato"),
    Coffee("flat-white", "فلت وایت", "Flat White"),
    Coffee("cortado", "کورتادو", "Cortado"),
    Coffee("iced-americano", "آیس آمریکانو", "Iced Americano", "آیس امریکانو"),
    Coffee("iced-mocha", "آیس موکا", "Iced Mocha", "موکا سرد"),
    Coffee("iced-caramel", "آیس کارامل ماکیاتو", "Iced Caramel Macchiato"),
)
