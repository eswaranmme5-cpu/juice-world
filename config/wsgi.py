# WSGI entry point: production servers (gunicorn, uWSGI) import "application" from here.
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")  # tell Django which settings to use
application = get_wsgi_application()
