#!/usr/bin/env python
# Django's command-line tool. Examples:
#   python manage.py migrate        -> create/update database tables
#   python manage.py runserver      -> start the dev server
#   python manage.py createsuperuser
import os, sys

def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")  # point at our settings file
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)

if __name__ == "__main__":
    main()
