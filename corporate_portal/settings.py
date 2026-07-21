import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
DEBUG = os.getenv("DEBUG", "True").lower() in {"1", "true", "yes", "on"}
ALLOWED_HOSTS = [host.strip() for host in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if host.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "portal",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "corporate_portal.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "portal.context_processors.portal_branding",
            ],
        },
    },
]

WSGI_APPLICATION = "corporate_portal.wsgi.application"


def database_config():
    engine = os.getenv("DB_ENGINE", "sqlite").lower()
    if engine == "postgres":
        return {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("DB_NAME", "portal"),
            "USER": os.getenv("DB_USER", ""),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "localhost"),
            "PORT": os.getenv("DB_PORT", "5432"),
        }
    if engine in {"mssql", "sqlserver", "sql_server"}:
        db_user = os.getenv("DB_USER", "")
        db_password = os.getenv("DB_PASSWORD", "")
        config = {
            "ENGINE": "mssql",
            "NAME": os.getenv("DB_NAME", "Portal"),
            "HOST": os.getenv("DB_HOST", "localhost"),
            "PORT": os.getenv("DB_PORT", "1433"),
            "OPTIONS": {
                "driver": os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server"),
                "extra_params": os.getenv("DB_EXTRA_PARAMS", "Encrypt=yes;TrustServerCertificate=yes"),
                "connection_timeout": int(os.getenv("DB_CONNECTION_TIMEOUT", "30")),
                "connection_retries": int(os.getenv("DB_CONNECTION_RETRIES", "3")),
                "connection_retry_backoff_time": int(os.getenv("DB_CONNECTION_RETRY_BACKOFF_TIME", "5")),
                "query_timeout": int(os.getenv("DB_QUERY_TIMEOUT", "120")),
            },
        }
        if db_user:
            config["USER"] = db_user
            config["PASSWORD"] = db_password
        else:
            config["Trusted_Connection"] = os.getenv("DB_TRUSTED_CONNECTION", "yes")
        return {
            **config,
        }
    return {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }


DATABASES = {"default": database_config()}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "portal.validators.LetterAndDigitPasswordValidator"},
]

LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Asia/Yekaterinburg"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

YANDEX_MAPS_API_KEY = os.getenv("YANDEX_MAPS_API_KEY", "")
YANDEX_MAP_CENTER = [
    float(os.getenv("YANDEX_MAP_CENTER_LON", "60.597465")),
    float(os.getenv("YANDEX_MAP_CENTER_LAT", "56.838011")),
]
YANDEX_MAP_ZOOM = int(os.getenv("YANDEX_MAP_ZOOM", "4"))

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "portal:login"
LOGIN_REDIRECT_URL = "portal:runtime_dashboard"
LOGOUT_REDIRECT_URL = "portal:home"
