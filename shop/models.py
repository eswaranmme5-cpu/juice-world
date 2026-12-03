# Models = Python classes that become MySQL tables.
# After changing a model run:  python manage.py makemigrations && python manage.py migrate
from django.db import models


class MenuItem(models.Model):
    """One drink on the menu  ->  table shop_menuitem."""
    CATEGORIES = [("juice", "Juice"), ("milk", "Milk"), ("shake", "Shake")]

    name = models.CharField(max_length=80, unique=True)                 # e.g. "Mango Shake" (no duplicates)
    category = models.CharField(max_length=10, choices=CATEGORIES, default="juice")
    price = models.DecimalField(max_digits=8, decimal_places=2)         # exact money value, not a float
    note = models.CharField(max_length=200, blank=True)                 # short description of ingredients

    class Meta:
        ordering = ["id"]  # default sort: order they were added

    def __str__(self):
        return self.name  # how it shows in the Django admin


class Order(models.Model):
    """One line of a customer's order  ->  table shop_order."""
    # Kitchen workflow: new -> preparing -> served
    STATUSES = [("new", "New"), ("preparing", "Preparing"), ("served", "Served")]
    # PROTECT: you can't delete a menu item that already has orders.
    item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    # We copy name and price at order time so old orders stay correct even if the menu changes later.
    item_name = models.CharField(max_length=80)
    price = models.DecimalField(max_digits=8, decimal_places=2)  # price of ONE glass
    qty = models.PositiveIntegerField(default=1)                 # how many glasses of this drink
    # Every row placed in the same checkout shares one order number, e.g. "JW4K9X2A".
    order_no = models.CharField(max_length=12, blank=True, default="", db_index=True)
    # Which table placed the order (set on each tablet by staff). Null for very old orders.
    table_no = models.PositiveSmallIntegerField(null=True, blank=True, db_index=True)
    status = models.CharField(max_length=10, choices=STATUSES, default="new", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)  # filled automatically with "now"

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.order_no} {self.item_name} x{self.qty} @ {self.created_at:%Y-%m-%d %H:%M}"


class Subscriber(models.Model):
    """Email from the 'Join the list' form  ->  table shop_subscriber."""
    email = models.EmailField(max_length=190, unique=True)  # unique: the same email can't join twice
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
