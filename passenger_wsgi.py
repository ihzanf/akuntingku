# passenger_wsgi.py — for cPanel Python App deployment
import os
import sys

# Add project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set Django settings module
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "akuntingku.settings")

# Import Django WSGI handler after path is set
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
