from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================================
# SECURITY
# ============================================================

SECRET_KEY = 'REMOVED'
DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]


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
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",

    # >>> Phase 23 addition (Trusted Device auto-verify)
    "accounts.middleware_trusted_device.TrustedDevice2FAMiddleware",

    # Must run immediately after AuthenticationMiddleware
    "portal.middleware.ForceLoginMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",

    # Phase 21 middleware
    "portal.middleware.RequestLoggingMiddleware",
    "portal.middleware.RateLimitMiddleware",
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

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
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
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# ============================================================
# STATIC FILES
# ============================================================

STATIC_URL = 'static/'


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
# EMAIL SETTINGS (GMAIL SMTP)
# ============================================================

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True

EMAIL_HOST_USER = "cybersecure1.hub@gmail.com"
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")

DEFAULT_FROM_EMAIL = "noreply@cybersecure.local"


# ============================================================
# SECURITY SETTINGS (PHASE 21)
# ============================================================

SECURITY_LOCKOUT_THRESHOLD = 3
SECURITY_LOCKOUT_WINDOW_MINUTES = 10


# ============================================================
# 2FA SETTINGS (PHASE 23)
# ============================================================

# Resend throttle
TWOFA_RESEND_COOLDOWN = 30          # seconds between resends
TWOFA_MAX_RESENDS = 3               # max resends per login session

# Trusted device cookie
TWOFA_TRUSTED_COOKIE_NAME = "trusted_device"
TWOFA_TRUSTED_DAYS = 30             # days device remains trusted




