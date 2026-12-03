# Juice World (Django + MySQL)

1. Create the MySQL database and user:
   CREATE DATABASE juice_world CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'juice_user'@'localhost' IDENTIFIED BY 'change_me';
   GRANT ALL PRIVILEGES ON juice_world.* TO 'juice_user'@'localhost';

2. Edit `.env` (DB_USER / DB_PASSWORD, and a new DJANGO_SECRET_KEY). Admin password is ADMIN_PASSWORD=ezzz.

3. Install and run (Python 3.10+; Django 6 needs 3.12+):
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py migrate        # creates tables and seeds the 18 menu items
   python manage.py runserver      # open http://127.0.0.1:8000

Optional: `python manage.py createsuperuser`, then edit menu/orders/subscribers at /django-admin/.
Quick test without MySQL: set USE_SQLITE=1 in the environment.

## Features
- Cart: "Add to cart" fills the cart; the Cart button opens it (change quantities, remove, Place order).
  Nothing is saved to MySQL until "Place order"; each checkout gets an order number like JW4K9X2A.
- Admin (button in the top bar, password in .env): stats, day-by-day summary, date filter (From / To / Today / All dates),
  sales by drink, and the full order log grouped by date.
- Django admin (/django-admin/) also has a Year > Month > Day drill-down for orders.
- Add more drinks: add a line to the `F` list in templates/index.html AND a row in the database
  (/django-admin/ > Menu items, or a new data migration like shop/migrations/0004_more_juices.py). Names must match exactly.

## Hotel mode: tables
- `TABLE_COUNT` in `.env` = how many tables you have (default 10, numbered 1..N). Restart the server after changing it.
- On each customer tablet: open the site, tap **Set table** (top bar), pick the table number and enter the STAFF password
  (same as ADMIN_PASSWORD). The tablet remembers it. To move a tablet: **Set table** again (or **Remove table**).
  Customers cannot change it without the password. A tablet with no table cannot place orders.
- Every order is saved with its table number. Order status: New -> Preparing -> Served.
- Admin dashboard (top bar > Admin):
  - **Live tables**: one card per table (red = new order waiting, orange = preparing, grey = free). Click a card to filter to that table.
  - **Open orders**: kitchen queue, oldest first, with **Start preparing** / **Mark served** buttons.
  - Updates itself every 5 seconds, with a beep + message when a new order arrives (keep the dashboard open on the counter screen).
  - Filters for date range and table, day-by-day totals, and the full order log.
- Django admin (/django-admin/) can also filter orders by table, status and date.
- Orders saved before this feature have no table and are marked Served automatically by `python manage.py migrate`.
