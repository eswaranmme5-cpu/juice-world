# ---------------------------------------------------------------
# Project settings: how Django is configured for Juice World.
# Secret values (passwords, keys) come from the .env file, not from this code.
# ---------------------------------------------------------------
import os
from pathlib import Path
from dotenv import load_dotenv

# BASE_DIR = the project folder (the one that contains manage.py).
BASE_DIR = Path(__file__).resolve().parent.parent

# Read key=value lines from .env into environment variables.
load_dotenv(BASE_DIR / ".env")

# Used to sign sessions and CSRF tokens. Must be long, random and private in production.
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-only-insecure-key")

# DEBUG=1 shows detailed error pages. ALWAYS set DJANGO_DEBUG=0 on a live site.
DEBUG = os.getenv("DJANGO_DEBUG", "1") == "1"

# Hostnames allowed to serve the site, e.g. "localhost,127.0.0.1,mysite.com".
ALLOWED_HOSTS = [h.strip() for h in os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1"    ".onrender.com",).split(",")]

# The password typed into the page's "Admin" button (set in .env, default ezzz).
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")

# How many tables the hotel has (tables are numbered 1..TABLE_COUNT). Set in .env.
TABLE_COUNT = int(os.getenv("TABLE_COUNT", "10"))

# Apps Django loads. "shop" is our own app (models + views).
INSTALLED_APPS = [
    "django.contrib.admin",         # built-in admin site at /django-admin/
    "django.contrib.auth",          # users and permissions (needed by admin)
    "django.contrib.contenttypes",  # lets models refer to each other generically
    "django.contrib.sessions",      # stores the "is_admin" login flag per visitor
    "django.contrib.messages",      # flash messages (needed by admin)
    "django.contrib.staticfiles",   # serves CSS/JS for the admin site
    "shop",                         # <- our Juice World app
]

# Middleware = code that runs on every request/response, top to bottom.
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",    # loads/saves the session cookie
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",               # blocks POST/DELETE without a valid CSRF token
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",  # stops other sites framing ours
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
]


# Which file lists the URLs (see config/urls.py).
ROOT_URLCONF = "config.urls"

# Where Django looks for HTML templates: the top-level "templates" folder.
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]

# Entry point used by production servers (gunicorn, etc.).
WSGI_APPLICATION = "config.wsgi.application"

# ---- Database ----
if os.getenv("USE_SQLITE") == "1":
    # Quick local testing: a single file, no MySQL needed. Set USE_SQLITE=1 to enable.
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
else:
    # Normal mode: MySQL. All values come from .env.
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("DB_NAME", "juice_world"),
        "USER": os.getenv("DB_USER", "root"),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "3306"),
        "OPTIONS": {"charset": "utf8mb4"},  # utf8mb4 so emojis can be stored safely
    }}

# Type used for auto-numbered "id" columns.
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"  # order times are shown in Indian time
USE_TZ = True               # store times in UTC internally (best practice)
STATIC_URL = "static/"

# ---- Sessions / cookies ----
SESSION_COOKIE_AGE = 2 * 60 * 60   # admin login lasts 2 hours
SESSION_COOKIE_HTTPONLY = True     # JavaScript cannot read the session cookie (safer)
CSRF_COOKIE_HTTPONLY = False       # must stay False: our page's JS reads the CSRF token from this cookie
CSRF_TRUSTED_ORIGINS = [
    "https://*.onrender.com",
]
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"