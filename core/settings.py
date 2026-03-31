from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================================
# SECURITY
# ============================================================

SECRET_KEY = os.environ.get("SECRET_KEY")

# Hybrid mode: DEBUG=True locally, DEBUG=False in production
DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "*"]

# ============================================================
# APPLICATIONS
# ============================================================

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',

    # Your apps
    'accounts',
    'catalog',
    'orders',
    'portal',
    'orderapp',
]

# ============================================================
# MESSAGE TAGS (Bootstrap)
# ============================================================

from django.contrib.messages import constants as messages

MESSAGE_TAGS = {
    messages.DEBUG: 'secondary',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'danger',
}

# ============================================================
# MIDDLEWARE
# ============================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",

    # Whitenoise for static files (Phase 24)
    "whitenoise.middleware.WhiteNoiseMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",

    # Phase 21 middleware (logging + rate limit)
    "portal.middleware.RequestLoggingMiddleware",
    "portal.middleware.RateLimitMiddleware",

    # Phase 23 middleware (trusted devices + force login)
    "accounts.middleware_trusted_device.TrustedDevice2FAMiddleware",
    "portal.middleware.ForceLoginMiddleware",
]

# ============================================================
# URLS / WSGI
# ============================================================

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                "django.template.context_processors.debug",
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                "portal.context_processors.service_navigation",
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

# ============================================================
# DATABASE
# ============================================================

# Use different database paths for local development vs Render production
if os.environ.get("RENDER"):
    # Production database path on Render
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": "/opt/render/project/src/db/db.sqlite3",
        }
    }
else:
    # Local development database path on Windows/macOS/Linux
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# ============================================================
# PASSWORD VALIDATION
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ============================================================
# INTERNATIONALIZATION
# ============================================================

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'America/Chicago'
USE_I18N = True
USE_TZ = True

# ============================================================
# STATIC FILES (Phase 24)
# ============================================================

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# ============================================================
# AUTH / LOGIN
# ============================================================

LOGIN_URL = '/accounts/login/'

# ============================================================
# STRIPE CONFIGURATION
# ============================================================

STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY = os.environ.get("STRIPE_PUBLISHABLE_KEY", "")
STRIPE_WEBHOOK_SECRET = os.environ.get("STRIPE_WEBHOOK_SECRET", "")

# ============================================================
# EMAIL SETTINGS — GMAIL SMTP (STABLE FOR 2FA)
# ============================================================

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True

EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD")

DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
SERVER_EMAIL = EMAIL_HOST_USER

# ============================================================
# ADMIN ERROR EMAILS
# ============================================================

ADMINS = [
    ("Jayne", "cybersecure1.hub@gmail.com"),
]

# ============================================================
# SECURITY SETTINGS (PHASE 21)
# ============================================================

SECURITY_LOCKOUT_THRESHOLD = 3
SECURITY_LOCKOUT_WINDOW_MINUTES = 10

# ============================================================
# 2FA SETTINGS (PHASE 23)
# ============================================================

TWOFA_RESEND_COOLDOWN = 30
TWOFA_MAX_RESENDS = 3

TWOFA_TRUSTED_COOKIE_NAME = "trusted_device"
TWOFA_TRUSTED_DAYS = 30

# ============================================================
# PRODUCTION SECURITY (Hybrid Mode)
# ============================================================

if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
else:
    SECURE_SSL_REDIRECT = False

# ============================================================
# LOGGING (PHASE 24)
# ============================================================

# Disable Django’s default logging (Django 6 tries to write to C:\tmp)
LOGGING_CONFIG = None

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,

    "formatters": {
        "verbose": {
            "format": "[{asctime}] {levelname} {name} — {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname}: {message}",
            "style": "{",
        },
    },

    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },

        "security_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "/tmp/security.log",
            "maxBytes": 1024 * 1024 * 5,
            "backupCount": 5,
            "formatter": "verbose",
        },

        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "/tmp/errors.log",
            "maxBytes": 1024 * 1024 * 5,
            "backupCount": 5,
            "formatter": "verbose",
        },
    },

    "loggers": {
        "django": {
            "handlers": ["console", "error_file"],
            "level": "ERROR",
            "propagate": True,
        },

        "security": {
            "handlers": ["console", "security_file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

# Apply your logging config
import logging.config
logging.config.dictConfig(LOGGING)

# ============================================================
# TWILIO CONFIGURATION
# ============================================================

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")



