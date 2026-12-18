import re
from pathlib import Path
from django.db.backends.mysql.base import DatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-klinik-sehat-change-this-in-production"

DEBUG = True

ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "klinik",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "db_klinik",
        "USER": "klinik_user",
        "PASSWORD": "Klinik#2026",
        "HOST": "127.0.0.1",
        "PORT": "3306",
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "id"

TIME_ZONE = "Asia/Jakarta"

USE_I18N = True

USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Kompatibilitas MariaDB 10.4.32 (bypass cek versi & hilangkan klausa RETURNING)
DatabaseWrapper.check_database_version_supported = lambda self: None
DatabaseFeatures.can_return_rows_from_insert = False
DatabaseFeatures.can_return_columns_from_insert = False

_orig_cursor = DatabaseWrapper.cursor


def _patched_cursor(self):
    cur = _orig_cursor(self)
    if not getattr(cur, "_mariadb_104_patched", False):
        orig_execute = cur.execute

        def _safe_execute(query, args=None):
            if isinstance(query, str) and "RETURNING" in query.upper():
                query = re.sub(
                    r"\s+RETURNING\s+.+$",
                    "",
                    query,
                    flags=re.IGNORECASE | re.DOTALL,
                )
            return orig_execute(query, args)

        cur.execute = _safe_execute
        cur._mariadb_104_patched = True
    return cur


DatabaseWrapper.cursor = _patched_cursor