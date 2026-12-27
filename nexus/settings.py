import dj_database_url
from cryptography.fernet import Fernet
from portal.settings import *

ROOT_URLCONF = "nexus.urls"
INSTALLED_APPS = ["nexus", "rest_framework"] + INSTALLED_APPS
MIDDLEWARE.insert(-1, "nexus.auth.Gate")
STATICFILES_DIRS = [("ui", BASE_DIR / "web/out")]
STATIC_ROOT = BASE_DIR / "webstatic"
LOGIN_REDIRECT_URL = "/"
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}
if os.getenv("NEXUS_LOCAL") != "1":
    ALLOWED_HOSTS = [os.environ["NEXUS_HOST"]]
    DATABASES = {"default": dj_database_url.parse(os.environ["DATABASE_URL"])}
    if DATABASES["default"]["ENGINE"] != "django.db.backends.postgresql":
        raise RuntimeError("PostgreSQL required")
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 86400
    SECURE_CONTENT_TYPE_NOSNIFF = True
    if len(SECRET_KEY) < 50 or "*" in ALLOWED_HOSTS[0]:
        raise RuntimeError("Supply a strong session secret and exact hostname")
    Fernet(DATA_KEY)
else:
    DATABASES["default"]["NAME"] = BASE_DIR / "nexus-local.sqlite3"
SIGNING_PATH = Path(os.getenv("NEXUS_SIGNING_PATH", BASE_DIR / "nexus-private.pem"))
if os.getenv("NEXUS_LOCAL") == "1" and os.getenv("NEXUS_TEST_DB"):
    DATABASES = {"default": dj_database_url.parse(os.environ["NEXUS_TEST_DB"])}
