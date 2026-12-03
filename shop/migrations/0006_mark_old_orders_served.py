# Data migration: orders saved BEFORE the table feature existed have no table and no status.
# Mark them "served" so they don't show up as open orders on the live board.
from django.db import migrations


def mark_served(apps, schema_editor):
    Order = apps.get_model("shop", "Order")
    Order.objects.filter(table_no__isnull=True).update(status="served")


class Migration(migrations.Migration):
    dependencies = [("shop", "0005_order_status_order_table_no")]
    operations = [migrations.RunPython(mark_served, migrations.RunPython.noop)]
