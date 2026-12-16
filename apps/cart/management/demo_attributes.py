"""Illustrative Persian specifications for the development catalog only."""

from uuid import NAMESPACE_URL, uuid5

from catalog.models import CategoryModel


# Each row has root fields, subcategory fields and product-specific details.
# The archived test product lives directly under a hidden root.
SPECS = {
    "BEANS": (
        {"خاستگاه": "برزیل و هند", "درجه برشته‌کاری": "متوسط رو به تیره"},
        {"ترکیب دانه": "۷۰٪ عربیکا، ۳۰٪ روبوستا"},
        {"یادداشت طعمی": "شکلات تلخ و فندق", "پیشنهاد دم‌آوری": "اسپرسو"},
    ),
    "ARABICA": (
        {"خاستگاه": "برزیل", "درجه برشته‌کاری": "متوسط"},
        {"ترکیب دانه": "۱۰۰٪ عربیکا"},
        {"منطقه کشت": "میناس گرایس", "فرآوری": "طبیعی"},
    ),
    "GROUND": (
        {"خاستگاه": "کلمبیا", "درجه برشته‌کاری": "متوسط"},
        {"اندازه آسیاب": "درشت"},
        {"ابزار پیشنهادی": "فرنچ پرس"},
    ),
    "SYRUP": (
        {"حجم": "۱ لیتر", "نوع بسته‌بندی": "بطری شیشه‌ای"},
        {"طعم": "وانیل", "پایه شیرین‌کننده": "شکر نیشکر"},
        {"پیشنهاد سرو": "لاته و آیس‌کافی", "مقدار پیشنهادی در هر لیوان": "۱۵ میلی‌لیتر"},
    ),
    "CARAMEL": (
        {"حجم": "۱ لیتر", "نوع بسته‌بندی": "بطری پلاستیکی"},
        {"طعم": "کارامل", "پایه شیرین‌کننده": "شکر"},
        {"رنگ سیروپ": "کهربایی"},
    ),
    "CUPS": (
        {"جنس": "کاغذ", "قطر دهانه": "۹۰ میلی‌متر"},
        {"تعداد در بسته": "۵۰ عدد"},
        {"گنجایش": "۳۶۰ میلی‌لیتر", "ساختار": "دوجداره"},
    ),
    "LIDS": (
        {"جنس": "پلی‌پروپیلن", "قطر دهانه": "۹۰ میلی‌متر"},
        {"تعداد در بسته": "۵۰ عدد"},
        {"نوع درپوش": "آسان‌نوش", "رنگ": "مشکی"},
    ),
    "MILK": (
        {"نوع بسته‌بندی": "پاکت یک لیتری"},
        {"درصد چربی": "۳٫۵٪"},
        {"کاربرد": "فوم‌گیری برای لاته آرت"},
    ),
    "CROISSANT": (
        {"وزن هر عدد": "۸۰ گرم"},
        {"نوع خمیر": "هزارلا"},
        {"مغزی": "ساده، بدون مغزی"},
    ),
    "FRUIT": (
        {"منطقه تولید": "مازندران"},
        {"ترکیب میوه": "سیب، پرتقال و کیوی"},
        {"نوع سبد": "چوبی"},
    ),
    "MEAT": (
        {"نوع عرضه": "سردشده"},
        {"نوع برش": "فیله کامل"},
        {"بسته‌بندی": "وکیوم"},
    ),
    "SPICE": (
        {"نوع بسته‌بندی": "پاکت زیپ‌دار"},
        {"درجه تندی": "ملایم"},
        {"ترکیبات": "آویشن، پاپریکا و پودر سیر"},
    ),
    "PASTA": (
        {"کشور تولید": "ایتالیا"},
        {"نوع پنه": "شیاردار"},
        {"جنس آرد": "سمولینا", "زمان پخت پیشنهادی": "۱۰ دقیقه"},
    ),
    "CLEANER": (
        {"حجم": "۱ لیتر"},
        {"رایحه": "لیمو"},
        {"نوع خروجی": "پمپی"},
    ),
    "ARCHIVED": (
        {"وضعیت نمونه": "بایگانی‌شده"}, {}, {"کد سری ساخت": "A-۱۲"},
    ),
}


def ensure_fields(category, labels):
    """Match stable IDs before labels so renaming a seeded field keeps its values."""
    fields = category.attribute_fields
    original_count = len(fields)
    by_id = {item["id"]: item for item in fields}
    by_label = {item["label"]: item for item in fields}
    result = {}
    for label in labels:
        key = uuid5(NAMESPACE_URL, f"coffee-web/demo/field/{category.pk}/{label}").hex
        field = by_id.get(key) or by_label.get(label)
        if not field:
            field = {"id": key, "label": label}
            fields.append(field)
        result[label] = field
    if len(fields) != original_count:
        category.save(update_fields=["attribute_fields"])
    return result


def seed_attributes(product, code):
    root_values, child_values, custom = SPECS[code]
    category = CategoryModel.objects.select_related("parent").get(pk=product.category_id)
    root = category.parent or category
    # Respect existing definitions even if staff placed them on the other level.
    inherited = {item["label"]: item for item in root.attribute_fields}
    local = {item["label"]: item for item in category.attribute_fields}
    inherited.update(ensure_fields(root, [key for key in root_values if key not in local]))
    local.update(ensure_fields(category, [key for key in child_values if key not in inherited]))
    fields = {**inherited, **local}
    values = product.attribute_values.copy()
    pairs = product.custom_attributes.copy()
    occupied = {pair["label"] for pair in product.custom_attributes}
    for label, value in {**root_values, **child_values, **custom}.items():
        field = fields.get(label)
        if label in occupied or (field and field["label"] in occupied):
            continue
        if field:
            values.setdefault(field["id"], value)
        else:
            pairs.append({"label": label, "value": value})
    if values != product.attribute_values or pairs != product.custom_attributes:
        product.attribute_values = values
        product.custom_attributes = pairs
        product.save(update_fields=["attribute_values", "custom_attributes"])
