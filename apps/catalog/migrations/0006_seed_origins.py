from django.db import migrations


def seed(apps, schema_editor):
    origin = apps.get_model("catalog", "OriginModel")
    profiles = [
        ("ET", "اتیوپی", "Ethiopia", "یاس، بلوبری، مرکبات", 1500, 2200, "شسته و طبیعی"),
        ("KE", "کنیا", "Kenya", "انگور فرنگی، گریپ‌فروت", 1400, 2100, "شسته"),
        ("BR", "برزیل", "Brazil", "شکلات، فندق، کارامل", 800, 1400, "طبیعی و نیمه‌شسته"),
        ("CO", "کلمبیا", "Colombia", "سیب قرمز، کارامل، پرتقال", 1200, 2200, "شسته و عسلی"),
    ]
    for code, name, english, notes, low, high, processing in profiles:
        origin.objects.using(schema_editor.connection.alias).get_or_create(code=code, defaults={
            "name": name, "english_name": english, "notes": notes, "processing": processing,
            "elevation_min": low, "elevation_max": high, "is_published": True,
        })


class Migration(migrations.Migration):
    dependencies = [("catalog", "0005_coffee_origins")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
