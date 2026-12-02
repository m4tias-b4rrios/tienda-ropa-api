"""
Configuracion del proyecto tienda_project.

Los valores sensibles (clave secreta, base de datos, DEBUG, dominios) se leen
desde variables de entorno. En tu computador usan valores de desarrollo;
en Render se configuran en la pestana Environment del servicio.
"""

import os
from pathlib import Path

import dj_database_url

# Carpeta raiz del proyecto (donde esta manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent


# ---------- SEGURIDAD (variables de entorno) ----------

# Clave secreta: en Render se lee de la variable SECRET_KEY.
# El valor de respaldo solo sirve para desarrollar en tu computador.
SECRET_KEY = os.environ.get('SECRET_KEY', 'clave-solo-para-desarrollo-local')

# DEBUG: True en tu computador; en Render se define la variable DEBUG=False
DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# Dominios desde los que se puede usar el proyecto, separados por coma.
# En Render: ALLOWED_HOSTS=tu-servicio.onrender.com
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Origenes HTTPS confiables para formularios con CSRF (por ejemplo, el admin en Render)
CSRF_TRUSTED_ORIGINS = ['https://*.onrender.com']


# ---------- APLICACIONES ----------

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',  # Permite que React (otro dominio) llame a la API
    'tienda',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # Debe ir antes de CommonMiddleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# CORS: permite que cualquier origen (por ejemplo, React en localhost:5173 o en Vercel)
# consuma la API desde el navegador
CORS_ALLOW_ALL_ORIGINS = True

ROOT_URLCONF = 'tienda_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'tienda_project.wsgi.application'


# ---------- BASE DE DATOS ----------

# Si existe la variable DATABASE_URL (en Render), se conecta a PostgreSQL.
# Si no existe (en tu computador), usa el archivo db.sqlite3.
DATABASES = {
    'default': dj_database_url.config(
        default='sqlite:///' + str(BASE_DIR / 'db.sqlite3'),
        conn_max_age=600,
    )
}


# ---------- VALIDACION DE CONTRASENAS ----------

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ---------- IDIOMA Y ZONA HORARIA ----------

LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True


# ---------- ARCHIVOS ESTATICOS ----------

STATIC_URL = 'static/'


# ---------- CORREO (de fabrica en Django 6.1) ----------

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}