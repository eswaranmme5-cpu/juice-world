# Data migration: fills the menu table with the 10 starting drinks when you run `migrate`.
from django.db import migrations

# (name, category, price in rupees, note)
ITEMS = [
    ("Sunburst Orange", "juice", 90, "Blood orange, lemon, ginger."),
    ("Strawberry Riot", "juice", 100, "Strawberry, cherry, rose."),
    ("Kiwi Cyclone", "juice", 100, "Kiwi, apple, mint."),
    ("Blue Moon Berry", "juice", 110, "Blueberry, grape, lime."),
    ("Rose Milk", "milk", 60, "Rose syrup, cold milk, basil seeds."),
    ("Badam Milk", "milk", 70, "Almonds, saffron, cardamom."),
    ("Mango Shake", "shake", 90, "Alphonso mango, milk, ice cream."),
    ("Chocolate Shake", "shake", 100, "Dark cocoa, milk, vanilla ice cream."),
    ("Banana Shake", "shake", 80, "Banana, milk, honey, a pinch of nutmeg."),
    ("Oreo Cookie Shake", "shake", 110, "Oreo cookies, milk, vanilla ice cream."),
]


def seed(apps, schema_editor):
    # Use historical model (apps.get_model) as migrations should, not a direct import.
    MenuItem = apps.get_model("shop", "MenuItem")
    for name, cat, price, note in ITEMS:
        # get_or_create = safe to run twice, never makes duplicates
        MenuItem.objects.get_or_create(name=name, defaults={"category": cat, "price": price, "note": note})


class Migration(migrations.Migration):
    dependencies = [("shop", "0001_initial")]  # run after the tables exist
    # noop = nothing to undo when migrating backwards
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
