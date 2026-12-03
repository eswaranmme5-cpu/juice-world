# Data migration: adds 8 more juices to the menu when you run `migrate`.
# The names MUST match the names in the page's drink list (templates/index.html).
from django.db import migrations

# (name, category, price in rupees, note)
NEW = [
    ("Watermelon Wave", "juice", 80, "Watermelon, mint, a squeeze of lime."),
    ("Pineapple Punch", "juice", 90, "Pineapple, lemon, black salt."),
    ("Pomegranate Pop", "juice", 120, "Pomegranate, beetroot, a hint of lime."),
    ("Sweet Lime Spark", "juice", 80, "Fresh mosambi with a pinch of salt."),
    ("Guava Glow", "juice", 90, "Pink guava, chilli, black salt."),
    ("Green Apple Zing", "juice", 100, "Green apple, cucumber, celery."),
    ("Carrot Beet Boost", "juice", 90, "Carrot, beetroot, apple, ginger."),
    ("Tender Coconut Cooler", "juice", 70, "Tender coconut water and malai."),
]


def add(apps, schema_editor):
    MenuItem = apps.get_model("shop", "MenuItem")
    for name, cat, price, note in NEW:
        MenuItem.objects.get_or_create(name=name, defaults={"category": cat, "price": price, "note": note})


class Migration(migrations.Migration):
    dependencies = [("shop", "0003_order_order_no_order_qty")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
