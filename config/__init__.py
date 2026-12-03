# This file runs once when Django starts (it is the "config" package's __init__).
# We use it to tell Django to talk to MySQL through PyMySQL.
import pymysql

# Django checks that the MySQL driver is at least version 2.2.1 (mysqlclient's numbering).
# PyMySQL uses different numbers, so we fake the version to pass that check.
pymysql.version_info = (2, 2, 1, "final", 0)

# Make PyMySQL pretend to be "MySQLdb" (the name Django looks for).
pymysql.install_as_MySQLdb()
