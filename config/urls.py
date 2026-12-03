# URL routing: which address runs which Python function (in shop/views.py).
from django.contrib import admin
from django.urls import path
from shop import views

urlpatterns = [
    path("", views.index, name="index"),            # the Juice World web page itself
    path("api/menu", views.menu),                   # GET  -> list of drinks and prices
    path("api/orders", views.create_order),         # POST -> save one order ("Add to cart")
    path("api/subscribe", views.subscribe),         # POST -> save a newsletter email
    path("api/admin/login", views.admin_login),     # POST -> check admin password
    path("api/admin/logout", views.admin_logout),   # POST -> end admin session
    path("api/admin/check", views.admin_check),               # POST -> only checks the password (used to set a tablet's table)
    path("api/admin/orders/status", views.admin_order_status),  # POST -> staff change an order's status
    path("api/admin/orders", views.admin_orders),   # GET -> list orders, DELETE -> clear them (admin only)
    path("django-admin/", admin.site.urls),         # optional built-in admin (needs createsuperuser)
]
