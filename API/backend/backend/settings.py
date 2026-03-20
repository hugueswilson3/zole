"""
Django settings for backend project.
"""
import os
from pathlib import Path

# =============================================
# BASE
# =============================================

BASE_DIR = Path(__file__).resolve().parent.parent

# =============================================
# SECURITY
# =============================================

SECRET_KEY = os.environ.get(
    'SECRET_KEY',
    'django-insecure-6+8)3h-i7mjp4*k)_md2pp!9h$@12!g(7rwj6swd2*l-_@e1&1'
)

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# --- ALLOWED_HOSTS ---
# Lecture depuis la variable d'environnement ou localhost/127.0.0.1 par défaut
_allowed = os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
_allowed = [h.strip() for h in _allowed if h.strip()]

# Ajouter automatiquement le domaine Railway si disponible
_railway_domain = os.environ.get("RAILWAY_PUBLIC_DOMAIN", "").strip()
if _railway_domain and _railway_domain not in _allowed:
    _allowed.append(_railway_domain)

# Ajouter ton domaine de production
if 'kinera.ginolux.com' not in _allowed:
    _allowed.append('kinera.ginolux.com')

ALLOWED_HOSTS = _allowed

# --- CSRF trusted origins ---
_csrf_env = os.environ.get("CSRF_TRUSTED_ORIGINS", "")
CSRF_TRUSTED_ORIGINS = [o.strip() for o in _csrf_env.split(",") if o.strip()]
if _railway_domain:
    _railway_origin = f"https://{_railway_domain}"
    if _railway_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_railway_origin)
if 'kinera.ginolux.com' not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append("https://kinera.ginolux.com")

AUTH_USER_MODEL = 'produition.CustomUser'

# =============================================
# APPLICATIONS
# =============================================

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',

    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'produition',
    'crispy_forms',
    'crispy_bootstrap5',
    'allauth.socialaccount.providers.google',
    'rosetta',
    'autotranslate',
]

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# =============================================
# MIDDLEWARE
# =============================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',
]

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

# =============================================
# URLS & WSGI
# =============================================

ROOT_URLCONF = 'backend.urls'
WSGI_APPLICATION = 'backend.wsgi.application'

# =============================================
# TEMPLATES
# =============================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# =============================================
# DATABASE — PostgreSQL (défaut Docker)
# =============================================

DATABASES = {
    'default': {
        'ENGINE':   'django.db.backends.postgresql',
        'NAME':     os.environ.get('POSTGRES_DB',       'kinera_db'),
        'USER':     os.environ.get('POSTGRES_USER',     'kinera_user'),
        'PASSWORD': os.environ.get('POSTGRES_PASSWORD', 'kinera_password'),
        'HOST':     os.environ.get('POSTGRES_HOST',     'db'),
        'PORT':     os.environ.get('POSTGRES_PORT',     '5432'),
    }
}

# Surcharge via DATABASE_URL (Railway, Heroku, etc.) — priorité maximale
_database_url = os.environ.get('DATABASE_URL', '')
if _database_url:
    import dj_database_url
    DATABASES['default'] = dj_database_url.parse(_database_url, conn_max_age=600)

# =============================================
# PASSWORD VALIDATION
# =============================================

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# =============================================
# INTERNATIONALISATION
# =============================================

LANGUAGE_CODE = 'en-us'
USE_I18N = True
USE_TZ = True

LANGUAGES = [
    ('fr', 'Français'),
    ('en', 'English'),
]

TIME_ZONE = 'UTC'

LOCALE_PATHS = [
    os.path.join(BASE_DIR, 'locale'),
]

# =============================================
# STATIC FILES
# =============================================

STATIC_URL = os.environ.get('STATIC_URL', '/static/')
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / "static"]
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# =============================================
# MEDIA FILES
# =============================================

MEDIA_URL = os.environ.get('MEDIA_URL', '/media/')
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# =============================================
# DEFAULT PK
# =============================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# =============================================
# AUTH / ALLAUTH
# =============================================

LOGIN_REDIRECT_URL = '/tableau_de_bord/'
LOGOUT_REDIRECT_URL = '/connexion/'
ACCOUNT_LOGIN_METHODS = {'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*', 'password1*', 'password2*']
ACCOUNT_EMAIL_VERIFICATION = 'none' # Changed from optional to none for simplicity in this flow, or kept as is
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
LOGIN_URL = 'connexion'

# Password Reset Settings
ACCOUNT_PASSWORD_RESET_TOKEN_EXPIRY = 3600 # 1 hour
ACCOUNT_FORGOT_PASSWORD_REDIRECT_URL = 'connexion'

SITE_ID = 1

# =============================================
# EMAIL
# =============================================

EMAIL_BACKEND = os.environ.get(
    'EMAIL_BACKEND',
    'django.core.mail.backends.console.EmailBackend'
)
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True') == 'True'
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
EMAIL_TIMEOUT = 10

DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@kinera-filmfixers.com')
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@kinera-filmfixers.com')

ADMINS = [
    ('Admin', ADMIN_EMAIL),
]

# =============================================
# LOGGING
# =============================================

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'produition.views.views_contact': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': True,
        },
        'django': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
    },
}

# Créer le répertoire logs s'il n'existe pas
os.makedirs(os.path.join(BASE_DIR, 'logs'), exist_ok=True)

















# """
# Django settings for backend project.
# """

# import os
# from pathlib import Path

# # Build paths inside the project like this: BASE_DIR / 'subdir'.
# BASE_DIR = Path(__file__).resolve().parent.parent


# # =============================================
# # SECURITY
# # =============================================

# SECRET_KEY = os.environ.get(
#     'SECRET_KEY',
#     'django-insecure-6+8)3h-i7mjp4*k)_md2pp!9h$@12!g(7rwj6swd2*l-_@e1&1'
# )

# DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# # --- ALLOWED_HOSTS (fix: AALLOWED_HOSTS était une typo fatale) ---
# _allowed = os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
# _allowed = [h.strip() for h in _allowed if h.strip()]

# # Ajouter automatiquement le domaine Railway si disponible
# _railway_domain = os.environ.get("RAILWAY_PUBLIC_DOMAIN", "").strip()
# if _railway_domain and _railway_domain not in _allowed:
#     _allowed.append(_railway_domain)

# ALLOWED_HOSTS = _allowed

# # --- CSRF (obligatoire pour Railway HTTPS) ---
# _csrf_env = os.environ.get("CSRF_TRUSTED_ORIGINS", "")
# CSRF_TRUSTED_ORIGINS = [o.strip() for o in _csrf_env.split(",") if o.strip()]
# if _railway_domain:
#     _railway_origin = f"https://{_railway_domain}"
#     if _railway_origin not in CSRF_TRUSTED_ORIGINS:
#         CSRF_TRUSTED_ORIGINS.append(_railway_origin)


# AUTH_USER_MODEL = 'produition.CustomUser'

# # =============================================
# # APPLICATIONS
# # =============================================

# INSTALLED_APPS = [
#     'django.contrib.admin',
#     'django.contrib.auth',
#     'django.contrib.contenttypes',
#     'django.contrib.sessions',
#     'django.contrib.messages',
#     'django.contrib.staticfiles',
#     'django.contrib.sites',

#     'allauth',
#     'allauth.account',
#     'allauth.socialaccount',
#     'produition',
#     'crispy_forms',
#     'crispy_bootstrap5',
#     'allauth.socialaccount.providers.google',
#     'rosetta',
#     'autotranslate',
# ]

# CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
# CRISPY_TEMPLATE_PACK = "bootstrap5"

# # =============================================
# # MIDDLEWARE
# # =============================================

# MIDDLEWARE = [
#     'django.middleware.security.SecurityMiddleware',
#     'whitenoise.middleware.WhiteNoiseMiddleware',
#     'django.contrib.sessions.middleware.SessionMiddleware',
#     'django.middleware.locale.LocaleMiddleware',
#     'django.middleware.common.CommonMiddleware',
#     'django.middleware.csrf.CsrfViewMiddleware',
#     'django.contrib.auth.middleware.AuthenticationMiddleware',
#     'django.contrib.messages.middleware.MessageMiddleware',
#     'django.middleware.clickjacking.XFrameOptionsMiddleware',
#     'allauth.account.middleware.AccountMiddleware',
# ]

# AUTHENTICATION_BACKENDS = [
#     'django.contrib.auth.backends.ModelBackend',
#     'allauth.account.auth_backends.AuthenticationBackend',
# ]

# # =============================================
# # URLS & WSGI
# # =============================================

# ROOT_URLCONF = 'backend.urls'
# WSGI_APPLICATION = 'backend.wsgi.application'

# # =============================================
# # TEMPLATES
# # =============================================

# TEMPLATES = [
#     {
#         'BACKEND': 'django.template.backends.django.DjangoTemplates',
#         'DIRS': [os.path.join(BASE_DIR, 'templates')],
#         'APP_DIRS': True,
#         'OPTIONS': {
#             'context_processors': [
#                 'django.template.context_processors.debug',
#                 'django.template.context_processors.request',
#                 'django.contrib.auth.context_processors.auth',
#                 'django.contrib.messages.context_processors.messages',
#             ],
#         },
#     },
# ]

# # =============================================
# # DATABASE
# # =============================================

# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.sqlite3',
#         'NAME': BASE_DIR / 'db.sqlite3',
#     }
# }

# # Remplacer par DATABASE_URL si défini (PostgreSQL Railway, etc.)
# _database_url = os.environ.get('DATABASE_URL', '')
# if _database_url:
#     import dj_database_url
#     DATABASES['default'] = dj_database_url.parse(_database_url, conn_max_age=600)

# # =============================================
# # PASSWORD VALIDATION
# # =============================================

# AUTH_PASSWORD_VALIDATORS = [
#     {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
#     {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
#     {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
#     {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
# ]

# # =============================================
# # INTERNATIONALISATION
# # =============================================

# LANGUAGE_CODE = 'en-us'
# USE_I18N = True
# USE_TZ = True

# LANGUAGES = [
#     ('fr', 'Français'),
#     ('en', 'English'),
# ]

# TIME_ZONE = 'UTC'

# LOCALE_PATHS = [
#     os.path.join(BASE_DIR, 'locale'),
# ]

# # =============================================
# # FICHIERS STATIQUES
# # =============================================

# STATIC_URL = os.environ.get('STATIC_URL', '/static/')
# STATIC_ROOT = BASE_DIR / 'staticfiles'
# STATICFILES_DIRS = [BASE_DIR / "static"]
# STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# # =============================================
# # MÉDIAS
# # =============================================

# MEDIA_URL = os.environ.get('MEDIA_URL', '/media/')
# MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# # =============================================
# # DEFAULT PK
# # =============================================

# DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# # =============================================
# # AUTH / ALLAUTH
# # =============================================

# LOGIN_REDIRECT_URL = '/tableau_de_bord/'
# LOGOUT_REDIRECT_URL = 'connexion'
# ACCOUNT_AUTHENTICATION_METHOD = 'email'
# ACCOUNT_EMAIL_REQUIRED = True
# ACCOUNT_USERNAME_REQUIRED = False
# ACCOUNT_EMAIL_VERIFICATION = 'optional'
# ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
# LOGIN_URL = 'connexion'

# SITE_ID = 1

# # =============================================
# # EMAIL
# # =============================================

# EMAIL_BACKEND = os.environ.get(
#     'EMAIL_BACKEND',
#     'django.core.mail.backends.console.EmailBackend'
# )
# EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
# EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
# EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True') == 'True'
# EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
# EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
# EMAIL_TIMEOUT = 10

# DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@kinera-filmfixers.com')
# ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@kinera-filmfixers.com')

# ADMINS = [
#     ('Admin', ADMIN_EMAIL),
# ]

# # =============================================
# # LOGGING — console uniquement (Railway/Docker)
# # =============================================

# LOGGING = {
#     'version': 1,
#     'disable_existing_loggers': False,
#     'handlers': {
#         'console': {
#             'level': 'INFO',
#             'class': 'logging.StreamHandler',
#         },
#     },
#     'loggers': {
#         'produition.views.views_contact': {
#             'handlers': ['console'],
#             'level': 'INFO',
#             'propagate': True,
#         },
#         'django': {
#             'handlers': ['console'],
#             'level': 'WARNING',
#             'propagate': False,
#         },
#     },
# }

# # Créer le répertoire logs s'il n'existe pas (local uniquement)
# os.makedirs(os.path.join(BASE_DIR, 'logs'), exist_ok=True)



