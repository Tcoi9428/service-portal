"""ASGI config for corporate_portal."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "corporate_portal.settings")

application = get_asgi_application()
