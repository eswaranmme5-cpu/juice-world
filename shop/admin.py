# Makes our models editable in Django's built-in admin site (/django-admin/).
from django.contrib import admin
from .models import MenuItem, Order, Subscriber


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_no", "table_no", "item_name", "qty", "price", "status", "created_at")
    date_hierarchy = "created_at"        # clickable Year > Month > Day drill-down at the top
    list_filter = ("created_at", "table_no", "status", "item_name")
    search_fields = ("order_no", "item_name")


admin.site.register(MenuItem)
admin.site.register(Subscriber)
