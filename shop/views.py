# Views = the Python functions that handle each URL in config/urls.py.
# The web page calls these through fetch() and gets JSON back.
import hmac
import json
import re
import secrets
import string
from decimal import Decimal

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .models import MenuItem, Order, Subscriber

# Simple email shape check: something@something.something
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _body(request):
    """Read the JSON the browser sent. Returns {} if it's missing or invalid."""
    try:
        data = json.loads(request.body or b"{}")
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


def _is_admin(request):
    """True if this visitor logged in as admin (flag stored in their session)."""
    return bool(request.session.get("is_admin"))


def _deny():
    """Standard 'not allowed' reply (HTTP 401)."""
    return JsonResponse({"error": "unauthorized"}, status=401)


@ensure_csrf_cookie  # makes sure the browser receives a 'csrftoken' cookie with the page
def index(request):
    """Serve the Juice World page (templates/index.html)."""
    return render(request, "index.html", {"table_count": settings.TABLE_COUNT})


@require_GET  # only GET requests allowed here
def menu(request):
    """Return all drinks as JSON."""
    items = list(MenuItem.objects.values("id", "name", "category", "price", "note"))
    for i in items:
        i["price"] = float(i["price"])  # Decimal can't be turned into JSON directly
    return JsonResponse(items, safe=False)


def _new_order_no():
    """Make a short unique order number like JW4K9X2A."""
    alphabet = string.ascii_uppercase + string.digits
    while True:
        no = "JW" + "".join(secrets.choice(alphabet) for _ in range(6))
        if not Order.objects.filter(order_no=no).exists():
            return no


def _bad(msg):
    return JsonResponse({"error": msg}, status=400)


@require_POST  # only POST allowed
def create_order(request):
    """Checkout: save the whole cart as one order.
    Browser sends {"items": [{"name": "Mango Shake", "qty": 2}, ...]}."""
    body = _body(request)
    items = body.get("items")
    if not isinstance(items, list) or not 0 < len(items) <= 50:
        return _bad("empty cart")

    # The table number comes from the tablet (set by staff). It must be 1..TABLE_COUNT.
    try:
        table = int(body.get("table"))
    except (TypeError, ValueError):
        return _bad("table not set")
    if not 1 <= table <= settings.TABLE_COUNT:
        return _bad("unknown table")

    # Merge duplicates and validate every line (quantity must be 1-20).
    wanted = {}
    for it in items:
        if not isinstance(it, dict):
            return _bad("bad item")
        try:
            qty = int(it.get("qty", 1))
        except (TypeError, ValueError):
            return _bad("bad quantity")
        name = str(it.get("name", ""))
        wanted[name] = wanted.get(name, 0) + qty
    if any(not 1 <= q <= 20 for q in wanted.values()):
        return _bad("quantity must be 1-20")

    # The browser only sends drink NAMES; we look up the real prices ourselves,
    # so nobody can fake a cheaper price by editing the page.
    found = {m.name: m for m in MenuItem.objects.filter(name__in=list(wanted))}
    if len(found) != len(wanted):
        return _bad("unknown item")

    order_no = _new_order_no()
    total = Decimal(0)
    rows = []
    for name, qty in wanted.items():
        m = found[name]
        total += m.price * qty
        rows.append(Order(item=m, item_name=m.name, price=m.price, qty=qty, order_no=order_no, table_no=table))

    with transaction.atomic():  # all rows are saved, or none of them
        Order.objects.bulk_create(rows)
    return JsonResponse({"ok": True, "order_no": order_no, "table": table, "total": float(total)}, status=201)  # 201 = created


@require_POST
def subscribe(request):
    """Save an email from the footer form."""
    email = str(_body(request).get("email", "")).strip().lower()
    if not EMAIL_RE.match(email) or len(email) > 190:
        return JsonResponse({"error": "bad email"}, status=400)
    Subscriber.objects.get_or_create(email=email)  # does nothing if it already exists
    return JsonResponse({"ok": True}, status=201)


def _check_password(request):
    """Check the staff password. Returns "ok", "wrong" or "locked" (too many wrong tries)."""
    # Brute-force protection: count wrong attempts per IP address for 60 seconds.
    ip = request.META.get("REMOTE_ADDR", "?")
    key = f"login-fail:{ip}"
    if cache.get(key, 0) >= 5:
        return "locked"
    given = str(_body(request).get("password", "")).encode()
    real = settings.ADMIN_PASSWORD.encode()
    # compare_digest compares in constant time so timing can't leak the password.
    if real and hmac.compare_digest(given, real):
        cache.delete(key)  # reset the failure counter
        return "ok"
    cache.set(key, cache.get(key, 0) + 1, timeout=60)  # one more failed attempt
    return "wrong"


def _password_reply(result):
    """Turn "locked"/"wrong" into the matching error response."""
    if result == "locked":
        return JsonResponse({"error": "too many attempts"}, status=429)
    return JsonResponse({"error": "wrong password"}, status=401)


@require_POST
def admin_login(request):
    """Check the admin password; on success remember it in the session."""
    result = _check_password(request)
    if result != "ok":
        return _password_reply(result)
    request.session["is_admin"] = True  # remember this visitor is admin
    return JsonResponse({"ok": True})


@require_POST
def admin_check(request):
    """Only verifies the staff password, WITHOUT logging in.
    Used on customer tablets when staff set the table number, so no admin session is left behind."""
    result = _check_password(request)
    if result != "ok":
        return _password_reply(result)
    return JsonResponse({"ok": True})


@require_POST
def admin_logout(request):
    """Forget the admin session."""
    request.session.flush()
    return JsonResponse({"ok": True})


@require_POST
def admin_order_status(request):
    """Admin only. Change the status of every line of one order (new / preparing / served)."""
    if not _is_admin(request):
        return _deny()
    body = _body(request)
    order_no = str(body.get("order_no", ""))
    status = str(body.get("status", ""))
    if status not in dict(Order.STATUSES):
        return _bad("bad status")
    changed = Order.objects.filter(order_no=order_no).update(status=status) if order_no else 0
    if not changed:
        return JsonResponse({"error": "order not found"}, status=404)
    return JsonResponse({"ok": True})


@require_http_methods(["GET", "DELETE"])
def admin_orders(request):
    """Admin only. GET = list all orders, DELETE = clear all orders."""
    if not _is_admin(request):
        return _deny()
    if request.method == "DELETE":
        Order.objects.all().delete()
        return JsonResponse({"ok": True})
    rows = [
        {"id": o.id, "order_no": o.order_no, "item_name": o.item_name, "price": float(o.price),
         "qty": o.qty, "table_no": o.table_no, "status": o.status,
         "created_at": o.created_at.isoformat()}  # ISO text so JavaScript's Date can read it
        for o in Order.objects.all()
    ]
    return JsonResponse(rows, safe=False)
