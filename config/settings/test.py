from .base import *

DEBUG = False
ALLOWED_HOSTS = ["*"]

# Локальный запуск тестов из Spyder: Postgres в Docker доступен по localhost
DATABASES["default"]["HOST"] = "localhost"
DATABASES["default"]["PORT"] = "5432"

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
