import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "django-insecure-change-me-in-production")
DEBUG = os.environ.get("DJANGO_DEBUG", "True").lower() in ("true", "1", "yes")

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost,*").split(",")
    if h.strip()
]

CSRF_TRUSTED_ORIGINS = [
    o.strip()
    for o in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000").split(",")
    if o.strip()
]

INSTALLED_APPS = [
    # Django Unfold must come before django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    # Local apps
    "core",
    "academics",
    "notices",
    "notifications",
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

ROOT_URLCONF = "citizen_college.urls"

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
                "core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "citizen_college.wsgi.application"

# Database: PostgreSQL in production when DATABASE_URL/POSTGRES_DB is set, SQLite locally
if os.environ.get("POSTGRES_DB"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB"),
            "USER": os.environ.get("POSTGRES_USER", "postgres"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
            "HOST": os.environ.get("POSTGRES_HOST", "127.0.0.1"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kathmandu"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Email Configuration
EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "citizenmnr1@gmail.com")

# Web Push / VAPID Configuration
VAPID_PUBLIC_KEY = os.environ.get("VAPID_PUBLIC_KEY", "")
VAPID_PRIVATE_KEY = os.environ.get("VAPID_PRIVATE_KEY", "")
VAPID_ADMIN_EMAIL = os.environ.get("VAPID_ADMIN_EMAIL", "mailto:citizenmnr1@gmail.com")

# Celery Configuration
CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "")
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE

# Production Security Settings (enabled when DEBUG=False)
if not DEBUG:
    SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "True").lower() == "true"
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    X_FRAME_OPTIONS = "DENY"

# Django Unfold CMS Configuration
UNFOLD = {
    "SITE_TITLE": "Citizen International CMS",
    "SITE_HEADER": "Citizen International",
    "SITE_SUBHEADER": "Hotel Management College",
    "SITE_SYMBOL": "school",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "DASHBOARD_CALLBACK": "core.dashboard.dashboard_callback",
    "COLORS": {
        "primary": {
            "50": "240 247 255",
            "100": "224 239 254",
            "200": "186 223 253",
            "300": "125 197 251",
            "400": "56 168 247",
            "500": "14 140 233",
            "600": "2 108 199",
            "700": "3 86 161",
            "800": "7 73 133",
            "900": "12 62 110",
            "950": "8 40 73",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Overview",
                "separator": True,
                "items": [
                    {"title": "Dashboard", "icon": "dashboard", "link": "/admin/"},
                ],
            },
            {
                "title": "Academic & College",
                "separator": True,
                "collapsible": True,
                "items": [
                    {"title": "Academic Programs", "icon": "school", "link": "/admin/academics/program/"},
                    {"title": "Course Curriculum", "icon": "menu_book", "link": "/admin/academics/coursemodule/"},
                    {"title": "Faculty", "icon": "groups", "link": "/admin/academics/faculty/"},
                    {"title": "Career & Internship", "icon": "work", "link": "/admin/academics/careerpathway/"},
                    {"title": "Facilities", "icon": "apartment", "link": "/admin/core/facility/"},
                    {"title": "Practical Training", "icon": "restaurant", "link": "/admin/core/practicaltraining/"},
                ],
            },
            {
                "title": "News, Events & Media",
                "separator": True,
                "collapsible": True,
                "items": [
                    {"title": "News & Notices", "icon": "campaign", "link": "/admin/notices/notice/"},
                    {"title": "Events", "icon": "event", "link": "/admin/notices/event/"},
                    {"title": "Gallery Albums", "icon": "photo_library", "link": "/admin/notices/galleryalbum/"},
                    {"title": "Gallery Photos", "icon": "image", "link": "/admin/notices/galleryimage/"},
                    {"title": "Video Gallery", "icon": "video_library", "link": "/admin/notices/videoitem/"},
                    {"title": "Testimonials", "icon": "format_quote", "link": "/admin/core/testimonial/"},
                ],
            },
            {
                "title": "Admissions & Inquiries",
                "separator": True,
                "collapsible": True,
                "items": [
                    {"title": "Admission Inquiries", "icon": "how_to_reg", "link": "/admin/notices/admissioninquiry/"},
                    {"title": "Contact Messages", "icon": "mail", "link": "/admin/core/contactmessage/"},
                ],
            },
            {
                "title": "Web Push Notifications",
                "separator": True,
                "collapsible": True,
                "items": [
                    {"title": "Push Subscriptions", "icon": "notifications_active", "link": "/admin/notifications/pushsubscription/"},
                    {"title": "Notification Logs", "icon": "history", "link": "/admin/notifications/notificationlog/"},
                ],
            },
            {
                "title": "Website & System",
                "separator": True,
                "collapsible": True,
                "items": [
                    {"title": "Website Settings", "icon": "settings", "link": "/admin/core/sitesettings/"},
                    {"title": "Website Pages & SEO", "icon": "article", "link": "/admin/core/pagecontent/"},
                    {"title": "Admin Activity Logs", "icon": "fact_check", "link": "/admin/core/activitylog/"},
                    {"title": "Users", "icon": "manage_accounts", "link": "/admin/auth/user/"},
                    {"title": "Groups & Roles", "icon": "security", "link": "/admin/auth/group/"},
                ],
            },
        ],
    },
}
