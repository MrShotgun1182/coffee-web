from uuid import NAMESPACE_URL, uuid5

from django.db import migrations


DEFAULTS = (
    ('coffee', 'قهوه', ('دانه قهوه', 'قهوه آسیاب‌شده', 'قهوه فوری')),
    ('dairy', 'لبنیات', ('شیر', 'خامه', 'پنیر')),
    ('ingredients', 'نوشیدنی و بار', ('سیروپ', 'نوشیدنی', 'چای و دمنوش', 'گرم‌نوش‌ها')),
    ('bakery', 'شیرینی و بیکری', ('بیکری', 'کرم و شکلات')),
    ('fresh', 'تازه‌بار', ('میوه‌ها', 'سبزیجات')),
    ('protein', 'مواد پروتئینی', ('پروتئین بار', 'فرآورده‌های گوشتی')),
    ('nuts', 'خشکبار و عطاری', ('مغزیجات', 'عطاری', 'ادویه')),
    ('food', 'مواد غذایی', ('سس', 'ترشیجات', 'پنه', 'ساید')),
    ('supplies', 'ظروف و ملزومات', ('ظروف یک‌بارمصرف', 'ملزومات')),
    ('cleaning', 'نظافت و بهداشت', ('شوینده‌ها', 'محصولات بهداشتی')),
)


def seed_categories(apps, schema_editor):
    alias = schema_editor.connection.alias
    categories = apps.get_model("catalog", "CategoryModel").objects.using(alias)
    products = apps.get_model("catalog", "ProductModel").objects.using(alias)

    def ensure(key, name, order, parent=None):
        # Reuse the original demo IDs without overwriting edited rows.
        pk = uuid5(NAMESPACE_URL, f"coffee-web/demo/category/{key}")
        existing = categories.filter(pk=pk).first()
        if existing:
            # Upgrade only unchanged demo labels, keeping product references.
            old_names = {"ingredients": "مواد اولیه", "supplies": "اقلام مصرفی", "cups": "لیوان و درپوش"}
            if existing.name == old_names.get(key) and not categories.filter(parent=parent, name=name).exists():
                existing.name = name
                existing.save(using=alias, update_fields=["name"])
            return existing
        return categories.filter(parent=parent, name=name).first() or categories.create(
            pk=pk, name=name, parent=parent, sort_order=order * 10,
        )

    for order, (key, name, children) in enumerate(DEFAULTS, 1):
        root = ensure(key, name, order)
        if root.parent_id or products.filter(category=root).exists():
            continue
        for index, child in enumerate(children, 1):
            child_key = {"دانه قهوه": "beans", "سیروپ": "syrups", "ظروف یک‌بارمصرف": "cups"}.get(child)
            ensure(child_key or f"{key}/{index}", child, index, root)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0002_productmodel_productimagemodel_and_more")]
    operations = [migrations.RunPython(seed_categories, migrations.RunPython.noop)]
